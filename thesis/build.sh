#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

BUILD_FIGURES=false
OPEN_PDF=false

for arg in "$@"; do
  case "$arg" in
    --figures|-f) BUILD_FIGURES=true ;;
    --open|-o)    OPEN_PDF=true ;;
    --help|-h)
      echo "Usage: ./thesis/build.sh [--figures|-f] [--open|-o]"
      echo "  --figures, -f   Rebuild vector PDF figures from runs/ before compiling"
      echo "  --open, -o      Open main.pdf and summary.pdf after building"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

if ! command -v tectonic >/dev/null 2>&1; then
  echo "Error: 'tectonic' not found. Install via: brew install tectonic" >&2
  exit 1
fi

if $BUILD_FIGURES; then
  PYTHON_BIN="${PYTHON_BIN:-python3}"
  if ! "$PYTHON_BIN" -c "import numpy" >/dev/null 2>&1; then
    for cand in "../.venv/bin/python" "/Users/vinhlq2512/code/research-code-lab/.venv/bin/python"; do
      if [ -x "$cand" ] && "$cand" -c "import numpy" >/dev/null 2>&1; then
        PYTHON_BIN="$cand"
        break
      fi
    done
  fi
  "$PYTHON_BIN" figures/build_figures.py
fi

tectonic main.tex
tectonic summary.tex

echo "Built: $SCRIPT_DIR/main.pdf and $SCRIPT_DIR/summary.pdf"

if $OPEN_PDF && command -v open >/dev/null 2>&1; then
  open main.pdf summary.pdf
fi
