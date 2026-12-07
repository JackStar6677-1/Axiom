"""Audited AstroControlSim protocol codec, async TCP relay fix, and 50-antenna virtual interferometry."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from enum import IntEnum
import math
import struct
from typing import Any

import numpy as np

# Exact match to external/AstroControlSim/include/Protocol.h (#pragma pack(push, 1))
# uint8_t type (1) + uint32_t antennaId (4) + 10 * double (80) + uint8_t state (1) = 86 bytes
PACKET_FMT = "<BIddddddddddB"
PACKET_SIZE = struct.calcsize(PACKET_FMT)
assert PACKET_SIZE == 86, f"Protocol size mismatch: {PACKET_SIZE} != 86"


class PacketType(IntEnum):
    CMD_MOVE = 1
    TELEMETRY = 2
    CMD_GET_TELEMETRY = 3
    CMD_RESET = 4
    CMD_TUNE_PID = 5


@dataclass
class AntennaPacket:
    packet_type: PacketType
    antenna_id: int
    azimuth: float
    elevation: float
    az_error: float = 0.0
    el_error: float = 0.0
    pos_x: float = 0.0
    pos_y: float = 0.0
    signal_amp: float = 0.0
    signal_phase: float = 0.0
    motor_temp: float = 25.0
    motor_current: float = 0.5
    state: int = 0


class AstroControlProtocol:
    """Strict 86-byte little-endian binary codec verified against C++ Protocol.h."""

    @staticmethod
    def pack(pkt: AntennaPacket) -> bytes:
        vals = (
            int(pkt.packet_type),
            int(pkt.antenna_id),
            float(pkt.azimuth),
            float(pkt.elevation),
            float(pkt.az_error),
            float(pkt.el_error),
            float(pkt.pos_x),
            float(pkt.pos_y),
            float(pkt.signal_amp),
            float(pkt.signal_phase),
            float(pkt.motor_temp),
            float(pkt.motor_current),
            int(pkt.state),
        )
        for v in vals[2:12]:
            if not math.isfinite(v):
                raise ValueError(f"Non-finite float in AstroControlSim packet: {v}")
        raw = struct.pack(PACKET_FMT, *vals)
        assert len(raw) == PACKET_SIZE
        return raw

    @staticmethod
    def unpack(data: bytes) -> AntennaPacket:
        if len(data) != PACKET_SIZE:
            raise ValueError(f"Expected exactly {PACKET_SIZE} bytes, received {len(data)} bytes.")
        fields = struct.unpack(PACKET_FMT, data)
        p_type = PacketType(fields[0])
        return AntennaPacket(
            packet_type=p_type,
            antenna_id=fields[1],
            azimuth=fields[2],
            elevation=fields[3],
            az_error=fields[4],
            el_error=fields[5],
            pos_x=fields[6],
            pos_y=fields[7],
            signal_amp=fields[8],
            signal_phase=fields[9],
            motor_temp=fields[10],
            motor_current=fields[11],
            state=fields[12],
        )

    @staticmethod
    def pack_move(antenna_id: int, az_deg: float, el_deg: float) -> bytes:
        return AstroControlProtocol.pack(
            AntennaPacket(PacketType.CMD_MOVE, antenna_id, az_deg, el_deg)
        )

    @staticmethod
    def pack_get_telemetry() -> bytes:
        return AstroControlProtocol.pack(AntennaPacket(PacketType.CMD_GET_TELEMETRY, 0, 0.0, 0.0))


class AsyncAstroControlClient:
    """
    Fixes external/AstroControlSim/scripts/web_relay.py (BUG FIX #4):
      - Replaces blocking `socket.socket` inside `async def` with `asyncio.open_connection`.
      - Uses `reader.readexactly(86)` so fragmented partial TCP reads NEVER corrupt packet alignment.
      - Enforces strict per-operation timeouts and safe reconnection cleanup.
    """

    def __init__(self, host: str = "127.0.0.1", port: int = 9000, timeout_s: float = 2.0) -> None:
        self.host = host
        self.port = port
        self.timeout_s = timeout_s
        self._reader: asyncio.StreamReader | None = None
        self._writer: asyncio.StreamWriter | None = None
        self._lock = asyncio.Lock()

    async def connect(self) -> None:
        self._reader, self._writer = await asyncio.wait_for(
            asyncio.open_connection(self.host, self.port), timeout=self.timeout_s
        )

    async def close(self) -> None:
        if self._writer is not None:
            self._writer.close()
            try:
                await self._writer.wait_closed()
            except Exception:
                pass
        self._reader = None
        self._writer = None

    async def request_telemetry(self, n_antennas: int = 50) -> list[AntennaPacket]:
        async with self._lock:
            if self._reader is None or self._writer is None:
                await self.connect()
            assert self._reader is not None and self._writer is not None
            self._writer.write(AstroControlProtocol.pack_get_telemetry())
            await asyncio.wait_for(self._writer.drain(), timeout=self.timeout_s)
            packets: list[AntennaPacket] = []
            for _ in range(n_antennas):
                raw = await asyncio.wait_for(
                    self._reader.readexactly(PACKET_SIZE), timeout=self.timeout_s
                )
                packets.append(AstroControlProtocol.unpack(raw))
            return packets

    async def send_move(self, antenna_id: int, az_deg: float, el_deg: float) -> None:
        async with self._lock:
            if self._reader is None or self._writer is None:
                await self.connect()
            assert self._reader is not None and self._writer is not None
            self._writer.write(AstroControlProtocol.pack_move(antenna_id, az_deg, el_deg))
            await asyncio.wait_for(self._writer.drain(), timeout=self.timeout_s)


class VirtualArray50:
    """
    Exact interferometric geometry matching external/AstroControlSim/src/Antenna/Antenna.cpp:
      posX = (id % 7) * 15.0 - 45.0 m, posY = (id // 7) * 15.0 - 45.0 m for 50 antennas.
    ALWAYS tagged as SIMULATED_INSTRUMENT — never real telescope data.
    """

    def __init__(self, n_antennas: int = 50, obs_lat_deg: float = -23.0292) -> None:
        self.n_antennas = n_antennas
        self.obs_lat_rad = math.radians(obs_lat_deg)
        self.positions_m = np.array(
            [[(i % 7) * 15.0 - 45.0, (i // 7) * 15.0 - 45.0, 0.0] for i in range(n_antennas)],
            dtype=np.float64,
        )

    def compute_uv_coverage(
        self,
        freq_ghz: float = 8.42,
        dec_deg: float = 12.4038,
        hour_angles_hr: np.ndarray | None = None,
    ) -> dict[str, Any]:
        """Compute Earth-rotation aperture synthesis (u, v) tracks in wavelengths & synthesized PSF."""
        c_m_s = 299792458.0
        wavelength_m = c_m_s / (freq_ghz * 1.0e9)
        if hour_angles_hr is None:
            hour_angles_hr = np.linspace(-3.0, 3.0, 13)

        # Pairwise ground East-North-Up baseline vectors
        n = self.n_antennas
        idx_i, idx_j = np.triu_indices(n, k=1)
        b_enu = self.positions_m[idx_j] - self.positions_m[idx_i]  # (1225, 3) meters
        lengths_m = np.linalg.norm(b_enu, axis=1)

        # Convert local ENU to equatorial (X, Y, Z)
        sin_lat = math.sin(self.obs_lat_rad)
        cos_lat = math.cos(self.obs_lat_rad)
        bx = -b_enu[:, 1] * sin_lat + b_enu[:, 2] * cos_lat
        by = b_enu[:, 0]
        bz = b_enu[:, 1] * cos_lat + b_enu[:, 2] * sin_lat

        dec_rad = math.radians(dec_deg)
        sin_d, cos_d = math.sin(dec_rad), math.cos(dec_rad)

        u_all = []
        v_all = []
        for ha_h in hour_angles_hr:
            ha = math.radians(float(ha_h) * 15.0)
            sin_h, cos_h = math.sin(ha), math.cos(ha)
            u_m = sin_h * bx + cos_h * by
            v_m = -sin_d * cos_h * bx + sin_d * sin_h * by + cos_d * bz
            u_lam = u_m / wavelength_m
            v_lam = v_m / wavelength_m
            # Include conjugate baselines (-u, -v)
            u_all.append(np.concatenate([u_lam, -u_lam]))
            v_all.append(np.concatenate([v_lam, -v_lam]))

        u_flat = np.concatenate(u_all)
        v_flat = np.concatenate(v_all)

        # Grid onto 128x128 UV plane and compute synthesized dirty beam PSF via 2D FFT
        grid_n = 128
        uv_max = float(np.max(np.abs(np.concatenate([u_flat, v_flat])))) * 1.15
        hist, _, _ = np.histogram2d(
            u_flat, v_flat, bins=grid_n, range=[[-uv_max, uv_max], [-uv_max, uv_max]]
        )
        psf = np.abs(np.fft.fftshift(np.fft.ifft2(np.fft.ifftshift(hist))))
        psf /= np.max(psf) + 1e-12
        # Peak sidelobe ratio outside central 5x5 main lobe
        c = grid_n // 2
        psf_no_main = psf.copy()
        psf_no_main[c - 3 : c + 4, c - 3 : c + 4] = 0.0
        max_sidelobe = float(np.max(psf_no_main))

        max_baseline_m = float(np.max(lengths_m))
        theta_res_arcsec = float((wavelength_m / max_baseline_m) * (180.0 / math.pi) * 3600.0)

        return {
            "evidence_origin": "SIMULATED_INSTRUMENT",
            "n_antennas": n,
            "n_unique_baselines": int(len(lengths_m)),
            "freq_ghz": float(freq_ghz),
            "wavelength_m": float(wavelength_m),
            "min_baseline_m": float(np.min(lengths_m)),
            "max_baseline_m": max_baseline_m,
            "theoretical_resolution_arcsec": theta_res_arcsec,
            "uv_samples_total": int(len(u_flat)),
            "psf_peak_sidelobe_ratio": max_sidelobe,
            "antenna_positions_m": self.positions_m[:, :2].tolist(),
            "uv_sample_subset": {
                "u_lam": u_flat[::15].tolist(),
                "v_lam": v_flat[::15].tolist(),
            },
            "psf_grid": psf.tolist(),
        }
