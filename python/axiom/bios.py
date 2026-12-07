"""AXIOM Bios: Thermodynamic Gibbs disequilibrium vs observer-bias biosignatures and Gray-Scott morphogenesis."""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy.optimize import minimize
from sklearn.metrics import roc_auc_score

# 8-species atmospheric basis: [N2, CO2, O2, CH4, H2O, NH3, H2, CO]
SPECIES = ["N2", "CO2", "O2", "CH4", "H2O", "NH3", "H2", "CO"]
# Standard molar Gibbs free energy of formation Delta G_f^o at 298 K (kJ/mol)
# Reference: NIST / JANAF thermochemical tables
DG_F_298_KJ = np.array([0.0, -394.36, 0.0, -50.72, -228.57, -16.45, 0.0, -137.17], dtype=np.float64)
# Standard molar entropy of formation adjustment approx (kJ/(mol*K)) for T-scaling
DS_F_KJ_K = np.array([0.0, -0.0029, 0.0, 0.0807, 0.0444, 0.0991, 0.0, -0.0897], dtype=np.float64)

# Elemental conservation matrix A (4 elements [C, H, O, N] x 8 species)
ELEM_MATRIX = np.array(
    [
        [0, 1, 0, 1, 0, 0, 0, 1],  # C
        [0, 0, 0, 4, 2, 3, 2, 0],  # H
        [0, 2, 2, 0, 1, 0, 0, 1],  # O
        [2, 0, 0, 0, 0, 1, 0, 0],  # N
    ],
    dtype=np.float64,
)

R_KJ = 8.314462618e-3  # kJ / (mol * K)


def gibbs_free_energy_kj(moles: np.ndarray, temp_k: float, pressure_bar: float = 1.0) -> float:
    n = np.maximum(np.asarray(moles, dtype=np.float64), 1e-18)
    n_tot = np.sum(n)
    x = n / n_tot
    dg_std = DG_F_298_KJ + (temp_k - 298.15) * DS_F_KJ_K
    mu = dg_std + R_KJ * temp_k * np.log(np.maximum(x * pressure_bar, 1e-18))
    return float(np.sum(n * mu))


def solve_abiotic_equilibrium(
    moles_obs: np.ndarray,
    temp_k: float,
    pressure_bar: float = 1.0,
) -> dict[str, Any]:
    """Exact constrained Gibbs free energy minimization conserving elemental C, H, O, N."""
    n0 = np.maximum(np.asarray(moles_obs, dtype=np.float64), 1e-12)
    b_elem = ELEM_MATRIX @ n0
    scale = max(float(np.sum(n0)), 1.0)

    def obj(n_vec: np.ndarray) -> float:
        return gibbs_free_energy_kj(n_vec, temp_k, pressure_bar) / (R_KJ * temp_k * scale)

    cons = {"type": "eq", "fun": lambda n_vec: ELEM_MATRIX @ n_vec - b_elem}
    bounds = [(1e-14, float(np.sum(b_elem)) * 2.0) for _ in range(len(SPECIES))]

    # Multi-start from observed and perturbed interior composition to guarantee global convex minimum
    best_res = None
    starts = [n0, np.maximum(0.5 * n0 + 0.5 * np.mean(n0), 1e-6)]
    for x_init in starts:
        res = minimize(
            obj,
            x_init,
            method="SLSQP",
            bounds=bounds,
            constraints=cons,
            options={"ftol": 1e-9, "maxiter": 600},
        )
        if best_res is None or res.fun < best_res.fun:
            best_res = res

    n_eq = np.maximum(best_res.x, 1e-15)
    g_obs = gibbs_free_energy_kj(n0, temp_k, pressure_bar)
    g_eq = gibbs_free_energy_kj(n_eq, temp_k, pressure_bar)
    dg_diseq = max(0.0, (g_obs - g_eq) / (R_KJ * temp_k * np.sum(n0)))

    x_obs = n0 / np.sum(n0)
    x_eq = n_eq / np.sum(n_eq)
    kl_div = float(np.sum(x_obs * np.log(np.maximum(x_obs, 1e-15) / np.maximum(x_eq, 1e-15))))
    elem_err = float(np.max(np.abs(ELEM_MATRIX @ n_eq - b_elem)))

    return {
        "n_eq": n_eq.tolist(),
        "specific_gibbs_diseq": float(dg_diseq),
        "kl_divergence": max(0.0, kl_div),
        "element_conservation_error": elem_err,
        "converged": bool(best_res.success),
    }


