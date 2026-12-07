#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PID_FILE="$ROOT/data/observatory_pids.json"

echo "=== JACKSTAR OBSERVATORY STATUS ==="
if [[ -f "$PID_FILE" ]]; then
  cat "$PID_FILE"
  echo ""
else
  echo "Services: STOPPED (run: bash scripts/start_observatory.sh or make start)"
fi
uv run axiom status
