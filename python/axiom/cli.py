"""Unified CLI entrypoint for PROJECT AXIOM."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

from axiom.bridge import find_axiom_cli, find_repo_root


def cmd_status() -> int:
    root = find_repo_root()
    print(f"PROJECT AXIOM Repository: {root}")
    try:
        cli = find_axiom_cli()
        print(f"Rust Engine Binary:       {cli}")
    except FileNotFoundError as exc:
        print(f"Rust Engine Binary:       MISSING ({exc})")
        return 1

    mp = root / "data" / "manifest.json"
    if mp.exists():
        m = json.loads(mp.read_text(encoding="utf-8"))
        print(f"Tracked Datasets:         {len(m.get('datasets', {}))}")
        for k, v in m.get("datasets", {}).items():
            print(f"  - {k}: {v.get('size_bytes', 0) / (1024*1024):.2f} MB (sha256={v.get('sha256', '')[:12]}...)")
    else:
        print("Tracked Datasets:         0 (run `axiom fetch-data`)")
    return 0


def cmd_fetch_data() -> int:
    from axiom.atlas import fetch_all_datasets

    res = fetch_all_datasets()
    print(json.dumps(res, indent=2))
    return 0


def cmd_run_experiments() -> int:
    script = find_repo_root() / "scripts" / "run_all_experiments.py"
    proc = subprocess.run([sys.executable, str(script)], check=False)
    return proc.returncode


def cmd_run_phase2() -> int:
    script = find_repo_root() / "scripts" / "run_phase2_campaign.py"
    proc = subprocess.run([sys.executable, str(script)], check=False)
    return proc.returncode


def cmd_observatory(port: int = 8765) -> int:
    from axiom.observatory import serve_observatory

    serve_observatory(host="127.0.0.1", port=port)
    return 0


def cmd_audit() -> int:
    root = find_repo_root()
    results_dir = root / "results"
    required = [
        results_dir / "exp_001_voyager_and_blind_seti.json",
        results_dir / "exp_002_agnostic_biosignatures.json",
        results_dir / "exp_003_ligo_gw150914.json",
        results_dir / "exp_004_hidden_portal_nexus.json",
        results_dir / "exp_005_quantum_and_continuum.json",
    ]
    missing = [str(p.name) for p in required if not p.exists()]
    if missing:
        print(f"AUDIT FAILED: Missing experiment outputs: {missing}. Run `axiom run-experiments` first.")
        return 1

    e1 = json.loads(required[0].read_text(encoding="utf-8"))
    e2 = json.loads(required[1].read_text(encoding="utf-8"))
    e3 = json.loads(required[2].read_text(encoding="utf-8"))
    e4 = json.loads(required[3].read_text(encoding="utf-8"))
    e5 = json.loads(required[4].read_text(encoding="utf-8"))

    checks = [
        ("Voyager 1 GBT blind recovery SNR > 20", e1["voyager1_calibration"]["top_hit"]["snr"] > 20.0),
        ("AXIOM Cortex blind SETI ROC-AUC > 0.90", e1["blind_benchmark"]["cortex_roc_auc"] > 0.90),
        ("Agnostic Biosignature ROC-AUC > 0.95", e2["observer_comparison"]["axiom_agnostic_observer"]["roc_auc"] > 0.95),
        ("LIGO GW150914 causal time-lag <= 10.05 ms", abs(e3["lag_ms"]) <= 10.05),
        ("Genesis Klein-Gordon energy drift < 1e-6", e5["genesis"]["max_relative_energy_drift"] < 1e-6),
        ("Genesis light-cone leakage < 1e-8", e5["genesis"]["light_cone_leakage"] < 1e-8),
        ("Nexus joint energy drift < 1e-4", e4["max_joint_energy_drift"] < 1e-4),
        ("Quantum double-slit V^2+D^2 <= 1", all(r["V2_plus_D2"] <= 1.0 + 1e-9 for r in e5["quantum_double_slit"])),
        ("Quantum GJW causality at g=0 (I < 1e-12)", any(abs(r["g_coupling"]) < 1e-12 and r["quantum_mutual_info_bits"] < 1e-12 for r in e5["quantum_gjw_channel"])),
        ("Continuum Schwarzschild GR error < 1.5%", e5["continuum"]["max_schwarzschild_rel_error"] < 0.015),
        ("Continuum Morris-Thorne NEC violation flagged", e5["continuum"]["morris_thorne_audit"]["nec_violated"] is True),
    ]

    all_ok = True
    for label, ok in checks:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {label}")
        if not ok:
            all_ok = False

    if all_ok:
        p2_path = results_dir / "phase2_campaign_summary.json"
        if p2_path.exists():
            p2 = json.loads(p2_path.read_text(encoding="utf-8"))
            p2_checks = [
                ("Phase II GBT ABAC 4-scan channels >= 3.5M", p2["exp_010_018_019_020_real_gbt_abac"]["total_channels_scanned"] >= 3_500_000),
                ("Phase II GW170814 3-detector causality", p2["exp_009_gw170814_3detector"]["h1_l1_causal_ok"] and p2["exp_009_gw170814_3detector"]["h1_v1_causal_ok"]),
                ("Phase II EXP-006 SINDy blind null passed", p2["exp_006_blind_sindy"]["adversarial_null_passed"]),
                ("Phase II EXP-007 bidirectional null passed", p2["exp_007_bidirectional_channel"]["causal_null_passed"]),
                ("Phase II EXP-008 discovery null passed", p2["exp_008_discovery_evolutionary"]["null_check_passed"]),
                ("Phase II EXP-013 context-aware biosignatures > 0.95", p2["exp_013_hard_abiotic_biosignatures"]["context_aware_roc_auc_ci95"]["point"] > 0.95),
                ("Phase II EXP-016 all 4 adversarial checks passed", p2["exp_014_015_016_physics_audits"]["exp_016_adversarial_causality_audit"]["all_4_adversarial_checks_passed"]),
                ("Phase II EXP-022/024 cross-scan held-out calibrated AUC > 0.75", p2["exp_022_024_heldout_sensitivity"]["overall_calibrated_triage_roc_auc_ci95"]["point"] > 0.75),
            ]
            for label, ok in p2_checks:
                status = "PASS" if ok else "FAIL"
                print(f"[{status}] {label}")
                if not ok:
                    all_ok = False
    if all_ok:
        p3_path = results_dir / "phase3_campaign_summary.json"
        if p3_path.exists():
            p3 = json.loads(p3_path.read_text(encoding="utf-8"))
            p3_checks = [
                ("Phase III EXP-025 GW170814 exact triangle closure (0.000 ms)", p3["exp_025_gw170814_closure_fix"]["matched_filter_lags_ms"]["triangle_closure_exact"]),
                ("Phase III EXP-026 OFF-1 spike burst forensics completed", p3["exp_026_forensics_48_off1_spikes"]["off1_spikes_analyzed"] >= 48),
                ("Phase III EXP-028 real Kepler Q16 Tabby dip > 15%", p3["exp_028_historical_lab"]["real_tabbys_star_kepler_q16"]["max_dip_depth_pct"] > 15.0),
                ("Phase III EXP-035/036 NEXUS-SSH 100% CRC + eps=0 0% CRC", p3["exp_035_036_037_nexus_ssh"]["coupled_low_noise_summary"]["crc_pass_rate"] == 1.0 and p3["exp_035_036_037_nexus_ssh"]["null_zero_crc_valid"]),
                ("Phase III EXP-042 quantum no-signaling g=0", p3["exp_042_quantum_capacity"]["no_signaling_g0_verified"]),
                ("Phase III EXP-049 live 3-project 86-byte TCP integration", p3["exp_049_live_3project_integration"]["end_to_end_verified"]),
                ("Phase III EXP-050 reserved ON3/OFF3 Cortex > Linear (p < 0.01)", p3["exp_050_reserved_scan_paired_stats"]["paired_unsup_vs_linear"]["paired_bootstrap_p_value"] < 0.01),
            ]
            for label, ok in p3_checks:
                status = "PASS" if ok else "FAIL"
                print(f"[{status}] {label}")
                if not ok:
                    all_ok = False
    if all_ok:
        geo_path = results_dir / "geolocator" / "geolocator_off1_summary.json"
        if geo_path.exists():
            g = json.loads(geo_path.read_text(encoding="utf-8"))
            off1_dec = g["coordinates_verified"]["scans"]["OFF1_0012"]["dec_deg"]
            tn_off1 = g["continuum_and_forensics"]["time_normalized_narrowband_control"]["OFF1_0012"]["channels_ge_6sigma"]
            sats_1deg = g["historical_satellites_july2020"]["satellites_inside_1deg_of_off1"]
            g_ok = (
                abs(off1_dec - 13.403784) < 0.01
                and tn_off1 == 0
                and sats_1deg == 0
                and g["blp23_raw_polarimetry"]["http_range_206_verified"] is True
                and g["astrocontrol_virtual_replay"]["evidence_origin"] == "SIMULATED_INSTRUMENT"
            )
            print(f"[{'PASS' if g_ok else 'FAIL'}] Phase IV EXP-051 GEOLOCATOR OFF-1 resolved (+1 deg N, 0 spikes time-norm, BLP23 Stokes)")
            if not g_ok:
                all_ok = False
    if all_ok:
        u64_path = results_dir / "the_unseen" / "exp_064_adversarial_refutation.json"
        if u64_path.exists():
            u64 = json.loads(u64_path.read_text(encoding="utf-8"))
            u_ok = bool(u64.get("all_passed")) and int(u64.get("total_new_independent_observations", 0)) >= 100
            print(
                f"[{'PASS' if u_ok else 'FAIL'}] Phase IV THE UNSEEN (EXP-053..064): "
                f"{u64.get('checks_passed')}/{u64.get('checks_total')} checks, "
                f"{u64.get('total_new_independent_observations')} new real sky obs across {u64.get('instruments_observed')}"
            )
            if not u_ok:
                all_ok = False
        v5_path = root / "results" / "spectral_frontier" / "exp_088_adversarial_refutation.json"
        v5_syn = root / "results" / "spectral_frontier" / "exp_090_integrated_synthesis.json"
        if v5_path.exists() and v5_syn.exists():
            v5 = json.loads(v5_path.read_text(encoding="utf-8"))
            vs = json.loads(v5_syn.read_text(encoding="utf-8")).get("summary_metrics", {})
            v5_ok = bool(v5.get("all_passed")) and int(vs.get("new_independent_tess_stars_mined", 0)) >= 500
            print(
                f"[{'PASS' if v5_ok else 'FAIL'}] Phase V SPECTRAL FRONTIER (EXP-065..090): "
                f"{v5.get('checks_passed')}/{v5.get('checks_total')} checks, "
                f"{vs.get('new_independent_tess_stars_mined')} TESS stars, "
                f"{vs.get('real_exoplanet_atmospheres_retrieved')} real atmospheres, "
                f"{vs.get('fine_res_radio_scans_2_79hz')} fine-res 2.79 Hz scans"
            )
            if not v5_ok:
                all_ok = False
    if all_ok:
        print("ALL SCIENTIFIC & MATHEMATICAL INVARIANTS VERIFIED")
        return 0
    print("AUDIT FAILED")
    return 1


def cmd_geolocate(no_desktop: bool = False) -> int:
    from axiom.geolocator import run_off1_geolocator_investigation
    from axiom.geolocator_viz import export_geolocator_desktop_package

    summary = run_off1_geolocator_investigation(save_results=True)
    if not no_desktop:
        paths = export_geolocator_desktop_package(summary)
        print(json.dumps({"classification": summary["final_classification"], "exported": paths}, indent=2))
    else:
        print(json.dumps({"classification": summary["final_classification"]}, indent=2))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(prog="axiom", description="PROJECT AXIOM Scientific CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("fetch-data")
    sub.add_parser("run-experiments")
    sub.add_parser("run-phase2")
    obs_p = sub.add_parser("observatory")
    obs_p.add_argument("--port", type=int, default=8765)
    geo_p = sub.add_parser("geolocate")
    geo_p.add_argument("--no-desktop", action="store_true")

    cln_p = sub.add_parser("cleanup")
    cln_p.add_argument("--dry-run", action="store_true")
    cln_p.add_argument("--safe", action="store_true")
    cln_p.add_argument("--distributed", action="store_true")

    st_p = sub.add_parser("storage")
    st_p.add_argument("action", choices=["audit"])

    cl_p = sub.add_parser("cluster")
    cl_p.add_argument("action", choices=["status", "benchmark"])

    sub.add_parser("maintenance")
    sub.add_parser("audit")
    args = parser.parse_args()

    if args.cmd == "status":
        raise SystemExit(cmd_status())
    if args.cmd == "fetch-data":
        raise SystemExit(cmd_fetch_data())
    if args.cmd == "run-experiments":
        raise SystemExit(cmd_run_experiments())
    if args.cmd == "run-phase2":
        raise SystemExit(cmd_run_phase2())
    if args.cmd == "observatory":
        raise SystemExit(cmd_observatory(port=args.port))
    if args.cmd == "geolocate":
        raise SystemExit(cmd_geolocate(no_desktop=args.no_desktop))
    if args.cmd == "cleanup":
        from axiom.janitor import run_cleanup
        print(json.dumps(run_cleanup(dry_run=args.dry_run or not args.safe, distributed=args.distributed), indent=2))
        raise SystemExit(0)
    if args.cmd == "storage":
        from axiom.janitor import audit_storage
        print(json.dumps(audit_storage(), indent=2))
        raise SystemExit(0)
    if args.cmd == "cluster":
        from axiom.distributed import get_cluster_status, run_cluster_benchmark
        out = get_cluster_status() if args.action == "status" else run_cluster_benchmark()
        print(json.dumps(out, indent=2))
        raise SystemExit(0)
    if args.cmd == "maintenance":
        from axiom.janitor import export_maintenance_reports, run_cleanup
        res = run_cleanup(dry_run=False, distributed=False)
        exp = export_maintenance_reports(res)
        print(json.dumps({"cleanup": res, "reports": exp}, indent=2))
        raise SystemExit(0)
    if args.cmd == "audit":
        raise SystemExit(cmd_audit())
