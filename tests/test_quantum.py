"""Tests for AXIOM Quantum."""

from __future__ import annotations

from axiom.quantum import (
    simulate_dark_photon_portal,
    simulate_double_slit_complementarity,
    simulate_gjw_wormhole_channel,
)


def test_double_slit_complementarity_and_density_invariants() -> None:
    rows = simulate_double_slit_complementarity()
    for r in rows:
        assert r["audit_valid"]
        assert r["trace_error"] < 1e-12
        assert r["min_eigenvalue"] >= -1e-12
        assert r["V2_plus_D2"] <= 1.0 + 1e-9
    # Pure zero-dephasing case saturates equality V^2 + D^2 == 1
    assert abs(rows[0]["V2_plus_D2"] - 1.0) < 1e-9


def test_dark_photon_kinetic_mixing_matches_analytic() -> None:
    res = simulate_dark_photon_portal(epsilon=1e-3)
    assert res["max_relative_error_vs_analytic"] < 1e-4
    assert max(res["p_regenerated"]) > 0.0


def test_gjw_wormhole_causality_and_transmission() -> None:
    rows = simulate_gjw_wormhole_channel(g_couplings=(-1.2, 0.0, 1.2))
    by_g = {round(r["g_coupling"], 2): r["quantum_mutual_info_bits"] for r in rows}
    # At g=0, no causal information can cross from Left to Right
    assert by_g[0.0] < 1e-12
    # At nonzero coupling, quantum mutual information becomes strictly positive
    assert max(by_g[-1.2], by_g[1.2]) > 0.02
