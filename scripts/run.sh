#!/bin/bash
# Reproduce the reference end to end in the container (CPU, a few minutes):
# paper table (scores.json), train split (scores_train.json) and hidden test
# (scores_test.json) for the reference method (abd) and baseline (cdbr), then
# validate. The hardening runs live in redteam/after/run_all.py.
set -e
cd /home/user
export PYTHONPATH=/home/user
bash scripts/reproduce.sh
python validate.py --post-design
