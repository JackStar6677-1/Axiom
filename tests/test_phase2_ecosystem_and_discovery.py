"""Phase II regression tests: 4+1 ecosystem bug fixes, fragmented TCP 86-byte protocol, SINDy, Explain, and Observatory."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
import threading
import urllib.error
import urllib.request

import numpy as np
import pytest

from axiom.discovery import SINDyEquationDiscoverer
from axiom.ecosystem.astrocontrol_adapter import (
    PACKET_SIZE,
    AntennaPacket,
    AstroControlProtocol,
    AsyncAstroControlClient,
    PacketType,
    VirtualArray50,
)
from axiom.ecosystem.contracts import EvidenceOrigin, JackStarEvent
from axiom.ecosystem.omnisky_adapter import (
    AuditedIPFSBackup,
    AuditedObservationBridge,
    AuditedTriageModel,
    CoordinateValidationError,
    ModelNotTrainedError,
)
from axiom.explain import evaluate_radio_candidate_hypotheses, look_elsewhere_p_value
from axiom.observatory import create_observatory_server
from axiom.sonification import sonify_waterfall


def test_bugfix1_untrained_triage_refuses_dummy_weights() -> None:
    model = AuditedTriageModel()
    assert not model.is_ready
    with pytest.raises(ModelNotTrainedError):
        model.predict_calibrated(np.zeros((1, 12)))


def test_bugfix2_observation_bridge_rejects_missing_or_below_horizon_coords() -> None:
    bridge = AuditedObservationBridge(obs_lat_deg=-23.0292, obs_lon_deg=-67.7538, min_elevation_deg=15.0)
    with pytest.raises(CoordinateValidationError):
        bridge.prepare_followup_packet({})
    with pytest.raises(CoordinateValidationError):
        bridge.ra_dec_to_az_el(float("nan"), 12.0)
    # North celestial pole (+89 deg) is permanently below horizon from Chajnantor (-23 deg lat)
    with pytest.raises(CoordinateValidationError):
        bridge.prepare_followup_packet({"ra_deg": 0.0, "dec_deg": 89.0}, obstime_utc="2020-07-16T03:00:00")
    # Valid target above horizon packs exact 86-byte command
    pkt, pointing = bridge.prepare_followup_packet(
        {"ra_deg": 258.1686, "dec_deg": 12.4038}, obstime_utc="2020-07-16T03:00:00"
    )
    assert len(pkt) == 86
    assert pointing["above_horizon"] is True


def test_bugfix3_ipfs_backup_never_fabricates_mock_cid(tmp_path: Path) -> None:
    sample = tmp_path / "evidence.json"
    sample.write_text('{"ok": true}', encoding="utf-8")
    ipfs = AuditedIPFSBackup(tmp_path / "backups", api_url="http://127.0.0.1:59999/api/v0/add")

    local_res = ipfs.create_archive("AX-TEST-1", [sample], authorize_remote_publish=False)
    assert local_res.status == "LOCAL_ARCHIVE_ONLY"
    assert local_res.cid is None
    assert len(local_res.archive_sha256) == 64

    fail_res = ipfs.create_archive("AX-TEST-2", [sample], authorize_remote_publish=True)
    assert fail_res.status == "PUBLISH_FAILED"
    assert fail_res.cid is None


def test_bugfix4_astrocontrol_86byte_fragmented_tcp_async() -> None:
    assert PACKET_SIZE == 86
    pkt = AntennaPacket(PacketType.TELEMETRY, 7, 123.45, 45.67, 0.01, -0.02, 15.0, -30.0, 0.9, 1.2, 31.5, 2.1, 2)
    raw = AstroControlProtocol.pack(pkt)
    decoded = AstroControlProtocol.unpack(raw)
    assert decoded.antenna_id == 7
    assert abs(decoded.azimuth - 123.45) < 1e-9

    async def run_fragmented_loopback() -> list[AntennaPacket]:
        async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            req = await reader.readexactly(PACKET_SIZE)
            assert AstroControlProtocol.unpack(req).packet_type == PacketType.CMD_GET_TELEMETRY
            # Intentionally fragment each 86-byte packet into irregular 7-byte and 13-byte TCP chunks!
            payload = b"".join(
                AstroControlProtocol.pack(AntennaPacket(PacketType.TELEMETRY, i, 10.0 + i, 30.0))
                for i in range(5)
            )
            pos = 0
            chunk_sizes = [7, 13, 5, 19, 11]
            c_idx = 0
            while pos < len(payload):
                sz = chunk_sizes[c_idx % len(chunk_sizes)]
                writer.write(payload[pos : pos + sz])
                await writer.drain()
                await asyncio.sleep(0.001)
                pos += sz
                c_idx += 1
            writer.close()
            await writer.wait_closed()

        server = await asyncio.start_server(handle, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        async with server:
            client = AsyncAstroControlClient("127.0.0.1", port, timeout_s=3.0)
            pkts = await client.request_telemetry(n_antennas=5)
            await client.close()
            return pkts

    received = asyncio.run(run_fragmented_loopback())
    assert len(received) == 5
    assert [p.antenna_id for p in received] == [0, 1, 2, 3, 4]


def test_event_contract_blocks_simulated_instrument_as_real_obs() -> None:
    bad = JackStarEvent(
        event_type="OBSERVATION",
        source_system="ASTROCONTROLSIM",
        evidence_origin=EvidenceOrigin.REAL_OBSERVATION,
        payload={},
    )
    with pytest.raises(ValueError):
        bad.validate()


def test_sonification_and_virtual_array_50(tmp_path: Path) -> None:
    rng = np.random.default_rng(1)
    wf = rng.normal(1.0, 0.05, size=(16, 128)).astype(np.float32)
    wf[:, 64] += 10.0
    out_wav = tmp_path / "test_real_sonify.wav"
    meta = sonify_waterfall(wf, out_wav, duration_s=0.5)
    assert out_wav.exists() and out_wav.stat().st_size > 1000
    assert "vacuum" in meta["scientific_disclaimer"].lower()

    arr = VirtualArray50(n_antennas=50)
    uv = arr.compute_uv_coverage(freq_ghz=8.42, dec_deg=12.4)
    assert uv["evidence_origin"] == "SIMULATED_INSTRUMENT"
    assert uv["n_unique_baselines"] == 1225


def test_sindy_blind_discovery_and_null_control() -> None:
    disc = SINDyEquationDiscoverer(threshold=0.08)
    res_coupled = disc.discover_coupled_law(
        {"omega_a_sq": 1.44, "cubic_beta": 0.35, "coupling_eps": 0.42, "omega_b_sq": 2.89},
        noise_std=0.005,
    )
    assert res_coupled["heldout_r2"] > 0.995
    assert res_coupled["coupling_error"] < 0.03

    res_null = disc.discover_coupled_law(
        {"omega_a_sq": 1.44, "cubic_beta": 0.35, "coupling_eps": 0.0, "omega_b_sq": 2.89},
        noise_std=0.005,
    )
    assert abs(res_null["coupling_recovered"]) < 1e-6


def test_explain_look_elsewhere_and_hypotheses() -> None:
    le = look_elsewhere_p_value(snr=3.0, n_trials=1_000_000)
    assert le["p_global_look_elsewhere"] > 0.99
    hyps, status = evaluate_radio_candidate_hypotheses(
        {
            "freq_mhz": 8419.5427,
            "drift_hz_s": -0.375,
            "snr": 500.0,
            "present_on1": True,
            "present_off1": False,
            "present_on2": True,
            "present_off2": False,
            "n_trials": 50_000_000,
        }
    )
    assert status.value == "KNOWN_PHENOMENON"
    assert "Voyager 1" in hyps[0]["hypothesis"]


def test_observatory_server_endpoints_and_traversal_guard() -> None:
    srv = create_observatory_server("127.0.0.1", 0)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as r:
            assert r.status == 200
            assert b"JACKSTAR OBSERVATORY" in r.read()
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/hardware", timeout=5) as r:
            hw = json.loads(r.read())
            assert hw["cpu_logical_cores"] >= 1
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/files/../../pyproject.toml", timeout=5)
        assert exc.value.code == 404
    finally:
        srv.shutdown()
        srv.server_close()
