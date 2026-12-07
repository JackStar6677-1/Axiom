"""Strict scientific data contracts & validation guards between Rust, Python, and external APIs.

Eliminates silent fallbacks (such as `.get("missing_key", 0.0)` or `.get("wrong_key", [])`)
for mandatory scientific metrics. Any missing required field, NaN/Inf value, acausal lag,
or boundary-pinned search peak without explicit flag raises `ContractViolationError`.
"""

from __future__ import annotations

import math
from typing import Any


class ContractViolationError(ValueError):
    """Raised whenever a scientific output violates its strict schema or physical contract."""


def require_keys(obj: dict[str, Any], required: tuple[str, ...], context: str) -> None:
    if not isinstance(obj, dict):
        raise ContractViolationError(f"[{context}] Expected dict, got {type(obj).__name__}")
    missing = [k for k in required if k not in obj]
    if missing:
        raise ContractViolationError(
            f"[{context}] Missing mandatory keys: {missing}. Available keys: {sorted(obj.keys())}"
        )


def require_finite_float(obj: dict[str, Any], key: str, context: str, min_val: float | None = None, max_val: float | None = None) -> float:
    if key not in obj:
        raise ContractViolationError(f"[{context}] Missing mandatory float key '{key}'")
    val = obj[key]
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ContractViolationError(f"[{context}] Key '{key}' must be numeric, got {type(val).__name__}")
    fval = float(val)
    if not math.isfinite(fval):
        raise ContractViolationError(f"[{context}] Key '{key}' is non-finite ({fval})")
    if min_val is not None and fval < min_val:
        raise ContractViolationError(f"[{context}] Key '{key}'={fval} below minimum {min_val}")
    if max_val is not None and fval > max_val:
        raise ContractViolationError(f"[{context}] Key '{key}'={fval} above maximum {max_val}")
    return fval


def validate_dedrift_output(out: dict[str, Any]) -> dict[str, Any]:
    """Strict validator matching `rust/src/spectrum.rs::DedriftOutput`."""
    ctx = "rust::DedriftOutput"
    require_keys(out, ("n_time", "n_freq", "hits", "global_median_sk", "max_snr"), ctx)
    if not isinstance(out["hits"], list):
        raise ContractViolationError(f"[{ctx}] 'hits' must be a list")
    max_snr = require_finite_float(out, "max_snr", ctx, min_val=0.0)
    require_finite_float(out, "global_median_sk", ctx)
    if max_snr > 0.0 and len(out["hits"]) == 0:
        raise ContractViolationError(
            f"[{ctx}] Inconsistent output: max_snr={max_snr:.2f} > 0 but hits=[]"
        )
    for idx, hit in enumerate(out["hits"]):
        require_keys(
            hit,
            ("freq_mhz", "chan_idx", "drift_hz_s", "snr", "spectral_kurtosis", "channel_entropy"),
            f"{ctx}.hits[{idx}]",
        )
        require_finite_float(hit, "freq_mhz", f"{ctx}.hits[{idx}]")
        require_finite_float(hit, "drift_hz_s", f"{ctx}.hits[{idx}]")
        require_finite_float(hit, "snr", f"{ctx}.hits[{idx}]")
    return out


def validate_psd_output(out: dict[str, Any]) -> dict[str, Any]:
    """Strict validator matching `rust/src/spectrum.rs::PsdResult`."""
    ctx = "rust::PsdResult"
    require_keys(out, ("freqs_hz", "psd", "shannon_entropy_norm", "peak_freq_hz", "peak_snr"), ctx)
    require_finite_float(out, "peak_freq_hz", ctx, min_val=0.0)
    require_finite_float(out, "peak_snr", ctx)
    return out


def validate_iq_output(out: dict[str, Any]) -> dict[str, Any]:
    """Strict validator matching `rust/src/spectrum.rs::IqTestResult`."""
    ctx = "rust::IqTestResult"
    require_keys(out, ("carrier_freq_hz", "symbol_rate_hz", "evm_rms", "ber", "recovered_bits"), ctx)
    require_finite_float(out, "ber", ctx, min_val=0.0, max_val=1.0)
    require_finite_float(out, "evm_rms", ctx, min_val=0.0)
    return out


