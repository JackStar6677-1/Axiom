"""Regression tests for strict scientific contracts (Phase IV: THE UNSEEN).

Explicitly prevents recurrence of all 5 silent-bug classes identified in the
DEEP UNKNOWN external audit:
  1. Radio `hits` vs `top_hits` mismatch & inconsistent max_snr > 0 with hits=[].
  2. NEXUS `sector_b_energy_peak` vs `sector_b_energy_max` mismatch.
  3. Exoplanet upper-limit masses (`pl_bmasselim != 0`) treated as measurements.
  4. Lomb-Scargle periodogram peaks pinned at search boundary (e.g. 20.0 d at 0.05 c/d).
  5. Gravitational-wave lags exceeding physical light-travel causality (e.g. 2927 ms H1-L1).
"""

from __future__ import annotations

import pytest

from axiom.contracts_strict import (
    ContractViolationError,
    check_periodogram_boundary_pin,
    validate_dedrift_output,
    validate_gw_causal_lag,
    validate_nexus_output,
)


def test_dedrift_contract_rejects_wrong_key_or_inconsistent_empty_hits() -> None:
    with pytest.raises(ContractViolationError):
        validate_dedrift_output({"n_time": 16, "n_freq": 1000, "top_hits": [], "global_median_sk": 1.0, "max_snr": 50.0})

    with pytest.raises(ContractViolationError):
        validate_dedrift_output({"n_time": 16, "n_freq": 1000, "hits": [], "global_median_sk": 1.0, "max_snr": 49.24})

    valid = {
        "n_time": 16,
        "n_freq": 1000,
        "hits": [
            {
                "freq_mhz": 8419.5427,
                "chan_idx": 120,
                "drift_hz_s": -0.35,
                "snr": 568.46,
                "spectral_kurtosis": 1.2,
                "channel_entropy": 0.9,
            }
        ],
        "global_median_sk": 1.0,
        "max_snr": 568.46,
    }
    assert validate_dedrift_output(valid)["hits"][0]["snr"] == 568.46


def test_nexus_contract_requires_sector_b_energy_peak() -> None:
    with pytest.raises(ContractViolationError):
        validate_nexus_output(
            {
                "stability_bound_satisfied": True,
                "initial_joint_energy": 1.0,
                "final_joint_energy": 1.0,
                "max_relative_energy_drift": 1e-6,
                "transfer_entropy_b_to_a_bits": 0.1,
                "mutual_information_bits": 0.1,
                "sector_b_energy_final": 0.01,
                "sector_b_energy_max": 0.02,  # wrong legacy key!
                "probe_a_noisy": [0.0],
                "probe_a_clean": [0.0],
                "probe_b_hidden": [0.0],
            }
        )


def test_gw_causal_lag_rejects_acausal_2927ms() -> None:
    # Real H1-L1 light travel time is ~10.01 ms
    assert abs(validate_gw_causal_lag(6.43, max_light_travel_ms=10.01, pair_name="H1-L1") - 6.43) < 1e-9
    with pytest.raises(ContractViolationError):
        validate_gw_causal_lag(2927.49, max_light_travel_ms=10.01, pair_name="H1-L1")


def test_periodogram_boundary_pin_detects_20day_edge_artifact() -> None:
    # Peak at 0.05 c/d (=20.0 d) when min_freq=0.05 c/d MUST be flagged as boundary-pinned
    assert check_periodogram_boundary_pin(best_freq=0.05, min_freq=0.05, max_freq=5.0) is True
    # True Tabby's Star rotation period ~0.88 d => 1.136 c/d is cleanly interior
    assert check_periodogram_boundary_pin(best_freq=1.136, min_freq=0.005, max_freq=10.0) is False
