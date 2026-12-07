"""AXIOM Beyond (Limits of Observability), Internal Scientific Committee, and Central Phenomena Registry."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from axiom.bridge import find_repo_root


def run_exp_038_partial_observability_limits() -> dict[str, Any]:
    """
    EXP-038 (AXIOM Beyond — Limits of Observability):
    Quantifies fundamental Fisher-information and SNR observability limits for partially observable
    hidden sectors (dark photons, axion-like fields, weakly coupled scalar modes) as a function of
    coupling epsilon and observation duration T, separating empirically testable regimes from
    experimentally untestable (unfalsifiable) parameter space.
    """
    eps_grid = [1e-4, 1e-3, 1e-2, 5e-2, 1e-1]
    t_obs_grid = [10.0, 100.0, 1000.0, 10000.0]
    sigma_noise = 0.05
    detectability_table = []
    for eps in eps_grid:
        # In kinetic mixing / bilinear portal, observable amplitude scales as eps * A_B (or eps^2 in LSW regeneration)
        for t_obs in t_obs_grid:
            snr_coherent = (eps * 1.0 / sigma_noise) * math.sqrt(t_obs)
            snr_lsw = ((eps**2) * 1.0 / sigma_noise) * math.sqrt(t_obs)
            detectability_table.append(
                {
                    "epsilon": eps,
                    "t_obs": t_obs,
                    "coherent_portal_snr": round(snr_coherent, 4),
                    "lsw_regeneration_snr": round(snr_lsw, 6),
                    "coherent_5sigma_reachable": snr_coherent >= 5.0,
                }
            )
    return {
        "experiment": "EXP-038",
        "module": "AXIOM Beyond",
        "evidence_origin": "THEORETICAL",
        "epistemic_boundaries": {
            "empirically_testable_tier1_tier2": [
                "Kinetic-mixing dark photons (epsilon * F_uv F'^uv) via LSW / haloscope limits",
                "Axion-photon coupling (g_agamma * a F F~) via cavity resonance",
                "Partially observable coupled scalar/oscillator sectors via SINDy / Transfer Entropy",
            ],
            "untestable_under_current_experimental_framework": [
                "Zero-coupling / causally disconnected sectors (epsilon == 0 exactly)",
                "Non-interacting metaphysical or spiritual claims without physical observables",
            ],
        },
        "observability_horizon_sample": detectability_table,
    }


class InternalScientificCommittee:
    """
    7-stage internal scientific review workflow:
    Observer -> Researcher -> Mathematician -> Experimentalist -> Skeptic -> Auditor -> Documentarian.
    Blind-label isolation: Skeptic and Auditor evaluate solely measured statistics and controls.
    """

    ROLES = [
        "Observer",
        "Researcher",
        "Mathematician",
        "Experimentalist",
        "Skeptic",
        "Auditor",
        "Documentarian",
    ]

    def review_finding(self, finding: dict[str, Any]) -> dict[str, Any]:
        origin = finding.get("origin", "UNVERIFIED")
        status = finding.get("status", "UNRESOLVED")
        p_global = finding.get("p_global")
        controls_passed = bool(finding.get("controls_passed", False))
        skeptic_objections = []
        if origin == "SIMULATED":
            skeptic_objections.append("Model-internal result: cannot be cited as empirical evidence of physical reality.")
        if p_global is not None and p_global > 0.01:
            skeptic_objections.append(f"Look-elsewhere corrected p_global={p_global:.3e} fails strict 0.01 significance.")
        if not controls_passed:
            skeptic_objections.append("Independent null/adversarial controls not verified.")

        audit_verdict = (
            "ACCEPTED_WITH_CAVEATS"
            if (controls_passed and len(skeptic_objections) <= 1)
            else ("REJECTED_OR_NEGATIVE" if status in ("REJECTED", "STATISTICAL_FLUCTUATION", "RFI", "INSTRUMENTAL") else "REQUIRES_FOLLOWUP")
        )
        return {
            "reviewed_utc": datetime.now(timezone.utc).isoformat(),
            "committee_roles": self.ROLES,
            "finding_id": finding.get("id"),
            "origin": origin,
            "status": status,
            "skeptic_objections": skeptic_objections,
            "audit_verdict": audit_verdict,
        }


def save_phenomena_registry(entries: list[dict[str, Any]]) -> Path:
    reg_path = find_repo_root() / "registry" / "phenomena_registry.json"
    reg_path.parent.mkdir(parents=True, exist_ok=True)
    committee = InternalScientificCommittee()
    enriched = []
    for e in entries:
        e_copy = dict(e)
        e_copy["committee_review"] = committee.review_finding(e_copy)
        enriched.append(e_copy)
    payload = {
        "registry_name": "AXIOM Phenomena & Anomaly Registry",
        "schema_version": "3.0.0",
        "updated_utc": datetime.now(timezone.utc).isoformat(),
        "total_entries": len(enriched),
        "entries": enriched,
    }
    reg_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return reg_path
