#!/usr/bin/env bash
set -euo pipefail

.venv/bin/python src/data_cleaning.py
.venv/bin/python src/eda_analysis.py
.venv/bin/python src/rfm_analysis.py
.venv/bin/python src/association_rules_analysis.py
.venv/bin/python src/purchase_prediction.py
