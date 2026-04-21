#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ ! -x .venv/bin/uvicorn ]]; then
  echo "Missing venv or uvicorn. Run: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt" >&2
  exit 1
fi
exec .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 "$@"
