#!/usr/bin/env bash
set -e

echo "===== Guided Task 1: lint and tests ====="
flake8 app tests --max-line-length 100 && echo "flake8 OK"
python -m pytest tests -v
python -m pytest tests -m core -v

echo "===== Guided Task 2 + Unguided Task 2: history, models, flaky tests ====="
python ml/generate_history.py
python ml/train.py
cat ml/metrics.md
python ml/flaky.py
cat quarantine.txt

echo "===== Guided Task 3 + Unguided Task 4: performance gate ====="
python -m perf.measure perf/baseline.json
python -m perf.measure perf/current.json
python perf/perf_gate.py

echo "===== Prove the gate can fail (slow parse_orders) ====="
cp app/orders.py /tmp/orders_backup.py
cp extras/task4/orders_slow.py app/orders.py
python -m perf.measure perf/current.json
python perf/perf_gate.py || echo "Gate failed with exit code $? (expected)"
cp /tmp/orders_backup.py app/orders.py
echo "orders.py restored"
