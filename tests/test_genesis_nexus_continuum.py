"""Tests for AXIOM Genesis, Nexus, and Continuum via the Rust engine."""

from __future__ import annotations

import pytest

from axiom.continuum import run_continuum_suite
from axiom.genesis import verify_genesis_physics
from axiom.nexus import run_portal_phase_diagram_and_bridge

pytestmark = pytest.mark.requires_rust


def test_genesis_klein_gordon_invariants() -> None:
    res = verify_genesis_physics()
    assert res["cfl_valid"]
    assert res["max_relative_energy_drift"] < 1e-6
    assert res["light_cone_leakage"] < 1e-8
    assert res["dispersion_rel_error"] < 0.06


def test_nexus_energy_conservation_and_resonant_bridge() -> None:
    res = run_portal_phase_diagram_and_bridge()
    assert res["max_joint_energy_drift"] < 1e-4
    assert res["overall_detection_roc_auc"] > 0.85
    assert res["bridge_amplification_ratio"] > 3.0


def test_continuum_schwarzschild_and_morris_thorne() -> None:
    res = run_continuum_suite()
    assert res["max_schwarzschild_rel_error"] < 0.015
    assert res["max_null_invariant_drift"] < 1e-6
    assert res["morris_thorne_audit"]["nec_violated"] is True
    assert res["morris_thorne_audit"]["requires_exotic_stress_energy"] is True
    assert res["morris_thorne_audit"]["max_local_tetrad_speed"] <= 1.0 + 1e-12
