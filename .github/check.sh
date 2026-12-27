#!/usr/bin/env bash
set -euo pipefail
python -m unittest discover -s tests
for test in examples/*/test_lab.py; do
  if [[ -f "$test" ]]; then
    python -m unittest discover -s "$(dirname "$test")" -p test_lab.py
  fi
done
for test in examples/*/test_experiment.py; do
  if [[ -f "$test" ]]; then
    python -m unittest discover -s "$(dirname "$test")" -p test_experiment.py
  fi
done
python snapcut.py examples/first/film.json --out build/smoke --kit
python tools/check.py build/smoke
if [[ -f tools/review.py ]]; then
  python tools/review.py build/smoke --inserts
fi
