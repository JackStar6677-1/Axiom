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
