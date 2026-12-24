#!/usr/bin/env bash
# ./run.sh            start the app on 0.0.0.0:8100 (override with DIETCOACH_PORT)
# ./run.sh check      everything CI runs: lint, format, types, dead code, tests
# ./run.sh test ..    run the test suite (extra arguments go to pytest)
# ./run.sh python ..  run something inside the venv
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH" UV_PYTHON=3.11

# Only when the lockfile changed, so that a start at boot needs no network.
sync_app() {
  if [ ! -f .venv/.installed ] || [ uv.lock -nt .venv/.installed ]; then
    uv sync -q --frozen --inexact --no-install-project
    touch .venv/.installed
  fi
}
sync_dev() { uv sync -q --frozen --inexact --no-install-project --extra dev; }

case "${1:-serve}" in
  serve)  sync_app; exec .venv/bin/python -m uvicorn dietcoach.server:app --host "${DIETCOACH_HOST:-0.0.0.0}" --port "${DIETCOACH_PORT:-8100}" ;;
  check)
    sync_dev
    echo "== ruff check";  .venv/bin/ruff check .
    echo "== ruff format"; .venv/bin/ruff format --check .
    echo "== pyright";     .venv/bin/pyright
    echo "== vulture";     .venv/bin/vulture dietcoach --min-confidence 80
    echo "== pytest";      .venv/bin/python -m pytest
    ;;
  test)   sync_dev; shift; exec .venv/bin/python -m pytest -q "$@" ;;
  python) sync_app; shift; exec .venv/bin/python "$@" ;;
  *)      echo "usage: ./run.sh [serve|check|test ...|python ...]" >&2; exit 2 ;;
esac
