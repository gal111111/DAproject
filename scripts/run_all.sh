#!/usr/bin/env bash
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

if [[ -n "${PYTHON_BIN:-}" ]]; then
    python="$PYTHON_BIN"
elif [[ -x .venv/bin/python ]]; then
    python=.venv/bin/python
else
    python=python3
fi

if [[ ( ! -s data/raw/online_retail.csv && ! -s 'data/raw/Online Retail.xlsx' ) ||
      ( ! -s data/raw/online_shoppers.csv && ! -s data/raw/online_shoppers_intention.csv ) ]]; then
    printf '%s\n' 'Missing UCI datasets in data/raw. Download both before running the full pipeline:' >&2
    printf '  %s src/download_data.py\n' "$python" >&2
    exit 2
fi

for stage in data_cleaning eda_analysis rfm_analysis association_rules_analysis purchase_prediction; do
    "$python" "src/$stage.py"
done
