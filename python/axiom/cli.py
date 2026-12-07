"""Unified CLI entrypoint for PROJECT AXIOM."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

from axiom.atlas import fetch_all_datasets, manifest_path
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

    mp = manifest_path()
    if mp.exists():
        m = json.loads(mp.read_text(encoding="utf-8"))
        print(f"Tracked Datasets:         {len(m.get('datasets', {}))}")
        for k, v in m.get("datasets", {}).items():
            print(f"  - {k}: {v.get('size_bytes', 0) / (1024*1024):.2f} MB (sha256={v.get('sha256', '')[:12]}...)")
    else:
        print("Tracked Datasets:         0 (run `axiom fetch-data`)")
    return 0


def cmd_fetch_data() -> int:
    res = fetch_all_datasets()
    print(json.dumps(res, indent=2))
    return 0


def cmd_run_experiments() -> int:
    script = find_repo_root() / "scripts" / "run_all_experiments.py"
    proc = subprocess.run([sys.executable, str(script)], check=False)
    return proc.returncode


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
        print("ALL SCIENTIFIC & MATHEMATICAL INVARIANTS VERIFIED")
        return 0
    print("AUDIT FAILED")
    return 1


def main() -> None:
    parser = argparse.ArgumentParser(prog="axiom", description="PROJECT AXIOM Scientific CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("fetch-data")
    sub.add_parser("run-experiments")
    sub.add_parser("audit")
    args = parser.parse_args()

    if args.cmd == "status":
        raise SystemExit(cmd_status())
    if args.cmd == "fetch-data":
        raise SystemExit(cmd_fetch_data())
    if args.cmd == "run-experiments":
        raise SystemExit(cmd_run_experiments())
    if args.cmd == "audit":
        raise SystemExit(cmd_audit())