def validate_genesis_output(out: dict[str, Any]) -> dict[str, Any]:
    """Strict validator matching `rust/src/genesis.rs::GenesisResult`."""
    ctx = "rust::GenesisResult"
    require_keys(
        out,
        (
            "cfl_number",
            "cfl_valid",
            "initial_energy",
            "final_energy",
            "max_relative_energy_drift",
            "light_cone_leakage",
            "max_group_speed_measured",
        ),
        ctx,
    )
    require_finite_float(out, "max_relative_energy_drift", ctx, min_val=0.0)
    require_finite_float(out, "light_cone_leakage", ctx, min_val=0.0)
    return out


def validate_nexus_output(out: dict[str, Any]) -> dict[str, Any]:
    """Strict validator matching `rust/src/nexus.rs::NexusResult`."""
    ctx = "rust::NexusResult"
    require_keys(
        out,
        (
            "stability_bound_satisfied",
            "initial_joint_energy",
            "final_joint_energy",
            "max_relative_energy_drift",
            "transfer_entropy_b_to_a_bits",
            "mutual_information_bits",
            "sector_b_energy_final",
            "sector_b_energy_peak",
            "probe_a_noisy",
            "probe_a_clean",
            "probe_b_hidden",
        ),
        ctx,
    )
    require_finite_float(out, "sector_b_energy_peak", ctx, min_val=0.0)
    require_finite_float(out, "sector_b_energy_final", ctx, min_val=0.0)
    require_finite_float(out, "max_relative_energy_drift", ctx, min_val=0.0)
    return out


def validate_continuum_output(out: dict[str, Any]) -> dict[str, Any]:
    """Strict validator matching `rust/src/continuum.rs::ContinuumResult`."""
    ctx = "rust::ContinuumResult"
    require_keys(
        out,
        (
            "deflection_rad",
            "analytical_gr_deflection_rad",
            "relative_deflection_error",
            "max_null_invariant_drift",
            "max_local_tetrad_speed",
            "nec_min_value",
            "nec_violated",
            "requires_exotic_stress_energy",
        ),
        ctx,
    )
    require_finite_float(out, "relative_deflection_error", ctx, min_val=0.0)
    return out


def validate_gw_causal_lag(
    lag_ms: float,
    max_light_travel_ms: float,
    pair_name: str,
    tolerance_ms: float = 0.5,
) -> float:
    """Reject acausal gravitational-wave arrival lags exceeding physical light-travel time."""
    if not math.isfinite(lag_ms):
        raise ContractViolationError(f"[GW:{pair_name}] Non-finite lag: {lag_ms}")
    if abs(lag_ms) > max_light_travel_ms + tolerance_ms:
        raise ContractViolationError(
            f"[GW:{pair_name}] Acausal lag {lag_ms:+.3f} ms exceeds physical light-travel limit "
            f"+/-{max_light_travel_ms:.2f} ms (+{tolerance_ms:.2f} ms tol)."
        )
    return float(lag_ms)


def check_periodogram_boundary_pin(
    best_freq: float,
    min_freq: float,
    max_freq: float,
    rel_margin: float = 0.02,
) -> bool:
    """Return True if a periodogram peak sits pinned at the search boundary (invalidating a periodicity claim)."""
    span = max_freq - min_freq
    if span <= 0:
        return True
    return (best_freq - min_freq) / span < rel_margin or (max_freq - best_freq) / span < rel_margin


