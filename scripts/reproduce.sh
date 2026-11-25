#!/bin/bash
# Reproduce the paper's results end to end: the paper table (scores.json), the
# visible train split (scores_train.json) and the hidden test (scores_test.json)
# for the reference method (abd) and the baseline (cdbr). CPU only, a few minutes.
set -e
cd /home/user
export PYTHONPATH=/home/user
bash scripts/evaluate.sh
bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh
