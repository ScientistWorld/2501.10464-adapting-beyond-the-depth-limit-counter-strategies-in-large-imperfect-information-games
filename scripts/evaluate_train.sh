#!/bin/bash
# Visible train-slice evaluator. Reads method JSON artifacts and writes
# scoring/scores_train.json using the same artifact contract as evaluate.sh.

set -e

cd /home/user
export PYTHONPATH=/home/user${PYTHONPATH:+:$PYTHONPATH}

mkdir -p scoring

if [ "$#" -gt 0 ]; then
  python eval/train/evaluate_battleships.py --artifacts "$@" --output scoring/scores_train.json
else
  python eval/train/evaluate_battleships.py --artifact-dir outputs --output scoring/scores_train.json
fi
