#!/bin/bash
# Run the paper's baseline (CDBR/CDRNR, baseline/cdbr_battleships.py, registry
# row 'cdbr') on the visible train split.
set -e
cd /home/user
export PYTHONPATH=/home/user
bash scripts/evaluate_train.sh cdbr
