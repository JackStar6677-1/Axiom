#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

mkdir -p data/logs
PID_FILE="data/observatory_pids.json"
ASTRO_PORT="${AXIOM_ASTRO_PORT:-9000}"
WEB_PORT="${AXIOM_WEB_PORT:-8765}"

if [[ -f "$PID_FILE" ]]; then
  bash "$ROOT/scripts/stop_observatory.sh" >/dev/null 2>&1 || true
fi

echo "=== STARTING JACKSTAR OBSERVATORY (POSIX / Linux / macOS) ==="
uv run python -m axiom.ecosystem.astrocontrol_server --host 127.0.0.1 --port "$ASTRO_PORT" \
  >data/logs/astrocontrol.out.log 2>data/logs/astrocontrol.err.log &
ASTRO_PID=$!

uv run axiom observatory --port "$WEB_PORT" \
  >data/logs/observatory.out.log 2>data/logs/observatory.err.log &
WEB_PID=$!

cat >"$PID_FILE" <<EOF
{
  "started_utc": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
  "astrocontrol_pid": $ASTRO_PID,
  "astrocontrol_port": $ASTRO_PORT,
  "observatory_pid": $WEB_PID,
  "observatory_port": $WEB_PORT
}
EOF

sleep 2
echo "AstroControlSim Virtual TCP : 127.0.0.1:${ASTRO_PORT} (PID=${ASTRO_PID})"
echo "AXIOM Observatory Web UI    : http://127.0.0.1:${WEB_PORT} (PID=${WEB_PID})"
echo "Stop cleanly with           : bash scripts/stop_observatory.sh"
