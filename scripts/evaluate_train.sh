#!/bin/bash
# Visible train split. Runs every solver in scripts/solvers.json against the
# public opponents in eval/train/ (2x2 at depths 1/3 and p = 0.25/0.50, and 200
# public 5x5 opponents) and writes scoring/scores_train.json. Per-instance
# policies and exact values land in outputs/train/.
# Optional: pass registry row names to run only those rows, e.g. `abd`.
set -e
cd /home/user
export PYTHONPATH=/home/user
mkdir -p scoring
if [ "$#" -gt 0 ]; then
  python eval/train/evaluate_battleships.py --plan train --registry scripts/solvers.json \
    --output scoring/scores_train.json --methods "$@"
else
  python eval/train/evaluate_battleships.py --plan train --registry scripts/solvers.json \
    --output scoring/scores_train.json
fi
