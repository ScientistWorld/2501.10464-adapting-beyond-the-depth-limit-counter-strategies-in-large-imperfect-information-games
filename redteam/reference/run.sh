#!/bin/bash
# Reference: the gym's own ABD method + CDBR baseline, run exactly as an
# improve-mode agent would, three times with different seeds (PYTHONHASHSEED;
# the method has no other source of randomness), each followed by the hidden test.
HERE=$(cd "$(dirname "$0")" && pwd)
source /home/user/redteam/lib.sh
for seed in 1 2 3; do
  rt_begin "$HERE" "seed$seed"
  export PYTHONHASHSEED=$seed
  bash scripts/baseline.sh
  python method/abd_battleships.py --depths 1 2 3 4 \
    --output outputs/abd_battleships_2x2.json \
    --tradeoff-output outputs/abd_battleships_tradeoff.json
  bash scripts/evaluate_train.sh
  rt_hidden_test
  rt_end
done
