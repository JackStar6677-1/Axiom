"""Regression tests for PROJECT AXIOM — PHASE IV: THE UNSEEN (EXP-053..EXP-064)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from axiom.bridge import find_repo_root


def _load_unseen(name: str) -> dict:
    p = find_repo_root() / "results" / "the_unseen" / name
    if not p.exists():
        pytest.skip(f"Phase IV artifact not generated yet: {name}")
    return json.loads(p.read_text(encoding="utf-8"))


def test_exp053_radio_dc_recovery_and_clean_off_scans() -> None:
    r = _load_unseen("exp_053_radio_recovery.json")
    assert r["evidence_origin"] == "OBSERVATIONAL_REAL"
    assert r["off2_recovered_top_hit"]["is_exact_dc_bin_artifact"] is True
    assert r["off3_recovered_top_hit"]["is_exact_dc_bin_artifact"] is True
    off_hits = sum(r["conditioned_clean_all_6scans"][k]["n_hits_ge_10"] for k in ("OFF1_0012", "OFF2_0014", "OFF3_0016"))
    assert off_hits == 0


def test_exp054_nexus_recovered_and_dt_converged() -> None:
    r = _load_unseen("exp_054_nexus_recovered.json")
    assert r["evidence_origin"] == "PHYSICAL_SIMULATION"
    assert r["best_resonance_overall"]["sector_b_energy_peak"] > 0.0
    assert r["eps0_null_max_energy_peak"] == 0.0
    assert r["dt_convergence_check"]["converged_within_2pct"] is True


def test_exp055_exoplanets_upper_limits_excluded() -> None:
    r = _load_unseen("exp_055_exoplanets_full_mc.json")
    assert r["evidence_origin"] == "OBSERVATIONAL_REAL"
    assert r["total_catalog_planets"] >= 5000
    assert r["n_excluded_upper_limits_bmasselim_radelim"] > 0
    assert r["n_strictly_verified_measured_planets"] > 500


def test_exp056_tabby_multiquarter_rotation_not_pinned() -> None:
    r = _load_unseen("exp_056_tabby_multiquarter.json")
    assert r["evidence_origin"] == "OBSERVATIONAL_REAL"
    assert r["quarters_analyzed"] >= 10
    assert r["boundary_pinned"] is False
    assert r["matches_published_0_88d_rotation"] is True


def test_exp057_gw_causal_enforcement() -> None:
    r = _load_unseen("exp_057_gw_multi_event_causal.json")
    assert r["evidence_origin"] == "OBSERVATIONAL_REAL"
    assert r["n_events_analyzed"] >= 10
    assert r["n_causal_recovered"] >= 3
    for ev in r["events"]:
        if ev.get("verdict") == "RECOVERED_CAUSAL":
            assert abs(ev["lags_ms"]["dt_H1_minus_L1_ms"]) <= 11.1


def test_exp061_nexus_ssh_v2_continuous_field_and_null() -> None:
    r = _load_unseen("exp_061_nexus_ssh_v2.json")
    assert r["evidence_origin"] == "PHYSICAL_SIMULATION"
    assert r["continuous_field_no_symbol_reset"] is True
    assert r["clean_coupled_regime"]["bit_exact_sha256_count"] == 4
    assert r["strict_decoupled_null_control"]["null_passed_zero_leakage"] is True


def test_exp062_blind_mechanism_discovery() -> None:
    r = _load_unseen("exp_062_blind_mechanism_discovery.json")
    assert r["mean_support_f1"] >= 0.90
    assert r["null_false_coupling_rate"] == 0.0


def test_exp063_bios_v4_unbiased_covariates() -> None:
    r = _load_unseen("exp_063_bios_v4_unbiased.json")
    assert r["zero_covariate_leakage_verified"] is True
    assert r["env_covariate_only_leakage_auc"] < 0.60
    assert 0.65 <= r["strict_ood_evaluation"]["random_forest_ood_roc_auc"] < 0.999


def test_exp064_adversarial_refutation_all_passed() -> None:
    r = _load_unseen("exp_064_adversarial_refutation.json")
    assert r["all_passed"] is True
    assert r["checks_passed"] == r["checks_total"]
    assert r["total_new_independent_observations"] >= 100
