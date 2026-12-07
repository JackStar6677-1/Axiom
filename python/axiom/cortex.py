"""AXIOM Cortex: Observer-agnostic feature extraction, unsupervised anomaly ensemble, and Blind Physicist Agent."""

from __future__ import annotations

from math import factorial
from typing import Any

import numpy as np
from scipy import signal
from sklearn.covariance import LedoitWolf
from sklearn.ensemble import IsolationForest
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import RobustScaler

from axiom.bridge import run_dedrift


def _permutation_entropy(x: np.ndarray, order: int = 4, delay: int = 1) -> float:
    n = len(x)
    if n < order * delay + 2:
        return 1.0
    counts: dict[tuple[int, ...], int] = {}
    total = 0
    for i in range(n - (order - 1) * delay):
        window = x[i : i + order * delay : delay]
        pat = tuple(np.argsort(window, kind="mergesort").tolist())
        counts[pat] = counts.get(pat, 0) + 1
        total += 1
    probs = np.array(list(counts.values()), dtype=np.float64) / max(total, 1)
    h = -np.sum(probs * np.log(probs + 1e-30))
    return float(h / np.log(factorial(order)))


def _gini(x: np.ndarray) -> float:
    arr = np.sort(np.abs(x.ravel()))
    n = len(arr)
    if n == 0 or np.sum(arr) <= 1e-18:
        return 0.0
    idx = np.arange(1, n + 1, dtype=np.float64)
    return float((np.sum((2.0 * idx - n - 1.0) * arr)) / (n * np.sum(arr)))


class AgnosticFeatureExtractor:
    """Extracts a 12-dimensional physics-agnostic information & spectral representation."""

    def extract_patch_features(
        self,
        patch: np.ndarray,
        fch1_mhz: float = 8419.5,
        foff_mhz: float = -2.7939677e-6,
        tsamp_sec: float = 18.2536,
    ) -> np.ndarray:
        arr = np.asarray(patch, dtype=np.float64)
        n_time, n_freq = arr.shape
        med = np.median(arr)
        mad = np.median(np.abs(arr - med))
        sigma = max(1.4826 * mad, 1e-12)
        z = (arr - med) / sigma

        # Mean spectrum across time
        mean_spec = np.mean(np.maximum(arr, 1e-12), axis=0)
        p_spec = mean_spec / (np.sum(mean_spec) + 1e-18)
        shannon_h = float(-np.sum(p_spec * np.log(p_spec + 1e-30)) / np.log(max(n_freq, 2)))
        renyi2_h = float(-np.log(np.sum(p_spec**2) + 1e-30) / np.log(max(n_freq, 2)))

        # Per-channel Spectral Kurtosis
        sum_p = np.sum(arr, axis=0)
        sum_p2 = np.sum(arr**2, axis=0)
        sk_chan = ((n_time + 1.0) / max(n_time - 1.0, 1.0)) * (
            (n_time * sum_p2) / np.maximum(sum_p**2, 1e-24) - 1.0
        )
        sk_mean = float(np.median(sk_chan))
        sk_max = float(np.max(sk_chan))

        # Bandt-Pompe permutation entropy on flattened mean spectrum & time envelope
        perm_h_freq = _permutation_entropy(mean_spec, order=4)
        time_env = np.mean(z, axis=1)
        perm_h_time = _permutation_entropy(time_env, order=3)

        # Lag-1 and Lag-2 spectral autocorrelation coherence
        zc = z - np.mean(z, axis=1, keepdims=True)
        norm_z = np.sum(zc**2) + 1e-12
        ac1 = float(np.sum(zc[:, :-1] * zc[:, 1:]) / norm_z)
        ac2 = float(np.sum(zc[:, :-2] * zc[:, 2:]) / norm_z)

        # Rust parallel de-drifted integrated SNR
        dd = run_dedrift(
            arr.astype(np.float32),
            fch1_mhz=fch1_mhz,
            foff_mhz=foff_mhz,
            tsamp_sec=tsamp_sec,
            min_drift_hz_s=-1.8,
            max_drift_hz_s=1.8,
            n_drift_steps=49,
            top_k=1,
            min_chan_sep=4,
        )
        peak_dedrift_snr = float(dd["max_snr"])

        # Top-2 SVD singular value concentration ratio of centered Z-matrix (catches curved/FM tracks)
        s_vals = np.linalg.svd(z, compute_uv=False)
        s2 = s_vals**2
        svd_ratio = float(np.sum(s2[:2]) / (np.sum(s2) + 1e-12))

        # Gini sparsity of positive excess energy and time persistence
        z_pos = np.maximum(z, 0.0)
        gini_energy = _gini(z_pos)
        max_per_time = np.max(z, axis=1)
        time_persistence = float(np.mean(max_per_time > 3.5))

        return np.array(
            [
                shannon_h,
                renyi2_h,
                sk_mean,
                sk_max,
                perm_h_freq,
                perm_h_time,
                ac1,
                ac2,
                peak_dedrift_snr,
                svd_ratio,
                gini_energy,
                time_persistence,
            ],
            dtype=np.float64,
        )


