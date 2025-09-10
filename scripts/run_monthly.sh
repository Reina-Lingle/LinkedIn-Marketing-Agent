#!/usr/bin/env bash
set -euo pipefail

MONTH_ARG=${1:-$(date +%Y-%m)}

PROJECT_ROOT="/workspace"
VENV_DIR="$PROJECT_ROOT/.venv"

if [ ! -d "$VENV_DIR" ]; then
  python3 -m venv "$VENV_DIR"
fi
source "$VENV_DIR/bin/activate"

pip install -q -r "$PROJECT_ROOT/requirements.txt"

python -m src.main \
  --input "$PROJECT_ROOT/data/events.csv" \
  --config "$PROJECT_ROOT/config.yaml" \
  --out "$PROJECT_ROOT/out" \
  --month "$MONTH_ARG"