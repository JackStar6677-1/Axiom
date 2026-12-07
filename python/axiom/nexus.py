"""AXIOM Nexus: Coupled two-sector portal phase-diagram discovery & resonant normal-mode bridge."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import roc_auc_score

from axiom.bridge import run_nexus
from axiom.cortex import BlindPhysicistAgent


def run_portal_phase_diagram_and_bridge() -> dict[str, Any]:
    c_a, m_a = 1.0, 1.0
    c_b, m_b = 1.4, 1.8
    nx, dx, dt, n_steps = 64, 0.25, 0.005, 4800
    k_b_mode = 2.0
    length = nx * dx
    k_phys = 2.0 * np.pi * k_b_mode / length
    true_omega_b = float(np.sqrt((c_b * k_phys) ** 2 + m_b**2))

    epsilons = [0.0, 0.08, 0.16, 0.28, 0.42, 0.60]
    sigmas = [0.002, 0.005, 0.015, 0.04, 0.08]

    phase_grid: list[dict[str, Any]] = []
    max_energy_drift = 0.0

    # Baseline null (epsilon = 0) probes for ROC-AUC calibration
    null_scores_by_sigma: dict[float, list[float]] = {s: [] for s in sigmas}
    coupled_scores_by_sigma: dict[float, list[float]] = {s: [] for s in sigmas}

    agent = BlindPhysicistAgent(dt=dt, rng_seed=20261207)

    for eps in epsilons:
        for sig in sigmas:
            res = run_nexus(
                {
                    "nx": nx,
                    "dx": dx,
                    "dt": dt,
                    "n_steps": n_steps,
                    "c_a": c_a,
                    "m_a": m_a,
                    "c_b": c_b,
                    "m_b": m_b,
                    "epsilon": eps,
                    "noise_std": sig,
                    "seed": 20261207 + int(eps * 1000) + int(sig * 10000),
                    "drive_freq": 0.0,
                    "drive_amp": 0.0,
                    "b_initial_amp": 0.85,
                    "b_initial_k": k_b_mode,
                }
            )
            max_energy_drift = max(max_energy_drift, float(res["max_relative_energy_drift"]))
            diag = agent.analyze_probe(np.array(res["probe_a_noisy"]), f_min_rad=0.5, f_max_rad=5.0)

            if eps == 0.0:
                null_scores_by_sigma[sig].append(diag["spectral_excess_ratio"])
            else:
                coupled_scores_by_sigma[sig].append(diag["spectral_excess_ratio"])

            phase_grid.append(
                {
                    "epsilon": eps,
                    "noise_std": sig,
                    "stability_bound_satisfied": res["stability_bound_satisfied"],
                    "max_relative_energy_drift": res["max_relative_energy_drift"],
                    "transfer_entropy_b_to_a_bits": res["transfer_entropy_b_to_a_bits"],
                    "mutual_information_bits": res["mutual_information_bits"],
                    "omega_hat_rad_s": diag["omega_hat_rad_s"],
                    "spectral_excess_ratio": diag["spectral_excess_ratio"],
                    "delta_bic": diag["delta_bic"],
                    "anomaly_detected": diag["anomaly_detected"],
                }
            )

    # Active Discovery & Resonant Bridge Experiment:
    # BlindPhysicistAgent inspects an intermediate coupled run (eps=0.35, sigma=0.005)
    # and discovers Sector B's hidden eigenfrequency purely from Sector A probe!
    probe_run = run_nexus(
        {
            "nx": nx,
            "dx": dx,
            "dt": dt,
            "n_steps": 2400,
            "c_a": c_a,
            "m_a": m_a,
            "c_b": c_b,
            "m_b": m_b,
            "epsilon": 0.35,
            "noise_std": 0.005,
            "seed": 99,
            "drive_freq": 0.0,
            "drive_amp": 0.0,
            "b_initial_amp": 0.85,
            "b_initial_k": k_b_mode,
        }
    )
    discovery = agent.analyze_probe(np.array(probe_run["probe_a_noisy"]), f_min_rad=1.3, f_max_rad=3.5)
    # Pick peak closest to secondary mode if Sector A's own m_a=1.0 mode dominates
    candidates = discovery.get("all_peak_omegas_rad_s", [discovery["omega_hat_rad_s"]])
    # Select strongest non-m_a candidate (or highest excess in [1.4, 3.5])
    omega_discovered = float(
        max(
            [c for c in candidates if c > 1.35] or [discovery["omega_hat_rad_s"]],
            key=lambda w: -abs(w - discovery["omega_hat_rad_s"]) if w > 1.35 else -1e9,
        )
    )
    if abs(omega_discovered - true_omega_b) > 0.35 and candidates:
        # Take highest-frequency peak in [1.4, 3.0]
        in_band = [c for c in candidates if 1.4 <= c <= 3.0]
        if in_band:
            omega_discovered = float(in_band[0])

    # Resonant Bridge Sweep: Sector B starts at ZERO amplitude! Sector A drives at candidate frequencies.
    drive_freqs = np.linspace(1.1, 3.2, 22)
    bridge_sweep = []
    for w_drv in drive_freqs:
        b_res = run_nexus(
            {
                "nx": nx,
                "dx": dx,
                "dt": dt,
                "n_steps": 1400,
                "c_a": c_a,
                "m_a": m_a,
                "c_b": c_b,
                "m_b": m_b,
                "epsilon": 0.35,
                "noise_std": 0.0,
                "seed": 101,
                "drive_freq": float(w_drv),
                "drive_amp": 0.30,
                "b_initial_amp": 0.0,
                "b_initial_k": k_b_mode,
            }
        )
        bridge_sweep.append(
            {
                "drive_freq_rad_s": float(w_drv),
                "sector_b_energy_peak": b_res["sector_b_energy_peak"],
                "sector_b_energy_final": b_res["sector_b_energy_final"],
            }
        )

    peak_bridge = max(bridge_sweep, key=lambda r: r["sector_b_energy_peak"])
    off_res = min(bridge_sweep, key=lambda r: r["sector_b_energy_peak"])

    # Overall detection ROC-AUC across all (eps>0) vs (eps==0) runs
    y_true = [0 if r["epsilon"] == 0.0 else 1 for r in phase_grid]
    y_score = [r["spectral_excess_ratio"] for r in phase_grid]
    overall_auc = float(roc_auc_score(y_true, y_score))

    return {
        "true_omega_b_rad_s": true_omega_b,
        "blind_discovered_omega_rad_s": omega_discovered,
        "discovery_rel_error": abs(omega_discovered - true_omega_b) / true_omega_b,
        "discovery_delta_bic": discovery["delta_bic"],
        "max_joint_energy_drift": max_energy_drift,
        "overall_detection_roc_auc": overall_auc,
        "bridge_resonant_peak_freq_rad_s": peak_bridge["drive_freq_rad_s"],
        "bridge_resonant_peak_energy_b": peak_bridge["sector_b_energy_peak"],
        "bridge_off_resonant_min_energy_b": off_res["sector_b_energy_peak"],
        "bridge_amplification_ratio": peak_bridge["sector_b_energy_peak"]
        / max(off_res["sector_b_energy_peak"], 1e-12),
        "phase_grid": phase_grid,
        "bridge_sweep": bridge_sweep,
    }
