"""AXIOM Genesis: Relativistic Klein-Gordon lattice verification (dispersion, energy conservation, causality)."""

from __future__ import annotations

from typing import Any

import numpy as np

from axiom.bridge import run_genesis


def verify_genesis_physics() -> dict[str, Any]:
    cfg_causal = {
        "nx": 512,
        "dx": 0.1,
        "dt": 0.02,
        "c": 1.0,
        "mass": 0.5,
        "lambda": 0.1,
        "n_steps": 600,
        "packet_sigma": 1.0,
        "packet_k0": 2.0,
        "packet_amp": 0.5,
        "periodic": True,
    }
    res_causal = run_genesis(cfg_causal)

    # Verify dispersion relation omega(k) = sqrt(c^2 k^2 + m^2) via temporal FFT of probe series
    probe = np.asarray(res_causal["probe_timeseries"], dtype=np.float64)
    probe = probe - np.mean(probe)
    freqs = np.fft.rfftfreq(len(probe), d=cfg_causal["dt"])
    spec = np.abs(np.fft.rfft(probe))
    omega_measured = float(2.0 * np.pi * freqs[int(np.argmax(spec))])
    omega_theory = float(
        np.sqrt((cfg_causal["c"] * cfg_causal["packet_k0"]) ** 2 + cfg_causal["mass"] ** 2)
    )

    return {
        "cfl_number": res_causal["cfl_number"],
        "cfl_valid": res_causal["cfl_valid"],
        "max_relative_energy_drift": res_causal["max_relative_energy_drift"],
        "light_cone_leakage": res_causal["light_cone_leakage"],
        "max_group_speed_measured": res_causal["max_group_speed_measured"],
        "omega_measured_rad_s": omega_measured,
        "omega_theory_rad_s": omega_theory,
        "dispersion_rel_error": abs(omega_measured - omega_theory) / max(omega_theory, 1e-9),
    }
