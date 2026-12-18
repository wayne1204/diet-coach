#!/usr/bin/env bash
# ./run.sh            start the app on 0.0.0.0:8100 (override with DIETCOACH_PORT)
# ./run.sh test       run the test suite
# ./run.sh python ..  run something inside the venv
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"

if [ ! -x .venv/bin/python ]; then
  uv venv -p 3.11 .venv -q
fi
if [ ! -f .venv/.installed ] || [ requirements.txt -nt .venv/.installed ]; then
  uv pip install -q -p .venv/bin/python -r requirements.txt
  touch .venv/.installed
fi

case "${1:-serve}" in
  serve)  exec .venv/bin/python -m uvicorn dietcoach.server:app --host "${DIETCOACH_HOST:-0.0.0.0}" --port "${DIETCOACH_PORT:-8100}" ;;
  test)   uv pip install -q -p .venv/bin/python pytest httpx; exec .venv/bin/python -m pytest -q ;;
  python) shift; exec .venv/bin/python "$@" ;;
  *)      echo "usage: ./run.sh [serve|test|python ...]" >&2; exit 2 ;;
esac
