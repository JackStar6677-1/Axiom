"""Regression tests for PROJECT AXIOM — PHASE V: SPECTRAL FRONTIER (EXP-065..EXP-090)."""

from __future__ import annotations

import json
import numpy as np
import pytest

from axiom.atmos import (
    PlanetPhysicalParams,
    compute_transmission_spectrum,
    stellar_contamination_tlse,
)
from axiom.bridge import find_repo_root
from axiom.contracts_strict import (
    check_doppler_resolvability,
    clopper_pearson_ci95,
    validate_observational_coordinates,
)


def _load_v5(name: str) -> dict:
    p = find_repo_root() / "results" / "spectral_frontier" / name
    if not p.exists():
        pytest.skip(f"Phase V artifact not generated yet: {name}")
    return json.loads(p.read_text(encoding="utf-8"))


def test_contracts_strict_doppler_guard_and_coordinates() -> None:
    # Coarse resolution (2.861 kHz over 59 s): 4 Hz/s crosses < 0.09 channels -> DOPPLER_UNRESOLVED
    coarse = check_doppler_resolvability(
        df_hz=2861.02,
        duration_s=59.0,
        min_drift_hz_s=-4.0,
        max_drift_hz_s=4.0,
        measured_drift_hz_s=-4.0,
        n_drift_steps=41,
    )
    assert coarse["status"] == "DOPPLER_UNRESOLVED"
    assert coarse["physically_resolvable"] is False
    assert coarse["max_grid_channels_crossed"] < 0.2

    # Fine resolution (2.794 Hz over 54.76 s): 4 Hz/s crosses ~78 channels -> DOPPLER_RESOLVED
    fine = check_doppler_resolvability(
        df_hz=2.793968,
        duration_s=54.76,
        min_drift_hz_s=-4.0,
        max_drift_hz_s=4.0,
        measured_drift_hz_s=-0.35,
        n_drift_steps=161,
    )
    assert fine["status"] == "DOPPLER_RESOLVED"
    assert fine["physically_resolvable"] is True
    assert fine["max_grid_channels_crossed"] > 50.0

    # Coordinate (0, 0) guard
    assert validate_observational_coordinates(0.0, 0.0) == (None, None)
    assert validate_observational_coordinates(346.622, -5.041) == (346.622, -5.041)

    # Exact Clopper-Pearson 95% CI
    lo, hi = clopper_pearson_ci95(1, 100)
    assert 0.0 < lo < 0.01 < hi < 0.06


def test_axiom_atmos_forward_radiative_transfer_and_tlse() -> None:
    wl = np.linspace(0.6, 5.0, 120)
    planet = PlanetPhysicalParams(
        name="TEST-HJ",
        mass_me=150.0,
        radius_re=11.0,
        star_radius_rsun=1.0,
        star_teff_k=5700.0,
        eq_temp_k=1200.0,
    )
    clear = compute_transmission_spectrum(
        wl, planet, r0_re=11.0, temp_k=1200.0, log10_vmr={"H2O": -3.0, "CO2": -4.0}, log10_p_cloud_bar=1.0, n_layers=24
    )
    cloudy = compute_transmission_spectrum(
        wl, planet, r0_re=11.0, temp_k=1200.0, log10_vmr={"H2O": -3.0, "CO2": -4.0}, log10_p_cloud_bar=-4.5, n_layers=24
    )
    # Cloud deck must flatten peak-to-valley molecular amplitude
    assert np.ptp(clear) > 2.0 * np.ptp(cloudy)

    # Cool starspots on an M-dwarf must raise optical/NIR TLSE contamination above unity
    eps = stellar_contamination_tlse(wl, t_phot_k=3000.0, f_spot=0.15, dt_spot_k=450.0, f_fac=0.0, dt_fac_k=200.0)
    assert float(np.max(eps)) > 1.001
    assert np.all(np.isfinite(eps))


def test_exp065_doppler_downgrade_and_100null_ci() -> None:
    r = _load_v5("exp_065_doppler_and_contracts_audit.json")
    assert r["phase4_radio_audit_summary"]["n_marked_DOPPLER_UNRESOLVED"] == 17
    assert r["phase4_radio_audit_summary"]["external_audit_confirmed"] is True
    assert r["calibrated_100_null_fpr_audit"]["n_heldout_real_gbt_off1_patches"] == 100
    assert r["calibrated_100_null_fpr_audit"]["empirical_fpr"] <= 0.05


