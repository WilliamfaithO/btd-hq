#!/usr/bin/env bash
# Compatibility entry; shared Python helper also runs natively on Windows.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
if command -v python3 >/dev/null 2>&1; then PY=python3; else PY=python; fi
exec "$PY" "$HERE/remove-background-safe.py" "$@"