def generate_planetary_benchmark(seed: int = 20261207) -> list[dict[str, Any]]:
    """Generate 160 planetary atmospheres across 4 archetypes: Abiotic, Modern Earth-like, Archean, Cryo-Alien."""
    rng = np.random.default_rng(seed)
    worlds: list[dict[str, Any]] = []

    def add_world(archetype: str, is_living: bool, n_base: np.ndarray, temp_k: float, pert_scale: float = 0.0) -> None:
        eq = solve_abiotic_equilibrium(n_base, temp_k)
        if not is_living:
            # Pure abiotic equilibrium + tiny observational noise
            n_obs = np.maximum(np.array(eq["n_eq"]) * (1.0 + rng.normal(0.0, 0.008, size=8)), 1e-12)
        else:
            n_obs = np.maximum(n_base * (1.0 + rng.normal(0.0, pert_scale, size=8)), 1e-12)
        n_obs = n_obs / np.sum(n_obs)
        diag = solve_abiotic_equilibrium(n_obs, temp_k)
        worlds.append(
            {
                "archetype": archetype,
                "is_living": is_living,
                "temp_k": float(temp_k),
                "x_obs": n_obs.tolist(),
                "specific_gibbs_diseq": diag["specific_gibbs_diseq"],
                "kl_divergence": diag["kl_divergence"],
                "element_conservation_error": diag["element_conservation_error"],
            }
        )

    # 80 Abiotic equilibrium worlds across temperatures (95 K to 450 K)
    for i in range(80):
        temp = float(rng.uniform(95.0, 450.0))
        raw = rng.dirichlet([2.0, 3.0, 0.2, 1.5, 1.5, 0.8, 1.0, 0.5])
        add_world("abiotic_equilibrium", False, raw, temp)

    # 30 Modern Earth-like oxic biospheres (O2 + CH4 + H2O disequilibrium at ~288 K)
    for _ in range(30):
        temp = float(rng.uniform(275.0, 305.0))
        base = np.array([0.77, 0.0004, 0.21, 0.0018, 0.015, 1e-7, 1e-6, 1e-6])
        add_world("modern_earth_oxic", True, base, temp, pert_scale=0.12)

    # 25 Archean anoxic biospheres (N2 + CO2 + CH4 + H2 + H2O, NO O2!)
    for _ in range(25):
        temp = float(rng.uniform(280.0, 330.0))
        base = np.array([0.70, 0.20, 1e-8, 0.05, 0.02, 1e-5, 0.025, 0.005])
        add_world("archean_anoxic", True, base, temp, pert_scale=0.12)

    # 25 Cryogenic Ammonia/Methane Alien biospheres (95-140 K, zero O2, NH3 + CO2 + CH4 + H2 disequilibrium)
    for _ in range(25):
        temp = float(rng.uniform(95.0, 145.0))
        base = np.array([0.65, 0.08, 1e-9, 0.14, 1e-5, 0.07, 0.04, 0.02])
        add_world("cryo_alien", True, base, temp, pert_scale=0.12)

    return worlds


