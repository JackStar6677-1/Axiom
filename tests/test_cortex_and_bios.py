"""Tests for AXIOM Cortex and AXIOM Bios."""

from __future__ import annotations

import numpy as np
import pytest

from axiom.bios import (
    ELEM_MATRIX,
    evaluate_three_observers,
    generate_planetary_benchmark,
    run_gray_scott_morphogenesis,
    solve_abiotic_equilibrium,
)
from axiom.cortex import AgnosticAnomalyEnsemble, AgnosticFeatureExtractor
from axiom.spectrum import inject_synthetic_signal


def test_gibbs_minimization_conservation_and_nonnegativity() -> None:
    obs = np.array([0.77, 0.0004, 0.21, 0.0018, 0.015, 1e-6, 1e-6, 1e-6])
    eq = solve_abiotic_equilibrium(obs, temp_k=288.0)
    assert eq["converged"]
    assert eq["specific_gibbs_diseq"] >= -1e-9
    assert eq["element_conservation_error"] < 1e-7
    assert np.all(np.array(eq["n_eq"]) > 0.0)
    assert ELEM_MATRIX.shape == (4, 8)


def test_observer_bias_vs_agnostic_benchmark() -> None:
    worlds = generate_planetary_benchmark(seed=20261207)
    cmp = evaluate_three_observers(worlds)
    assert cmp["axiom_agnostic_observer"]["roc_auc"] > 0.95
    # Anaerobe alien observer must fail on modern Earth oxic worlds (Jack's Turn-1 thesis)
    assert cmp["anaerobe_alien_observer"]["modern_earth_oxic_recall"] < 0.05
    # Earth-centric observer must miss cryo-alien worlds
    assert cmp["earth_centric_observer"]["cryo_alien_recall"] < 0.05


def test_gray_scott_self_organization() -> None:
    res = run_gray_scott_morphogenesis(n=48, steps=250)
    assert res["gray_scott_spatial_entropy_bits"] > res["pure_diffusion_spatial_entropy_bits"]


@pytest.mark.requires_rust
def test_cortex_unsupervised_ensemble_separates_unseen_signal() -> None:
    rng = np.random.default_rng(42)
    ext = AgnosticFeatureExtractor()
    bg_train = [rng.normal(1.0, 0.05, size=(16, 128)).astype(np.float32) for _ in range(20)]
    x_tr = np.vstack([ext.extract_patch_features(p) for p in bg_train])
    ens = AgnosticAnomalyEnsemble(random_state=42).fit(x_tr)

    ctrl = rng.normal(1.0, 0.05, size=(16, 128)).astype(np.float32)
    inj, _ = inject_synthetic_signal(ctrl, 18.25, -2.794, "sinusoidal_fm", 8.0, rng)
    s_ctrl = ens.score(ext.extract_patch_features(ctrl)[None, :])[0]
    s_inj = ens.score(ext.extract_patch_features(inj)[None, :])[0]
    assert s_inj > s_ctrl + 2.0