def test_exp066_067_kepler450d_and_super_iron_catalog_audit() -> None:
    r66 = _load_v5("exp_066_kepler450d_forensics.json")
    assert r66["evidence_origin"] == "OBSERVATIONAL_REAL"
    assert r66["exotic_matter_supported"] is False
    assert r66["n_ps_solutions_retrieved"] >= 8

    r67 = _load_v5("exp_067_catalog_discrepancies.json")
    assert r67["n_small_measured_planets_audited_R_le_3RE"] >= 500
    assert r67["n_super_iron_discrepancies_flagged"] >= 15
    assert r67["n_with_mixed_mass_radius_papers"] >= 10


def test_exp068_070_stellar_forensics_and_massive_tess_mining() -> None:
    r68 = _load_v5("exp_068_tic14630689_forensics.json")
    assert r68["n_sectors_analyzed"] >= 4
    assert "RED_GIANT" in r68["astrophysical_classification"]

    r70 = _load_v5("exp_070_massive_tess_mining.json")
    assert r70["n_new_independent_stars_analyzed"] >= 500
    assert r70["zero_waste_audit"]["disk_residue_bytes"] == 0


def test_exp071_078_axiom_atmos_real_spectra_and_zero_overclaims() -> None:
    r71 = _load_v5("exp_071_public_spectra_inventory.json")
    assert r71["total_public_spectra_records"] >= 1500
    r72 = _load_v5("exp_072_radiative_transfer_validation.json")
    assert r72["all_3_benchmarks_passed"] is True
    r73 = _load_v5("exp_073_wasp39b_retrieval.json")
    assert r73["retrieval"]["n_raw_archive_points"] >= 500
    assert r73["retrieval"]["best_model_by_bayesian_evidence"] == "M2_MOLECULAR_ATMOSPHERE"
    r74 = _load_v5("exp_074_multiplanet_molecular_comparison.json")
    assert r74["n_real_planets_retrieved"] >= 20
    r77 = _load_v5("exp_077_k218b_reanalysis.json")
    assert r77["ch4_h2o_degeneracy_and_biosignature_verdict"]["biosignature_confirmed"] is False
    r78 = _load_v5("exp_078_chemical_unknown_residuals.json")
    assert r78["exotic_chemistry_claimed"] is False


def test_exp079_082_bios5_and_hires_2_79hz_radio() -> None:
    r79 = _load_v5("exp_079_bios_v5_nonterrestrial.json")
    assert r79["zero_covariate_leakage_verified"] is True
    assert r79["env_covariate_leakage_auc"] < 0.60
    assert (
        r79["axiom_agnostic_8species_observer_ood"]["rf_ood_auc"]
        > r79["terrestrial_o2_biased_observer_ood"]["rf_ood_auc"]
    )

    r81 = _load_v5("exp_081_hires_radio_v2.json")
    assert r81["n_fine_res_scans_analyzed"] >= 4
    assert r81["all_scans_doppler_physically_resolved"] is True
    assert r81["zero_waste_http206_savings"]["gb_full_files_avoided"] >= 3.0


def test_exp084_089_isolated_nexus3_beyond_and_refutation() -> None:
    r84 = _load_v5("exp_084_nexus_v3_isolated.json")
    assert r84["clean_coupled_regime"]["sha256_exact_matches"] == 4
    assert r84["strict_eps0_side_channel_null_audit"]["zero_side_channel_leakage_verified"] is True
    assert r84["strict_eps0_side_channel_null_audit"]["sha256_exact_matches"] == 0

    r85 = _load_v5("exp_085_min_coupling_sweep.json")
    assert r85["eps0_null_strictly_failed"] is True
    assert r85["minimum_epsilon_achieving_sha256_exact"] is not None

    r87 = _load_v5("exp_087_axiom_beyond.json")
    assert r87["null_false_coupling_zero"] is True
    assert r87["small_amplitude_degeneracy_demonstrated"] is True

    r88 = _load_v5("exp_088_adversarial_refutation.json")
    assert r88["all_passed"] is True
    assert r88["checks_passed"] == r88["checks_total"] == 14

    r89 = _load_v5("exp_089_independent_reproduction.json")
    assert r89["all_repro_verified"] is True