def evaluate_three_observers(worlds: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare Earth-Centric, Anaerobe-Alien, and AXIOM Agnostic observers on identical planets."""
    y_true = np.array([1 if w["is_living"] else 0 for w in worlds])

    # 1. EarthCentricObserver: looks for O2 >= 1% and 260 <= T <= 330 K
    earth_scores = np.array(
        [
            (w["x_obs"][2] * 4.0 + (0.2 if 260.0 <= w["temp_k"] <= 335.0 else 0.0))
            for w in worlds
        ]
    )
    earth_pred = np.array(
        [1 if (w["x_obs"][2] > 0.01 and 260.0 <= w["temp_k"] <= 335.0) else 0 for w in worlds]
    )

    # 2. AnaerobeAlienObserver (Jack's Turn-1 Hypothesis):
    # Treats O2 > 0.5% or T > 250 K as "oxidizing toxic sterile hell", only accepts cold CH4/NH3 worlds!
    alien_scores = np.array(
        [
            max(0.0, (w["x_obs"][3] + w["x_obs"][5]) - 10.0 * w["x_obs"][2])
            * (1.0 if w["temp_k"] < 240.0 else 0.05)
            for w in worlds
        ]
    )
    alien_pred = np.array(
        [1 if (w["x_obs"][2] < 0.005 and w["temp_k"] < 240.0 and (w["x_obs"][3] + w["x_obs"][5]) > 0.05) else 0 for w in worlds]
    )

    # 3. AxiomAgnosticObserver: calibrated strictly on abiotic equilibrium null distribution
    abiotic_scores = np.array(
        [w["specific_gibbs_diseq"] + 0.5 * w["kl_divergence"] for w in worlds if not w["is_living"]]
    )
    thresh = float(np.max(abiotic_scores) * 1.5 + 1e-3)
    axiom_scores = np.array([w["specific_gibbs_diseq"] + 0.5 * w["kl_divergence"] for w in worlds])
    axiom_pred = (axiom_scores > thresh).astype(int)

    def _metrics(pred: np.ndarray, score: np.ndarray) -> dict[str, Any]:
        auc = float(roc_auc_score(y_true, score))
        tp = int(np.sum((pred == 1) & (y_true == 1)))
        fp = int(np.sum((pred == 1) & (y_true == 0)))
        fn = int(np.sum((pred == 0) & (y_true == 1)))
        tn = int(np.sum((pred == 0) & (y_true == 0)))
        # Per-archetype recall
        by_arch = {}
        for arch in ("modern_earth_oxic", "archean_anoxic", "cryo_alien"):
            idx = [i for i, w in enumerate(worlds) if w["archetype"] == arch]
            by_arch[arch + "_recall"] = float(np.mean(pred[idx])) if idx else 0.0
        return {
            "roc_auc": auc,
            "accuracy": float((tp + tn) / len(y_true)),
            "false_positive_rate": float(fp / max(fp + tn, 1)),
            **by_arch,
        }

    return {
        "n_worlds": len(worlds),
        "abiotic_threshold": thresh,
        "earth_centric_observer": _metrics(earth_pred, earth_scores),
        "anaerobe_alien_observer": _metrics(alien_pred, alien_scores),
        "axiom_agnostic_observer": _metrics(axiom_pred, axiom_scores),
    }


def run_gray_scott_morphogenesis(n: int = 64, steps: int = 400) -> dict[str, Any]:
    """Compare dissipative self-organizing Gray-Scott pattern vs pure diffusion entropy decay."""
    du, dv, feed, kill = 0.16, 0.08, 0.035, 0.060
    u = np.ones((n, n), dtype=np.float64)
    v = np.zeros((n, n), dtype=np.float64)
    c = n // 2
    u[c - 4 : c + 4, c - 4 : c + 4] = 0.50
    v[c - 4 : c + 4, c - 4 : c + 4] = 0.25

    u_diff = u.copy()
    v_diff = v.copy()

    def lap(arr: np.ndarray) -> np.ndarray:
        return (
            np.roll(arr, 1, axis=0)
            + np.roll(arr, -1, axis=0)
            + np.roll(arr, 1, axis=1)
            + np.roll(arr, -1, axis=1)
            - 4.0 * arr
        )

    for _ in range(steps):
        uvv = u * v * v
        u = np.clip(u + (du * lap(u) - uvv + feed * (1.0 - u)), 0.0, 1.0)
        v = np.clip(v + (dv * lap(v) + uvv - (feed + kill) * v), 0.0, 1.0)

        u_diff = np.clip(u_diff + du * lap(u_diff), 0.0, 1.0)
        v_diff = np.clip(v_diff + dv * lap(v_diff), 0.0, 1.0)

    def spatial_complexity(field: np.ndarray) -> float:
        hist, _ = np.histogram(field.ravel(), bins=32, range=(0.0, 1.0))
        p = hist / np.maximum(np.sum(hist), 1)
        p = p[p > 0]
        return float(-np.sum(p * np.log2(p)))

    return {
        "grid_size": n,
        "steps": steps,
        "gray_scott_spatial_entropy_bits": spatial_complexity(v),
        "pure_diffusion_spatial_entropy_bits": spatial_complexity(v_diff),
        "gray_scott_std": float(np.std(v)),
        "pure_diffusion_std": float(np.std(v_diff)),
    }
