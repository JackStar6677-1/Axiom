"""Tests for AXIOM Atlas and AXIOM Spectrum."""

from __future__ import annotations

import numpy as np
import pytest

from axiom.atlas import compute_sha256, find_repo_root
from axiom.bridge import run_dedrift, run_iq_check, run_psd
from axiom.spectrum import condition_gbt_bandpass, inject_synthetic_signal


def test_gbt_bandpass_removes_dc_spike_and_edges() -> None:
    rng = np.random.default_rng(1)
    wf = rng.normal(100.0, 2.0, size=(16, 1024)).astype(np.float32)
    # Inject artificial DC spike at center
    wf[:, 508:516] = 5000.0
    cond, info = condition_gbt_bandpass(wf, dc_half_width=8, trim_edge_frac=0.05, median_kernel=101)
    assert info["trimmed_channels_each_side"] == 51
    assert cond.shape == (16, 1024 - 102)
    assert np.max(cond) < 2.0


@pytest.mark.requires_rust
def test_blind_injector_and_rust_dedrift() -> None:
    rng = np.random.default_rng(7)
    bg = rng.normal(1.0, 0.05, size=(16, 256)).astype(np.float32)
    inj, truth = inject_synthetic_signal(
        bg, tsamp_sec=18.25, foff_hz=-2.794, signal_family="drifting_narrowband", snr_target=8.0, rng=rng
    )
    assert truth["family"] == "drifting_narrowband"
    res = run_dedrift(inj, fch1_mhz=8419.5, foff_mhz=-2.794e-6, tsamp_sec=18.25, top_k=2, min_chan_sep=8)
    assert res["max_snr"] > 15.0


@pytest.mark.requires_rust
def test_rust_psd_and_iq_sdr_check() -> None:
    fs = 4096.0
    t = np.arange(4096) / fs
    sig = np.sin(2.0 * np.pi * 512.0 * t)
    psd = run_psd(sig, sample_rate=fs, fft_size=512)
    assert abs(psd["peak_freq_hz"] - 512.0) <= 8.0
    iq = run_iq_check()
    assert iq["ber"] == 0.0
    assert iq["evm_rms"] < 0.05


def test_manifest_sha256_integrity_if_present() -> None:
    root = find_repo_root()
    mp = root / "data" / "manifest.json"
    if not mp.exists():
        return
    import json

    manifest = json.loads(mp.read_text(encoding="utf-8"))
    for entry in manifest.get("datasets", {}).values():
        p = root / entry["local_path"]
        if p.exists():
            assert compute_sha256(p) == entry["sha256"]
