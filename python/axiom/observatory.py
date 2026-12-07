"""AXIOM Observatory: Real data-backed unified local scientific web interface (JackStar Observatory)."""

from __future__ import annotations

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from axiom.bridge import find_repo_root
from axiom.daemon import collect_hardware_telemetry


def build_observatory_snapshot() -> dict[str, Any]:
    """Assemble live real backend state (ZERO decorative or fake metrics)."""
    root = find_repo_root()
    results_dir = root / "results"
    ev_dir = root / "evidence"
    mp = root / "data" / "manifest.json"

    manifest = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {"datasets": {}, "unreachable_sources": {}}

    phase2_path = results_dir / "phase2_campaign_summary.json"
    phase2 = json.loads(phase2_path.read_text(encoding="utf-8")) if phase2_path.exists() else {}

    phase3_path = results_dir / "phase3_campaign_summary.json"
    phase3 = json.loads(phase3_path.read_text(encoding="utf-8")) if phase3_path.exists() else {}

    reg_path = root / "registry" / "phenomena_registry.json"
    registry = json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.exists() else {"entries": []}

    aud_path = results_dir / "auditory_lab" / "catalog.json"
    auditory = json.loads(aud_path.read_text(encoding="utf-8")) if aud_path.exists() else {"items": []}

    geo_path = results_dir / "geolocator" / "geolocator_off1_summary.json"
    geolocator = json.loads(geo_path.read_text(encoding="utf-8")) if geo_path.exists() else {}

    e5_path = results_dir / "exp_005_quantum_and_continuum.json"
    exp5 = json.loads(e5_path.read_text(encoding="utf-8")) if e5_path.exists() else {}

    eco_path = root / "ecosystem" / "ecosystem_manifest.json"
    ecosystem = json.loads(eco_path.read_text(encoding="utf-8")) if eco_path.exists() else {}

    # Load all real Evidence Contract bundles
    candidates = []
    if ev_dir.exists():
        for sub in sorted(ev_dir.iterdir()):
            ev_json = sub / "evidence.json"
            if sub.is_dir() and ev_json.exists():
                obj = json.loads(ev_json.read_text(encoding="utf-8"))
                hyps_p = sub / "hypotheses.json"
                val_p = sub / "validation.json"
                obj["hypotheses"] = json.loads(hyps_p.read_text(encoding="utf-8")) if hyps_p.exists() else []
                obj["validation"] = json.loads(val_p.read_text(encoding="utf-8")) if val_p.exists() else {}
                obj["waterfall_url"] = f"/files/evidence/{sub.name}/waterfall.png" if (sub / "waterfall.png").exists() else None
                wavs = list(sub.glob("*.wav"))
                obj["audio_url"] = f"/files/evidence/{sub.name}/{wavs[0].name}" if wavs else None
                candidates.append(obj)

    figures = []
    fig_dir = results_dir / "figures"
    if fig_dir.exists():
        for png in sorted(fig_dir.glob("*.png")):
            figures.append({"name": png.name, "url": f"/files/results/figures/{png.name}"})

    # Queue / checkpoints
    q_path = root / "data" / "discovery_checkpoints" / "job_queue.json"
    jobs = json.loads(q_path.read_text(encoding="utf-8")) if q_path.exists() else {"jobs": {}, "history": []}

    return {
        "observatory_name": "JackStar Observatory — Powered by AXIOM",
        "hardware": collect_hardware_telemetry(),
        "manifest": manifest,
        "ecosystem": ecosystem,
        "candidates": candidates,
        "figures": figures,
        "jobs": jobs,
        "registry": registry,
        "auditory_lab": auditory,
        "geolocator": geolocator,
        "exp5_quantum_continuum": exp5,
        "phase3_summary": phase3,
        "phase2_summary": {
            "gbt_abac": phase2.get("exp_010_018_019_020_real_gbt_abac"),
            "gw170814": phase2.get("exp_009_gw170814_3detector"),
            "heldout_sensitivity": phase2.get("exp_022_024_heldout_sensitivity"),
            "noaa_solar": phase2.get("exp_023_noaa_solar_correlation"),
            "hard_biosignatures": phase2.get("exp_013_hard_abiotic_biosignatures"),
            "astrocontrol": phase2.get("exp_021_astrocontrol_interferometry"),
            "blind_sindy": phase2.get("exp_006_blind_sindy"),
            "bidirectional_channel": phase2.get("exp_007_bidirectional_channel"),
            "discovery_evolutionary": phase2.get("exp_008_discovery_evolutionary"),
            "physics_audits": phase2.get("exp_014_015_016_physics_audits"),
            "published_reproductions": phase2.get("exp_017_published_reproductions"),
        },
    }


def make_handler(root_dir: Path) -> type[BaseHTTPRequestHandler]:
    class ObservatoryHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send_json(self, obj: Any, status: int = HTTPStatus.OK) -> None:
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            if path in ("/", "/index.html"):
                html_path = root_dir / "observatory" / "index.html"
                body = html_path.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if path == "/api/snapshot":
                self._send_json(build_observatory_snapshot())
                return
            if path == "/api/hardware":
                self._send_json(collect_hardware_telemetry())
                return
            if path.startswith("/files/"):
                rel = path[len("/files/") :].lstrip("/")
                target = (root_dir / rel).resolve()
                # Strict directory traversal guard (only serve inside evidence/ or results/)
                allowed_roots = [(root_dir / "evidence").resolve(), (root_dir / "results").resolve()]
                if not any(str(target).startswith(str(ar)) for ar in allowed_roots) or not target.is_file():
                    self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
                    return
                ctype, _ = mimetypes.guess_type(str(target))
                data = target.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype or "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            self._send_json({"error": "Endpoint not found"}, HTTPStatus.NOT_FOUND)

    return ObservatoryHandler


def create_observatory_server(host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    root = find_repo_root()
    return ThreadingHTTPServer((host, port), make_handler(root))


def serve_observatory(host: str = "127.0.0.1", port: int = 8765) -> None:
    srv = create_observatory_server(host=host, port=port)
    print(f"JackStar Observatory — Powered by AXIOM running at http://{host}:{port}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.server_close()
