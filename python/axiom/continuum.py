"""AXIOM Continuum: Relativistic geodesic lensing validation and Morris-Thorne NEC audit."""

from __future__ import annotations

from typing import Any

from axiom.bridge import run_continuum


def run_continuum_suite() -> dict[str, Any]:
    impact_params = [30.0, 45.0, 60.0, 80.0, 100.0, 140.0, 200.0]
    schwarzschild_curve = []
    for b in impact_params:
        res = run_continuum(
            {
                "metric": {"kind": "Schwarzschild", "rs": 1.0},
                "impact_parameter": b,
                "r_start": max(3000.0, b * 40.0),
                "d_lambda": 0.5,
                "max_steps": 40000,
            }
        )
        schwarzschild_curve.append(
            {
                "impact_parameter_rs": b,
                "deflection_rad": res["deflection_rad"],
                "analytical_gr_deflection_rad": res["analytical_gr_deflection_rad"],
                "relative_deflection_error": res["relative_deflection_error"],
                "max_null_invariant_drift": res["max_null_invariant_drift"],
            }
        )

    wormhole_audit = run_continuum(
        {
            "metric": {"kind": "MorrisThorne", "r0": 1.0, "redshift_alpha": 0.0},
            "impact_parameter": 0.0,
            "r_start": 10.0,
            "d_lambda": 0.01,
            "max_steps": 1000,
        }
    )

    return {
        "schwarzschild_curve": schwarzschild_curve,
        "max_schwarzschild_rel_error": max(r["relative_deflection_error"] for r in schwarzschild_curve),
        "max_null_invariant_drift": max(r["max_null_invariant_drift"] for r in schwarzschild_curve),
        "morris_thorne_audit": wormhole_audit,
    }