class AgnosticAnomalyEnsemble:
    """Unsupervised anomaly detector trained ONLY on uninjected background windows."""

    def __init__(self, random_state: int = 20261207) -> None:
        self.random_state = random_state
        self.scaler = RobustScaler()
        self.iso = IsolationForest(
            n_estimators=200, contamination=0.02, random_state=random_state
        )
        self.cov = LedoitWolf()
        self.ae = MLPRegressor(
            hidden_layer_sizes=(8, 4, 8),
            max_iter=1500,
            tol=1e-3,
            random_state=random_state,
            early_stopping=False,
        )
        self.bg_mean_ = 0.0
        self.bg_std_ = 1.0

    def _raw_score(self, x_scaled: np.ndarray) -> np.ndarray:
        iso_s = -self.iso.score_samples(x_scaled)
        maha_s = np.sqrt(np.maximum(self.cov.mahalanobis(x_scaled), 0.0))
        recon = self.ae.predict(x_scaled)
        ae_s = np.sqrt(np.mean((x_scaled - recon) ** 2, axis=1))
        # Standardized blend across three orthogonal detectors
        return 0.4 * iso_s + 0.35 * (maha_s / 5.0) + 0.25 * ae_s

    def fit(self, x_background: np.ndarray) -> "AgnosticAnomalyEnsemble":
        xs = self.scaler.fit_transform(x_background)
        self.iso.fit(xs)
        self.cov.fit(xs)
        self.ae.fit(xs, xs)
        raw = self._raw_score(xs)
        self.bg_mean_ = float(np.mean(raw))
        self.bg_std_ = float(max(np.std(raw), 1e-6))
        return self

    def score(self, x: np.ndarray) -> np.ndarray:
        xs = self.scaler.transform(x)
        raw = self._raw_score(xs)
        return (raw - self.bg_mean_) / self.bg_std_


class BlindPhysicistAgent:
    """Discovers hidden-sector eigenmodes purely from noisy Sector A time-series probes."""

    def __init__(self, dt: float, rng_seed: int = 20261207) -> None:
        self.dt = dt
        self.rng = np.random.default_rng(rng_seed)

    def analyze_probe(self, s_a: np.ndarray, f_min_rad: float = 0.3, f_max_rad: float = 6.0) -> dict[str, Any]:
        x = np.asarray(s_a, dtype=np.float64)
        x = x - np.mean(x)
        n = len(x)
        fs = 1.0 / self.dt
        freqs_hz, psd = signal.welch(x, fs=fs, nperseg=min(512, n), window="hann")
        omega = 2.0 * np.pi * freqs_hz

        mask = (omega >= f_min_rad) & (omega <= f_max_rad)
        omega_band = omega[mask]
        psd_band = psd[mask]

        # Smooth continuum baseline (AR/thermal background estimate)
        kernel = min(15, len(psd_band) - (1 if len(psd_band) % 2 == 0 else 0))
        if kernel >= 5:
            from scipy.ndimage import median_filter

            baseline = median_filter(psd_band, size=kernel, mode="nearest")
        else:
            baseline = np.full_like(psd_band, np.median(psd_band))
        baseline = np.maximum(baseline, 1e-18)

        # Look for secondary spectral excess peaks beyond the dominant Sector A mode
        ratio = psd_band / baseline
        peaks, _ = signal.find_peaks(ratio, height=1.8, distance=3)
        if len(peaks) == 0:
            best_idx = int(np.argmax(ratio))
            peak_ratio = float(ratio[best_idx])
            omega_hat = float(omega_band[best_idx])
        else:
            # Rank peaks by spectral excess ratio; if two clear peaks exist, report both primary and secondary
            sorted_peaks = sorted(peaks, key=lambda idx: float(ratio[idx]), reverse=True)
            best_idx = int(sorted_peaks[0])
            peak_ratio = float(ratio[best_idx])
            omega_hat = float(omega_band[best_idx])

        # Surrogate phase-randomized null check for narrowband excess & Delta-BIC
        surr_max = []
        xf = np.fft.rfft(x)
        amps = np.abs(xf)
        for _ in range(40):
            rand_phases = np.exp(1j * self.rng.uniform(0, 2 * np.pi, size=len(xf)))
            rand_phases[0] = 1.0
            if len(x) % 2 == 0:
                rand_phases[-1] = 1.0
            x_surr = np.fft.irfft(amps * rand_phases, n=n)
            _, p_surr = signal.welch(x_surr, fs=fs, nperseg=min(512, n), window="hann")
            surr_max.append(float(np.max(p_surr[mask] / baseline)))
        null_med = float(np.median(surr_max))
        null_std = float(max(np.std(surr_max), 1e-6))
        z_excess = (peak_ratio - null_med) / null_std

        # Approximate log-likelihood improvement (Delta BIC for adding hidden narrowband oscillator)
        delta_bic = float(max(0.0, 2.0 * np.log(max(peak_ratio, 1.0)) * 8.0 - 2.0 * np.log(n)))

        return {
            "omega_hat_rad_s": omega_hat,
            "all_peak_omegas_rad_s": [float(omega_band[p]) for p in peaks[:4]],
            "spectral_excess_ratio": peak_ratio,
            "surrogate_z_score": float(z_excess),
            "delta_bic": delta_bic,
            "anomaly_detected": bool(peak_ratio > 2.2 and delta_bic > 4.0),
        }
