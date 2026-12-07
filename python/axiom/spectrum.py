"""AXIOM Spectrum: GBT bandpass conditioning, blind signal injection, and GW strain whitening."""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy import ndimage, signal


def condition_gbt_bandpass(
    waterfall: np.ndarray,
    dc_half_width: int = 64,
    trim_edge_frac: float = 0.05,
    median_kernel: int = 2049,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Remove GBT Polyphase Filterbank DC spike, rolloff edges, and smooth bandpass curvature."""
    wf = np.asarray(waterfall, dtype=np.float32).copy()
    n_time, n_freq = wf.shape

    # Mask central PFB DC spike using neighboring off-spike median
    mid = n_freq // 2
    lo_dc = max(0, mid - dc_half_width)
    hi_dc = min(n_freq, mid + dc_half_width)
    if lo_dc > 64 and hi_dc + 64 < n_freq:
        ref_left = wf[:, lo_dc - 64 : lo_dc]
        ref_right = wf[:, hi_dc : hi_dc + 64]
        ref_med = np.median(np.concatenate([ref_left, ref_right], axis=1), axis=1, keepdims=True)
        wf[:, lo_dc:hi_dc] = ref_med

    # Trim edge rolloff
    trim = int(n_freq * trim_edge_frac)
    if trim > 0 and 2 * trim < n_freq:
        wf = wf[:, trim:-trim]
    else:
        trim = 0

    # Smooth bandpass baseline along frequency
    time_med = np.median(wf, axis=0)
    k = min(median_kernel, wf.shape[1] - (1 if wf.shape[1] % 2 == 0 else 0))
    if k >= 5:
        if k % 2 == 0:
            k -= 1
        baseline = ndimage.median_filter(time_med, size=k, mode="nearest")
    else:
        baseline = np.full_like(time_med, np.median(time_med))
    baseline = np.maximum(baseline, 1e-12)
    conditioned = (wf / baseline[None, :]).astype(np.float32)

    return conditioned, {"trimmed_channels_each_side": trim, "dc_masked_range": [lo_dc, hi_dc]}


def inject_synthetic_signal(
    noise_frame: np.ndarray,
    tsamp_sec: float,
    foff_hz: float,
    signal_family: str,
    snr_target: float,
    rng: np.random.Generator,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Clean-room Setigen-style blind signal injector for objective detector benchmarking."""
    frame = np.asarray(noise_frame, dtype=np.float32).copy()
    n_time, n_freq = frame.shape
    med = float(np.median(frame))
    mad = float(np.median(np.abs(frame - med)))
    sigma = max(1.4826 * mad, 1e-6)
    amp = float(snr_target * sigma)

    t_arr = np.arange(n_time, dtype=np.float64) * tsamp_sec
    margin = max(24, n_freq // 8)
    f0_chan = float(rng.uniform(margin, n_freq - margin))
    width_chan = float(rng.uniform(0.6, 1.3))
    chans = np.arange(n_freq, dtype=np.float64)

    params: dict[str, Any] = {"family": signal_family, "f0_chan": f0_chan, "snr_target": snr_target}

    if signal_family == "drifting_narrowband":
        drift_hz_s = float(rng.choice([-1.0, 1.0]) * rng.uniform(0.25, 1.5))
        params["drift_hz_s"] = drift_hz_s
        for ti, t_val in enumerate(t_arr):
            center = f0_chan + (drift_hz_s * t_val) / foff_hz
            frame[ti] += amp * np.exp(-0.5 * ((chans - center) / width_chan) ** 2)
    elif signal_family == "sinusoidal_fm":
        fm_amp_chan = float(rng.uniform(8.0, 24.0))
        fm_period_s = float(rng.uniform(80.0, 220.0))
        fm_phase = float(rng.uniform(0.0, 2.0 * np.pi))
        params["fm_amp_chan"] = fm_amp_chan
        for ti, t_val in enumerate(t_arr):
            center = f0_chan + fm_amp_chan * np.sin(2.0 * np.pi * t_val / fm_period_s + fm_phase)
            frame[ti] += amp * np.exp(-0.5 * ((chans - center) / width_chan) ** 2)
    elif signal_family == "chirped_burst":
        # Localized quadratic chirp burst across half the observation
        t_mid = 0.5 * t_arr[-1]
        t_sig = 0.22 * t_arr[-1]
        chirp_rate = float(rng.uniform(0.002, 0.006))
        params["chirp_rate"] = chirp_rate
        for ti, t_val in enumerate(t_arr):
            temporal_env = np.exp(-0.5 * ((t_val - t_mid) / t_sig) ** 2)
            center = f0_chan + chirp_rate * (t_val - t_mid) ** 2 / max(abs(foff_hz), 1.0) * 15.0
            frame[ti] += (amp * 1.4 * temporal_env) * np.exp(-0.5 * ((chans - center) / (width_chan * 1.3)) ** 2)
    elif signal_family == "hidden_portal_comb":
        # Phase-coherent symmetric sideband triplet (unseen during training)
        split_chan = float(rng.uniform(6.0, 14.0))
        drift_hz_s = float(rng.uniform(-0.8, 0.8))
        params["split_chan"] = split_chan
        params["drift_hz_s"] = drift_hz_s
        for ti, t_val in enumerate(t_arr):
            c0 = f0_chan + (drift_hz_s * t_val) / foff_hz
            profile = (
                0.7 * np.exp(-0.5 * ((chans - c0) / width_chan) ** 2)
                + 0.55 * np.exp(-0.5 * ((chans - (c0 - split_chan)) / width_chan) ** 2)
                + 0.55 * np.exp(-0.5 * ((chans - (c0 + split_chan)) / width_chan) ** 2)
            )
            frame[ti] += amp * profile
    else:
        raise ValueError(f"Unknown signal family: {signal_family}")

    return frame, params


def whiten_and_bandpass_gw(
    strain: np.ndarray,
    fs_hz: float,
    band_hz: tuple[float, float] = (35.0, 350.0),
) -> np.ndarray:
    """Whiten gravitational-wave strain via Welch ASD and apply zero-phase Butterworth + 60 Hz notches."""
    x = np.asarray(strain, dtype=np.float64)
    nperseg = int(4 * fs_hz)
    freqs, psd = signal.welch(x, fs=fs_hz, nperseg=nperseg, window="hann")
    fft_freqs = np.fft.rfftfreq(len(x), d=1.0 / fs_hz)
    asd_interp = np.sqrt(np.interp(fft_freqs, freqs, psd))
    asd_interp = np.maximum(asd_interp, 1e-30)

    hf = np.fft.rfft(x)
    whitened = np.fft.irfft(hf / asd_interp, n=len(x))
    whitened /= np.std(whitened) + 1e-12

    sos = signal.butter(4, [band_hz[0], band_hz[1]], btype="bandpass", fs=fs_hz, output="sos")
    filtered = signal.sosfiltfilt(sos, whitened)
    for line_hz in (60.0, 120.0, 180.0):
        b_n, a_n = signal.iirnotch(line_hz, Q=30.0, fs=fs_hz)
        filtered = signal.filtfilt(b_n, a_n, filtered)
    filtered /= np.std(filtered) + 1e-12
    return filtered
