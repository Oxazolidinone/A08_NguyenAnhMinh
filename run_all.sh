#!/usr/bin/env bash
# Re-run all three tasks and their tests; write actual outputs to bai*/results/.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"

echo "== Task 1 =="
(
  cd bai1
  "$PY" orders_report.py data/orders.csv --out . | tee results/run_output.txt
  "$PY" -m unittest discover -s . -v 2>&1 | tee results/test_output.txt | tail -3
)

echo "== Task 2 (v1) =="
(
  cd bai2
  "$PY" checkout_v1.py data/sample_v1.json > results/sample_v1_output.json
  cat results/sample_v1_output.json
  "$PY" -m unittest discover -s . -v 2>&1 | tee results/test_output.txt | tail -3
)

echo "== Task 3 (v2) =="
(
  cd bai3
  "$PY" checkout_v2.py data/sample_v2.json > results/sample_v2_output.json
  cat results/sample_v2_output.json
  "$PY" -m unittest discover -s . -v 2>&1 | tee results/test_output.txt | tail -3
)

find . -name __pycache__ -prune -exec rm -rf {} +