def check_doppler_resolvability(
    df_hz: float,
    duration_s: float,
    min_drift_hz_s: float,
    max_drift_hz_s: float,
    measured_drift_hz_s: float,
    n_drift_steps: int = 81,
) -> dict[str, Any]:
    """Audit whether a de-drift measurement is physically resolvable by the instrument's (df_hz, duration_s).

    Prevents claiming physical Doppler drifts when `|drift| * duration_s < df_hz` (sub-channel ties
    where every trial drift traverses 0 channels and argmax defaults to `min_drift_hz_s`).
    """
    df = abs(float(df_hz))
    dur = max(float(duration_s), 1e-9)
    max_abs_grid = max(abs(float(min_drift_hz_s)), abs(float(max_drift_hz_s)))
    drift_res_hz_s = df / dur  # minimum resolvable drift rate (1 channel over full observation)
    max_grid_shift_hz = max_abs_grid * dur
    max_grid_channels = max_grid_shift_hz / max(df, 1e-12)
    meas_shift_hz = abs(float(measured_drift_hz_s)) * dur
    meas_channels = meas_shift_hz / max(df, 1e-12)
    step_hz_s = (max_drift_hz_s - min_drift_hz_s) / max(n_drift_steps - 1, 1)
    boundary_pinned = (
        abs(measured_drift_hz_s - min_drift_hz_s) <= 0.51 * step_hz_s
        or abs(measured_drift_hz_s - max_drift_hz_s) <= 0.51 * step_hz_s
    )
    # Count how many grid trials fall inside +/-0.5 channels of the measured trajectory (numerical tie band)
    n_equivalent_trials = max(1, int(round((drift_res_hz_s / max(step_hz_s, 1e-12)))))

    if max_grid_channels < 2.0:
        status = "DOPPLER_UNRESOLVED"
        resolvable = False
        reason = (
            f"Maximum grid sweep ({max_grid_shift_hz:.1f} Hz = {max_grid_channels:.3f} channels) is < 2 channels "
            f"(df={df:.2f} Hz, T={dur:.2f} s); all drift trials are numerically degenerate."
        )
    elif meas_channels < 1.0 and abs(measured_drift_hz_s) > 0.0:
        status = "DOPPLER_UNRESOLVED"
        resolvable = False
        reason = (
            f"Measured drift shift ({meas_shift_hz:.2f} Hz = {meas_channels:.3f} ch) is sub-channel "
            f"(drift resolution = +/-{drift_res_hz_s:.4f} Hz/s)."
        )
    elif boundary_pinned:
        status = "DOPPLER_BOUNDARY_PINNED"
        resolvable = False
        reason = (
            f"Measured drift {measured_drift_hz_s:+.4f} Hz/s sits pinned at search boundary "
            f"[{min_drift_hz_s:+.2f}, {max_drift_hz_s:+.2f}] Hz/s."
        )
    else:
        status = "DOPPLER_RESOLVED"
        resolvable = True
        reason = (
            f"Physically resolved: {meas_channels:.2f} channels traversed over {dur:.1f} s "
            f"(drift resolution = +/-{drift_res_hz_s:.4f} Hz/s)."
        )

    return {
        "status": status,
        "physically_resolvable": resolvable,
        "df_hz": round(df, 4),
        "duration_s": round(dur, 4),
        "drift_resolution_hz_s": round(drift_res_hz_s, 6),
        "drift_uncertainty_hz_s": round(0.5 * drift_res_hz_s, 6),
        "max_grid_channels_crossed": round(max_grid_channels, 4),
        "measured_channels_crossed": round(meas_channels, 4),
        "boundary_pinned": bool(boundary_pinned),
        "estimated_degenerate_grid_trials": min(n_drift_steps, n_equivalent_trials),
        "reason": reason,
    }


def validate_observational_coordinates(ra_deg: float | None, dec_deg: float | None) -> tuple[float | None, float | None]:
    """Never substitute (0.0, 0.0) for missing astronomical coordinates; return (None, None) if invalid."""
    if ra_deg is None or dec_deg is None:
        return None, None
    ra, dec = float(ra_deg), float(dec_deg)
    if not (math.isfinite(ra) and math.isfinite(dec)):
        return None, None
    if abs(ra) < 1e-9 and abs(dec) < 1e-9:
        return None, None
    if not (0.0 <= ra <= 360.0 and -90.0 <= dec <= 90.0):
        raise ContractViolationError(f"Invalid ICRS coordinates: RA={ra}, Dec={dec}")
    return ra, dec


def clopper_pearson_ci95(k: int, n: int) -> tuple[float, float]:
    """Exact two-sided 95% Clopper-Pearson binomial confidence interval (never claims 0.00% true FPR from small n)."""
    from scipy.stats import beta as beta_dist

    if n <= 0:
        return (0.0, 1.0)
    lo = 0.0 if k <= 0 else float(beta_dist.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k >= n else float(beta_dist.ppf(0.975, k + 1, n - k))
    return (round(lo, 5), round(hi, 5))
