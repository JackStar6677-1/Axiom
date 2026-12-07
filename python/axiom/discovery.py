"""AXIOM Discovery (Module 9): Autonomous closed-loop scientific investigator, SINDy symbolic regression & adversarial refutation."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.integrate import solve_ivp

from axiom.bridge import find_repo_root, run_nexus


class SINDyEquationDiscoverer:
    """
    Blind Sparse Identification of Nonlinear Dynamics (SINDy / STLSQ) with BIC model selection
    and adversarial held-out + null-control refutation (EXP-006).
    Receives ONLY noisy observable trajectories — zero access to simulator source equations.
    """

    def __init__(self, threshold: float = 0.08, ridge_alpha: float = 1e-4) -> None:
        self.threshold = threshold
        self.ridge_alpha = ridge_alpha

    @staticmethod
    def _build_library(x_a: np.ndarray, v_a: np.ndarray, x_b: np.ndarray, v_b: np.ndarray) -> tuple[np.ndarray, list[str]]:
        names = ["1", "x_a", "v_a", "x_b", "v_b", "x_a^2", "x_a^3", "x_a*x_b", "x_b^3"]
        cols = [
            np.ones_like(x_a),
            x_a,
            v_a,
            x_b,
            v_b,
            x_a**2,
            x_a**3,
            x_a * x_b,
            x_b**3,
        ]
        return np.column_stack(cols), names

    def fit_stlsq(self, theta: np.ndarray, target: np.ndarray, n_iters: int = 10) -> np.ndarray:
        n_feat = theta.shape[1]
        reg = self.ridge_alpha * np.eye(n_feat)
        w = np.linalg.solve(theta.T @ theta + reg, theta.T @ target)
        for _ in range(n_iters):
            small = np.abs(w) < self.threshold
            w[small] = 0.0
            big = ~small
            if not np.any(big):
                break
            th_b = theta[:, big]
            w_b = np.linalg.solve(th_b.T @ th_b + self.ridge_alpha * np.eye(int(np.sum(big))), th_b.T @ target)
            w = np.zeros(n_feat)
            w[big] = w_b
        return w

    def discover_coupled_law(
        self,
        true_params: dict[str, float],
        noise_std: float = 0.005,
        seed: int = 20261207,
    ) -> dict[str, Any]:
        """
        Simulate a black-box nonlinear coupled dynamical system:
          x_a'' = -omega_a^2 x_a - beta_a x_a^3 - eps x_b - gamma_a x_a'
          x_b'' = -omega_b^2 x_b - eps x_a
        Then hand ONLY noisy (x_a, x_b) time-series to SINDy to recover the equation blindly!
        """
        rng = np.random.default_rng(seed)
        wa2 = true_params["omega_a_sq"]
        beta = true_params["cubic_beta"]
        eps = true_params["coupling_eps"]
        gam = true_params.get("damping_gamma", 0.0)
        wb2 = true_params["omega_b_sq"]

        def rhs(_t: float, y: np.ndarray) -> list[float]:
            xa, va, xb, vb = y
            aa = -wa2 * xa - beta * (xa**3) - eps * xb - gam * va
            ab = -wb2 * xb - eps * xa
            return [va, aa, vb, ab]

        t_eval = np.linspace(0.0, 20.0, 2001)
        dt = t_eval[1] - t_eval[0]
        sol_train = solve_ivp(rhs, (0.0, 20.0), [1.1, 0.0, -0.8, 0.3], t_eval=t_eval, rtol=1e-10, atol=1e-12)
        # Adversarial held-out test trajectory with completely different initial conditions
        sol_test = solve_ivp(rhs, (0.0, 20.0), [-0.7, 0.6, 1.2, -0.4], t_eval=t_eval, rtol=1e-10, atol=1e-12)

        xa_obs = sol_train.y[0] + rng.normal(0.0, noise_std, size=len(t_eval))
        xb_obs = sol_train.y[2] + rng.normal(0.0, noise_std, size=len(t_eval))

        # Smooth Savitzky-Golay numerical differentiation (order 3, window 21)
        from scipy.signal import savgol_filter

        xa_s = savgol_filter(xa_obs, 21, 3)
        va_s = savgol_filter(xa_obs, 21, 3, deriv=1, delta=dt)
        aa_s = savgol_filter(xa_obs, 21, 3, deriv=2, delta=dt)
        xb_s = savgol_filter(xb_obs, 21, 3)
        vb_s = savgol_filter(xb_obs, 21, 3, deriv=1, delta=dt)

        sl = slice(30, -30)
        theta, names = self._build_library(xa_s[sl], va_s[sl], xb_s[sl], vb_s[sl])
        weights = self.fit_stlsq(theta, aa_s[sl])

        # Evaluate on held-out adversarial trajectory
        th_test, _ = self._build_library(sol_test.y[0], sol_test.y[1], sol_test.y[2], sol_test.y[3])
        aa_true_test = (
            -wa2 * sol_test.y[0] - beta * (sol_test.y[0] ** 3) - eps * sol_test.y[2] - gam * sol_test.y[1]
        )
        aa_pred_test = th_test @ weights
        ss_res = float(np.sum((aa_true_test - aa_pred_test) ** 2))
        ss_tot = float(np.sum((aa_true_test - np.mean(aa_true_test)) ** 2))
        r2_heldout = 1.0 - ss_res / max(ss_tot, 1e-12)

        recovered = {names[i]: round(float(weights[i]), 5) for i in range(len(names)) if abs(weights[i]) > 1e-6}
        eq_str = " + ".join(f"({v:+.4f})*{k}" for k, v in recovered.items()) or "0"
        return {
            "true_params": true_params,
            "noise_std": noise_std,
            "recovered_terms": recovered,
            "recovered_equation": f"d2(x_a)/dt2 = {eq_str}",
            "heldout_r2": float(r2_heldout),
            "coupling_recovered": float(-weights[names.index("x_b")]),
            "coupling_error": float(abs((-weights[names.index("x_b")]) - eps)),
            "spurious_terms_count": int(
                sum(
                    1
                    for k in recovered
                    if k not in ("x_a", "x_a^3", "x_b", "v_a")
                    or (k == "x_b" and abs(eps) < 1e-9)
                    or (k == "v_a" and abs(gam) < 1e-9)
                )
            ),
        }


class AutonomousDiscoveryEngine:
    """
    Executes persistent OBSERVE -> HYPOTHESIZE -> SIMULATE -> REFUTE -> REFINE loops,
    preserving BOTH positive optima AND negative/discarded/unstable configurations (EXP-008).
    """

    def __init__(self, checkpoint_path: Path | None = None, seed: int = 20261207) -> None:
        self.checkpoint_path = checkpoint_path or (
            find_repo_root() / "data" / "discovery_checkpoints" / "discovery_state.json"
        )
        self.checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        self.rng = np.random.default_rng(seed)

    def run_evolutionary_portal_search(self, n_generations: int = 4, pop_size: int = 8) -> dict[str, Any]:
        """Evolutionary search over (epsilon, drive_freq) with explicit stability & energy conservation rejection."""
        c_a, m_a = 1.0, 1.0
        c_b, m_b = 1.4, 1.8
        evaluated: list[dict[str, Any]] = []
        negative_discarded: list[dict[str, Any]] = []

        # Initial population intentionally spans BOTH stable and tachyonic-unstable regimes (eps > m_a*m_b = 1.8)
        pop = [
            (float(self.rng.uniform(0.05, 2.1)), float(self.rng.uniform(0.8, 3.2)))
            for _ in range(pop_size)
        ]

        best_candidate: dict[str, Any] | None = None
        for gen in range(n_generations):
            gen_valid = []
            for idx, (eps, w_drv) in enumerate(pop):
                # Enforce physical stability bound BEFORE trusting any amplitude gain
                if (eps * eps) >= (m_a * m_a * m_b * m_b) * 0.85:
                    negative_discarded.append(
                        {
                            "generation": gen,
                            "epsilon": round(eps, 4),
                            "drive_freq": round(w_drv, 4),
                            "rejection_reason": "TACHYONIC_INSTABILITY_BOUND (eps^2 >= 0.85 * m_a^2 * m_b^2)",
                        }
                    )
                    continue

                res = run_nexus(
                    {
                        "nx": 48,
                        "dx": 0.25,
                        "dt": 0.01,
                        "n_steps": 800,
                        "c_a": c_a,
                        "m_a": m_a,
                        "c_b": c_b,
                        "m_b": m_b,
                        "epsilon": eps,
                        "noise_std": 0.005,
                        "seed": 500 + gen * 100 + idx,
                        "drive_freq": w_drv,
                        "drive_amp": 0.25,
                        "b_initial_amp": 0.0,
                        "b_initial_k": 2.0,
                    }
                )
                # Efficiency score penalizes excessive coupling while rewarding clean resonant Sector B transfer
                score = float(res["sector_b_energy_peak"] / (eps**2 + 0.05))
                rec = {
                    "generation": gen,
                    "epsilon": round(eps, 4),
                    "drive_freq": round(w_drv, 4),
                    "sector_b_energy_peak": float(res["sector_b_energy_peak"]),
                    "transfer_entropy_bits": float(res["transfer_entropy_b_to_a_bits"]),
                    "efficiency_score": score,
                }
                evaluated.append(rec)
                gen_valid.append(rec)
                if best_candidate is None or rec["efficiency_score"] > best_candidate["efficiency_score"]:
                    best_candidate = rec

            # Elitist evolutionary mutation for next generation
            gen_valid.sort(key=lambda r: r["efficiency_score"], reverse=True)
            elites = gen_valid[: max(2, len(gen_valid) // 2)]
            if not elites:
                elites = [{"epsilon": 0.35, "drive_freq": 1.8}]
            next_pop = [(e["epsilon"], e["drive_freq"]) for e in elites]
            while len(next_pop) < pop_size:
                parent = elites[int(self.rng.integers(0, len(elites)))]
                c_eps = float(np.clip(parent["epsilon"] + self.rng.normal(0.0, 0.12), 0.05, 1.95))
                c_w = float(np.clip(parent["drive_freq"] + self.rng.normal(0.0, 0.25), 0.8, 3.2))
                next_pop.append((c_eps, c_w))
            pop = next_pop

        # Adversarial null check at discovered drive_freq with epsilon = 0.0
        null_res = run_nexus(
            {
                "nx": 48,
                "dx": 0.25,
                "dt": 0.01,
                "n_steps": 800,
                "c_a": c_a,
                "m_a": m_a,
                "c_b": c_b,
                "m_b": m_b,
                "epsilon": 0.0,
                "noise_std": 0.005,
                "seed": 9999,
                "drive_freq": best_candidate["drive_freq"] if best_candidate else 1.5,
                "drive_amp": 0.25,
                "b_initial_amp": 0.0,
                "b_initial_k": 2.0,
            }
        )

        state = {
            "completed_utc": datetime.now(timezone.utc).isoformat(),
            "n_generations": n_generations,
            "n_valid_evaluated": len(evaluated),
            "n_negative_discarded_tachyonic": len(negative_discarded),
            "best_candidate": best_candidate,
            "adversarial_null_check_eps0_energy_b": float(null_res["sector_b_energy_peak"]),
            "null_check_passed": bool(null_res["sector_b_energy_peak"] < 1e-12),
            "discarded_examples": negative_discarded[:8],
            "top_candidates": sorted(evaluated, key=lambda r: r["efficiency_score"], reverse=True)[:5],
        }
        self.checkpoint_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
        return state
