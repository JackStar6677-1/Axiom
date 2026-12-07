#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PID_FILE="$ROOT/data/observatory_pids.json"

if [[ ! -f "$PID_FILE" ]]; then
  echo "Observatory is not running (no PID file)."
  exit 0
fi

for key in astrocontrol_pid observatory_pid; do
  pid="$(grep -oE "\"${key}\": *[0-9]+" "$PID_FILE" | grep -oE "[0-9]+" || true)"
  if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
    kill "$pid" 2>/dev/null || true
    echo "Stopped ${key}=${pid}"
  fi
done

rm -f "$PID_FILE"
echo "JackStar Observatory stopped cleanly."
