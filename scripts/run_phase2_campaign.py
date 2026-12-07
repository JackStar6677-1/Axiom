"""PROJECT AXIOM Phase II Scientific Campaign Runner: Audits Phase I and executes EXP-006 through EXP-024."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from axiom.bridge import find_repo_root
from axiom.daemon import PersistentJobQueue, collect_hardware_telemetry
from axiom.phase2_science import (
    run_exp_006_blind_sindy,
    run_exp_007_bidirectional_channel,
    run_exp_008_discovery_evolutionary,
    run_exp_009_gw170814_3detector,
    run_exp_010_018_019_020_real_gbt_abac,
    run_exp_011_multidim_transfer,
    run_exp_012_chemical_networks,
    run_exp_013_hard_abiotic_biosignatures,
    run_exp_014_015_016_physics_audits,
    run_exp_021_astrocontrol_interferometry,
    run_exp_022_024_heldout_sensitivity_and_blind_eval,
    run_exp_023_noaa_solar_correlation,
)


def audit_phase1_and_external_repos(results_dir: Path) -> dict[str, Any]:
    """Produce a transparent scientific integrity audit of Phase I ROC-AUC=1.000 results and external repos."""
    root = find_repo_root()
    eco = json.loads((root / "ecosystem" / "ecosystem_manifest.json").read_text(encoding="utf-8"))
    e1 = json.loads((results_dir / "exp_001_voyager_and_blind_seti.json").read_text(encoding="utf-8"))
    e2 = json.loads((results_dir / "exp_002_agnostic_biosignatures.json").read_text(encoding="utf-8"))
    e4 = json.loads((results_dir / "exp_004_hidden_portal_nexus.json").read_text(encoding="utf-8"))

    audit = {
        "audited_utc": datetime.now(timezone.utc).isoformat(),
        "phase1_roc_auc_1_000_root_cause_audit": {
            "EXP-001": {
                "phase1_reported_auc": e1["blind_benchmark"]["cortex_roc_auc"],
                "identified_weaknesses": [
                    "Train/test background windows were sampled from the SAME GBT scan (0011), lacking cross-scan independence.",
                    "Sample size (40 ctrl / 40 inj) was too small for tight confidence intervals.",
                    "Injected per-step SNR (4.5-11.0 -> integrated 18-44 sigma) sat far above the noise floor, saturating ROC-AUC at 1.000.",
                ],
                "phase2_remediation": "EXP-022 & EXP-024 train strictly on OFF-1 (0012), validate on OFF-2 (0014), and test blindly on held-out ON-2 (0013) across hard low-SNR (0.6-3.5 per step -> 2.4-14 sigma integrated) with 95% bootstrap CIs and false alarms/hr.",
            },
            "EXP-002": {
                "phase1_reported_auc": e2["observer_comparison"]["axiom_agnostic_observer"]["roc_auc"],
                "identified_weaknesses": [
                    "Abiotic control class contained only pure equilibrium worlds with tiny observational noise (0.8%), omitting realistic abiotic disequilibrium mechanisms.",
                ],
                "phase2_remediation": "EXP-013 introduces 60 hard abiotic false-positive atmospheres (M-dwarf UV CO2 photolysis producing O2+CO, and volcanic CO+CH4+H2 outgassing), measuring honest degradation of naive Gibbs disequilibrium vs context-aware photochemical filtering.",
            },
            "EXP-004": {
                "phase1_reported_auc": e4["overall_detection_roc_auc"],
                "identified_weaknesses": [
                    "Coupling epsilon up to 0.60 with low noise produced trivial separation; coupling equation was known in advance.",
                ],
                "phase2_remediation": "EXP-006 performs blind SINDy equation reconstruction with null-control eps=0 refutation; EXP-007 quantifies actual digital bit rate, BER, energy/bit, and eps=0 null capacity; EXP-008 logs discarded tachyonic regions.",
            },
        },
        "external_repositories_audit": eco["pinned_repositories"],
        "test_vs_science_distinction": (
            "Passing unit tests (`cargo test` / `pytest`) verifies software numerical correctness and conservation invariants, "
            "NOT the physical existence of speculative phenomena or extraterrestrial life."
        ),
    }
    (results_dir / "phase1_integrity_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return audit


def main() -> None:
    root = find_repo_root()
    results_dir = root / "results"
    fig_dir = results_dir / "figures"
    results_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    queue = PersistentJobQueue()
    can_run, hw_start = queue.can_execute_now()
    print(f"[DAEMON] Hardware telemetry at start: {hw_start} (can_execute={can_run})")

    print("[P0] Auditing Phase I results and pinned external repositories...")
    audit = audit_phase1_and_external_repos(results_dir)

    summary: dict[str, Any] = {
        "campaign_utc": datetime.now(timezone.utc).isoformat(),
        "hardware_start": hw_start,
        "phase1_audit": audit,
    }

    steps = [
        ("exp_010_018_019_020_real_gbt_abac", lambda: run_exp_010_018_019_020_real_gbt_abac(fig_dir)),
        ("exp_009_gw170814_3detector", lambda: run_exp_009_gw170814_3detector(fig_dir)),
        ("exp_022_024_heldout_sensitivity", lambda: run_exp_022_024_heldout_sensitivity_and_blind_eval(fig_dir)),
        ("exp_023_noaa_solar_correlation", lambda: run_exp_023_noaa_solar_correlation(fig_dir)),
        ("exp_013_hard_abiotic_biosignatures", lambda: run_exp_013_hard_abiotic_biosignatures(fig_dir)),
        ("exp_021_astrocontrol_interferometry", lambda: run_exp_021_astrocontrol_interferometry(fig_dir)),
        ("exp_006_blind_sindy", run_exp_006_blind_sindy),
        ("exp_007_bidirectional_channel", run_exp_007_bidirectional_channel),
        ("exp_008_discovery_evolutionary", run_exp_008_discovery_evolutionary),
        ("exp_011_multidim_transfer", run_exp_011_multidim_transfer),
        ("exp_012_chemical_networks", run_exp_012_chemical_networks),
        ("exp_014_015_016_physics_audits", run_exp_014_015_016_physics_audits),
    ]

    for key, fn in steps:
        jid = queue.enqueue(key, {"phase": 2})
        print(f"[PHASE-II] Running {key} (job={jid})...")
        res = fn()
        (results_dir / f"phase2_{key}.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        summary[key] = res
        queue.mark_complete(jid, "COMPLETED", {"output_file": f"results/phase2_{key}.json"})

    # EXP-017: Published scientific reproductions summary compiled directly from measured runs
    e1 = json.loads((results_dir / "exp_001_voyager_and_blind_seti.json").read_text(encoding="utf-8"))
    e3 = json.loads((results_dir / "exp_003_ligo_gw150914.json").read_text(encoding="utf-8"))
    e5 = json.loads((results_dir / "exp_005_quantum_and_continuum.json").read_text(encoding="utf-8"))
    e9 = summary["exp_009_gw170814_3detector"]
    summary["exp_017_published_reproductions"] = {
        "experiment": "EXP-017",
        "evidence_origin": "PUBLISHED_REPRODUCTION",
        "voyager1_gbt_2020_drift": {
            "measured_freq_mhz": e1["voyager1_calibration"]["top_hit"]["freq_mhz"],
            "measured_drift_hz_s": e1["voyager1_calibration"]["top_hit"]["drift_hz_s"],
            "published_expected_drift_range_hz_s": [-0.40, -0.35],
            "reproduced": -0.40 <= e1["voyager1_calibration"]["top_hit"]["drift_hz_s"] <= -0.35,
        },
        "ligo_gw150914_lag": {
            "measured_lag_ms": e3["lag_ms"],
            "published_abbott2016_lag_ms": 6.9,
            "within_1ms_tolerance": abs(abs(e3["lag_ms"]) - 6.9) <= 1.0,
        },
        "ligo_virgo_gw170814_3detector": {
            "measured_h1_l1_lag_ms": e9["h1_l1_lag_ms"],
            "published_abbott2017_h1_l1_approx_ms": 8.0,
            "all_3_baselines_causal": bool(e9["h1_l1_causal_ok"] and e9["h1_v1_causal_ok"] and e9["l1_v1_causal_ok"]),
        },
        "einstein_schwarzschild_deflection": {
            "max_rel_error": e5["continuum"]["max_schwarzschild_rel_error"],
            "reproduced_within_1pct": e5["continuum"]["max_schwarzschild_rel_error"] < 0.01,
        },
    }
    (results_dir / "phase2_exp_017_published_reproductions.json").write_text(
        json.dumps(summary["exp_017_published_reproductions"], indent=2), encoding="utf-8"
    )

    summary["hardware_end"] = collect_hardware_telemetry()
    (results_dir / "phase2_campaign_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("[PHASE-II] Campaign completed cleanly. Summary saved to results/phase2_campaign_summary.json")


if __name__ == "__main__":
    main()
