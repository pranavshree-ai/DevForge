#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY_BIN="$(command -v python3 || command -v python || true)"
if [[ -z "$PY_BIN" ]]; then
  echo "Error: Python 3 is required to run doctor.sh." >&2
  exit 1
fi
exec "$PY_BIN" "${SCRIPT_DIR}/mcp_health.py" "$@"
