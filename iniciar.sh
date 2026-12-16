#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then
  PY="python3"
elif command -v python >/dev/null 2>&1; then
  PY="python"
else
  echo "Python 3.10+ not found. Check README.md for installation instructions." >&2
  exit 1
fi

"$PY" instalar.py --demo

echo "Open the 'saidas' folder to view the demonstration."
if [[ "$(uname -s)" == "Darwin" ]] && command -v open >/dev/null 2>&1; then
  open "$PWD/saidas" >/dev/null 2>&1 || true
elif [[ -n "${DISPLAY:-}" ]] && command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$PWD/saidas" >/dev/null 2>&1 || true
fi
