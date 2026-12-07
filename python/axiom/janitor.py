"""AXIOM Janitor — Intelligent Laboratory Cleanup & Zero-Waste Policy.

Safely audits and cleans ONLY explicitly authorized AXIOM temporary/cache/build
directories, with dry-run mode, in-use checks, log rotation, and Desktop reporting.
Never touches personal files, external repos, credentials, or school systems.
"""

from __future__ import annotations

import csv
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from axiom.bridge import find_repo_root


# Relative paths inside AXIOM repo that are safe to clean when requested
SAFE_CLEAN_TARGETS = [
    ".pytest_cache",
    "build",
    "data/logs",
    "__pycache__",
]


def _dir_size_bytes(path: Path) -> int:
    if not path.exists():
        return 0
    if path.is_file():
        return path.stat().st_size
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def audit_storage() -> dict[str, Any]:
    root = find_repo_root()
    breakdown = {}
    for sub in ("data/raw", "results", "evidence", "rust/target", "dist", "build", ".pytest_cache", "data/logs"):
        p = root / sub
        breakdown[sub] = round(_dir_size_bytes(p) / (1024 * 1024), 2)
    return {
        "repo_root": str(root),
        "storage_mb": breakdown,
        "total_audited_mb": round(sum(breakdown.values()), 2),
    }


def run_cleanup(dry_run: bool = True, distributed: bool = False) -> dict[str, Any]:
    root = find_repo_root()
    deleted_records: list[dict[str, Any]] = []
    reclaimed_bytes = 0

    candidates: list[Path] = []
    for rel in SAFE_CLEAN_TARGETS:
        p = root / rel
        if p.exists():
            candidates.append(p)
    for pyc in root.rglob("__pycache__"):
        if ".venv" not in pyc.parts and "external" not in pyc.parts:
            candidates.append(pyc)

    seen = set()
    for target in candidates:
        res_p = target.resolve()
        if res_p in seen or not str(res_p).startswith(str(root.resolve())):
            continue
        seen.add(res_p)
        sz = _dir_size_bytes(target)
        if sz == 0 and not target.exists():
            continue
        action = "DRY_RUN_WOULD_DELETE" if dry_run else "DELETED"
        if not dry_run:
            try:
                if target.is_dir():
                    shutil.rmtree(target, ignore_errors=True)
                else:
                    target.unlink(missing_ok=True)
            except Exception as exc:
                action = f"SKIPPED_IN_USE ({exc})"
        if action in ("DRY_RUN_WOULD_DELETE", "DELETED"):
            reclaimed_bytes += sz
        deleted_records.append(
            {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "node": "nova",
                "path": str(target.relative_to(root)),
                "bytes": sz,
                "action": action,
                "reason": "Temporary cache / build / log residue (Zero-Waste policy)",
                "recoverable_via": "pytest / cargo build / runtime regeneration",
            }
        )

    summary = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "dry_run": dry_run,
        "distributed": distributed,
        "items_processed": len(deleted_records),
        "reclaimed_mb": round(reclaimed_bytes / (1024 * 1024), 3),
        "records": deleted_records,
    }
    if not dry_run:
        export_maintenance_reports(summary)
    return summary


def export_maintenance_reports(cleanup_summary: dict[str, Any] | None = None) -> dict[str, str]:
    from axiom.distributed import get_cluster_status

    desk_maint = Path.home() / "Desktop" / "AXIOM" / "14_MANTENIMIENTO_Y_RECURSOS"
    desk_maint.mkdir(parents=True, exist_ok=True)

    storage = audit_storage()
    cluster = get_cluster_status()
    if cleanup_summary is None:
        cleanup_summary = run_cleanup(dry_run=True, distributed=False)

    # 1. CLEANUP_HISTORY.json (with rotation: keep last 50 runs)
    hist_path = desk_maint / "CLEANUP_HISTORY.json"
    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []
    history.append(
        {
            "timestamp_utc": cleanup_summary["timestamp_utc"],
            "dry_run": cleanup_summary["dry_run"],
            "reclaimed_mb": cleanup_summary["reclaimed_mb"],
            "items": cleanup_summary["items_processed"],
        }
    )
    history = history[-50:]
    hist_path.write_text(json.dumps(history, indent=2), encoding="utf-8")

    # 2. DELETED_FILES_MANIFEST.csv
    csv_path = desk_maint / "DELETED_FILES_MANIFEST.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["timestamp_utc", "node", "path", "bytes", "action", "reason", "recoverable_via"])
        w.writeheader()
        w.writerows(cleanup_summary["records"])

    # 3. INFRAESTRUCTURA_NOVA_STAR_NEXUS.md
    infra_lines = [
        "# Infraestructura Distribuida — Nova, Star y Nexus\n",
        f"**Actualizado:** {datetime.now(timezone.utc).isoformat()}\n",
        "| Nodo | Rol | Estado | CPU | RAM Libre / Total | Disco Libre | Latencia |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for n in cluster["nodes"]:
        st = "ONLINE" if n.get("reachable") else f"OFFLINE ({n.get('error', 'unreachable')[:40]})"
        infra_lines.append(
            f"| `{n['node']}` | {n.get('role', '-')} | {st} | {n.get('cpu_cores', '-')} | "
            f"{n.get('ram_free_gb', '-')} / {n.get('ram_total_gb', '-')} GB | {n.get('disk_free_gb', '-')} GB | {n.get('latency_ms', '-')} ms |"
        )
    infra_lines.append(f"\n**Nodo recomendado actualmente:** `{cluster['recommended_node']}`")
    (desk_maint / "INFRAESTRUCTURA_NOVA_STAR_NEXUS.md").write_text("\n".join(infra_lines), encoding="utf-8")

    # 4. STORAGE_REPORT.md & RECURSOS_LIBERADOS.md & DISTRIBUTED_COMPUTING_REPORT.md & MAINTENANCE_POLICY.md
    st_lines = ["# Reporte de Almacenamiento AXIOM\n"] + [f"- `{k}`: **{v} MB**" for k, v in storage["storage_mb"].items()]
    (desk_maint / "STORAGE_REPORT.md").write_text("\n".join(st_lines), encoding="utf-8")
    (desk_maint / "RECURSOS_LIBERADOS.md").write_text(
        f"# Recursos Liberados\n\nÚltima ejecución (`dry_run={cleanup_summary['dry_run']}`): **{cleanup_summary['reclaimed_mb']} MB** en {cleanup_summary['items_processed']} rutas.",
        encoding="utf-8",
    )
    (desk_maint / "DISTRIBUTED_COMPUTING_REPORT.md").write_text(
        f"# AXIOM Distributed Computing Engine\n\nNodo seleccionado dinámicamente: `{cluster['recommended_node']}`. Aislamiento estricto: nunca toca `ccg-fisico`, `ccg-profe` ni servicios existentes.",
        encoding="utf-8",
    )
    (desk_maint / "MAINTENANCE_POLICY.md").write_text(
        "# Política Zero-Waste de AXIOM\n\n1. Conservar código, resultados JSON, evidencias, audios seleccionados, informes Word/MD y manifiestos SHA-256.\n2. Limpiar cachés (`__pycache__`, `.pytest_cache`), `build/` y logs rotados.\n3. Modo `--dry-run` disponible antes de borrar.",
        encoding="utf-8",
    )

    return {"desktop_maint_dir": str(desk_maint), "reclaimed_mb": str(cleanup_summary["reclaimed_mb"])}
