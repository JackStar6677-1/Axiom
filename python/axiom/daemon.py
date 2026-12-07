"""Adaptive hardware telemetry, resource budget guards, and persistent checkpointed job queue."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any

import psutil

from axiom.bridge import find_repo_root


def collect_hardware_telemetry() -> dict[str, Any]:
    vm = psutil.virtual_memory()
    disk = psutil.disk_usage(str(find_repo_root()))
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "cpu_logical_cores": psutil.cpu_count(logical=True),
        "cpu_physical_cores": psutil.cpu_count(logical=False),
        "cpu_percent": psutil.cpu_percent(interval=0.1),
        "ram_total_gb": round(vm.total / (1024**3), 2),
        "ram_available_gb": round(vm.available / (1024**3), 2),
        "ram_percent_used": vm.percent,
        "disk_free_gb": round(disk.free / (1024**3), 2),
        "disk_percent_used": disk.percent,
    }


class PersistentJobQueue:
    """Resumable, deduplicated, resource-aware job scheduler (never auto-installed as OS service)."""

    def __init__(
        self,
        state_path: Path | None = None,
        min_free_ram_gb: float = 1.0,
        max_cpu_percent: float = 92.0,
        offline_mode: bool = False,
    ) -> None:
        self.state_path = state_path or (find_repo_root() / "data" / "discovery_checkpoints" / "job_queue.json")
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.min_free_ram_gb = min_free_ram_gb
        self.max_cpu_percent = max_cpu_percent
        self.offline_mode = offline_mode
        self.state = self._load()

    def _load(self) -> dict[str, Any]:
        if self.state_path.exists():
            return json.loads(self.state_path.read_text(encoding="utf-8"))
        return {"jobs": {}, "history": [], "offline_mode": self.offline_mode}

    def save(self) -> None:
        self.state_path.write_text(json.dumps(self.state, indent=2), encoding="utf-8")

    def enqueue(self, name: str, params: dict[str, Any], priority: int = 5) -> str:
        sig = hashlib.sha256(json.dumps({"name": name, "params": params}, sort_keys=True).encode()).hexdigest()[:12]
        if sig in self.state["jobs"]:
            return sig
        self.state["jobs"][sig] = {
            "job_id": sig,
            "name": name,
            "params": params,
            "priority": priority,
            "status": "PENDING",
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "result_summary": None,
        }
        self.save()
        return sig

    def can_execute_now(self) -> tuple[bool, dict[str, Any]]:
        tel = collect_hardware_telemetry()
        ok = tel["ram_available_gb"] >= self.min_free_ram_gb and tel["cpu_percent"] <= self.max_cpu_percent
        return ok, tel

    def mark_complete(self, job_id: str, status: str, summary: dict[str, Any]) -> None:
        if job_id in self.state["jobs"]:
            self.state["jobs"][job_id]["status"] = status
            self.state["jobs"][job_id]["completed_utc"] = datetime.now(timezone.utc).isoformat()
            self.state["jobs"][job_id]["result_summary"] = summary
            self.state["history"].append({"job_id": job_id, "status": status, "utc": datetime.now(timezone.utc).isoformat()})
            self.save()
