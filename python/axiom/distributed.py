"""AXIOM Distributed Computing Engine.

Dynamically discovers authorized compute nodes (local Nova + SSH aliases `star` and `nexus`
if configured in ~/.ssh/config; never touches school hosts like ccg-fisico/ccg-profe and
never stores IPs or credentials in the repository).
"""

from __future__ import annotations

import os
import platform
import subprocess
import time
from typing import Any

import psutil


AUTHORIZED_SSH_ALIASES = ("star", "nexus")


def probe_local_nova() -> dict[str, Any]:
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(".")
    cpu_pct = psutil.cpu_percent(interval=0.2)
    return {
        "node": "nova",
        "role": "local_workstation",
        "os": platform.system(),
        "reachable": True,
        "cpu_cores": os.cpu_count() or 1,
        "cpu_used_pct": round(float(cpu_pct), 1),
        "ram_total_gb": round(mem.total / 1e9, 2),
        "ram_free_gb": round(mem.available / 1e9, 2),
        "disk_free_gb": round(disk.free / 1e9, 2),
        "latency_ms": 0.0,
    }


def probe_ssh_node(alias: str, timeout_s: int = 4) -> dict[str, Any]:
    if alias not in AUTHORIZED_SSH_ALIASES:
        return {"node": alias, "reachable": False, "error": "Unauthorized node alias"}
    t0 = time.perf_counter()
    cmd = [
        "ssh",
        "-o",
        "BatchMode=yes",
        "-o",
        f"ConnectTimeout={timeout_s}",
        alias,
        "uname -s && nproc && free -b | awk '/Mem:/ {print $2, $7}' && df -BG . | tail -1 | awk '{print $4}'",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s + 3, check=False)
        lat_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        if proc.returncode != 0:
            return {
                "node": alias,
                "role": "remote_ssh",
                "reachable": False,
                "latency_ms": lat_ms,
                "error": (proc.stderr or proc.stdout).strip()[:120] or f"exit {proc.returncode}",
            }
        lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
        os_name = lines[0] if len(lines) > 0 else "Linux"
        cores = int(lines[1]) if len(lines) > 1 and lines[1].isdigit() else 1
        ram_parts = lines[2].split() if len(lines) > 2 else ["0", "0"]
        ram_total_gb = round(int(ram_parts[0]) / 1e9, 2) if ram_parts[0].isdigit() else 0.0
        ram_free_gb = round(int(ram_parts[1]) / 1e9, 2) if len(ram_parts) > 1 and ram_parts[1].isdigit() else 0.0
        disk_free_gb = float(lines[3].rstrip("G")) if len(lines) > 3 else 0.0
        return {
            "node": alias,
            "role": "remote_ssh",
            "os": os_name,
            "reachable": True,
            "cpu_cores": cores,
            "ram_total_gb": ram_total_gb,
            "ram_free_gb": ram_free_gb,
            "disk_free_gb": disk_free_gb,
            "latency_ms": lat_ms,
        }
    except Exception as exc:
        return {"node": alias, "role": "remote_ssh", "reachable": False, "error": str(exc)[:120]}


def get_cluster_status() -> dict[str, Any]:
    nodes = [probe_local_nova()]
    for alias in AUTHORIZED_SSH_ALIASES:
        nodes.append(probe_ssh_node(alias))
    return {"nodes": nodes, "recommended_node": select_best_node("general", nodes)}


def select_best_node(workload: str = "general", nodes: list[dict[str, Any]] | None = None) -> str:
    if nodes is None:
        nodes = [probe_local_nova()] + [probe_ssh_node(a) for a in AUTHORIZED_SSH_ALIASES]
    candidates = [n for n in nodes if n.get("reachable")]
    if not candidates:
        return "nova"

    def _score(n: dict[str, Any]) -> float:
        ram_w = 2.0 if workload in ("ml", "simulations") else 1.0
        cpu_w = 1.5 if workload in ("signals", "math", "physics") else 1.0
        disk_w = 0.5 if workload in ("downloads", "storage") else 0.1
        lat_pen = float(n.get("latency_ms", 0.0)) * 0.01
        return (
            float(n.get("ram_free_gb", 0.0)) * ram_w
            + float(n.get("cpu_cores", 1)) * cpu_w
            + float(n.get("disk_free_gb", 0.0)) * disk_w
            - lat_pen
        )

    return max(candidates, key=_score)["node"]


def run_cluster_benchmark() -> dict[str, Any]:
    import numpy as np

    status = get_cluster_status()
    t0 = time.perf_counter()
    a = np.random.default_rng(42).normal(size=(512, 512))
    _ = np.linalg.svd(a, compute_uv=False)
    nova_svd_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return {
        "cluster": status,
        "local_nova_svd_512x512_ms": nova_svd_ms,
    }
