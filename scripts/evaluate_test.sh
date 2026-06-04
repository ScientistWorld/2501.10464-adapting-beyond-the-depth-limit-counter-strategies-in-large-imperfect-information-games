#!/bin/bash
# Held-out test-slice evaluator. Reads the same method JSON artifacts as the
# train evaluator and writes scoring/scores_test.json.

set -e

cd /home/user
export PYTHONPATH=/home/user${PYTHONPATH:+:$PYTHONPATH}

mkdir -p scoring

if [ "$#" -gt 0 ]; then
  python eval/test/evaluate_battleships.py \
    --artifacts "$@" \
    --train-scores scoring/scores_train.json \
    --output scoring/scores_test.json
else
  python eval/test/evaluate_battleships.py \
    --artifact-dir outputs \
    --train-scores scoring/scores_train.json \
    --output scoring/scores_test.json
fi
