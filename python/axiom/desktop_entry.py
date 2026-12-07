"""Standalone desktop & CLI launcher entrypoint for packaging AXIOM-Observatory.exe."""

from __future__ import annotations

import argparse
import asyncio
import threading
import time
import webbrowser

from axiom.cli import cmd_audit, cmd_status
from axiom.ecosystem.astrocontrol_server import run_server as run_astrocontrol_tcp_server
from axiom.observatory import serve_observatory

AXIOM_VERSION = "0.3.0 (EVENT HORIZON)"


def _run_astrocontrol_thread(host: str, port: int) -> None:
    try:
        asyncio.run(run_astrocontrol_tcp_server(host=host, port=port))
    except OSError as exc:
        print(f"[ASTROCONTROL] Skipped bind on {host}:{port} ({exc})")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="AXIOM-Observatory",
        description="PROJECT AXIOM Standalone Observatory & Scientific Verification Executable",
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="launch",
        choices=["launch", "status", "audit"],
        help="Action to run (default: launch local Observatory + AstroControlSim TCP server)",
    )
    parser.add_argument("--port", type=int, default=8765, help="Observatory HTTP port (default: 8765)")
    parser.add_argument("--astro-port", type=int, default=9000, help="AstroControlSim TCP port (default: 9000)")
    parser.add_argument("--no-browser", action="store_true", help="Do not automatically open the web browser")
    parser.add_argument("--version", action="store_true", help="Print version and exit")
    args = parser.parse_args()

    if args.version:
        print(f"PROJECT AXIOM {AXIOM_VERSION}")
        raise SystemExit(0)

    if args.command == "status":
        raise SystemExit(cmd_status())
    if args.command == "audit":
        raise SystemExit(cmd_audit())

    print(f"=== PROJECT AXIOM {AXIOM_VERSION} ===")
    print(f"Starting AstroControlSim virtual 50-antenna TCP bridge on 127.0.0.1:{args.astro_port} ...")
    astro_thread = threading.Thread(
        target=_run_astrocontrol_thread,
        args=("127.0.0.1", args.astro_port),
        daemon=True,
    )
    astro_thread.start()

    url = f"http://127.0.0.1:{args.port}"
    if not args.no_browser:
        def _open_browser() -> None:
            time.sleep(1.5)
            webbrowser.open(url)

        threading.Thread(target=_open_browser, daemon=True).start()

    print(f"Starting AXIOM Observatory Web UI at {url} (Press Ctrl+C to stop cleanly)")
    try:
        serve_observatory(host="127.0.0.1", port=args.port)
    except KeyboardInterrupt:
        print("\nAXIOM Observatory stopped cleanly.")


if __name__ == "__main__":
    main()
