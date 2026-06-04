#!/bin/bash
# Run the paper's proposed method.
#
# This script trains/runs the paper's method using code in method/.
#
# Usage:
#   bash scripts/method.sh

set -e

cd /home/user
export PYTHONPATH=/home/user${PYTHONPATH:+:$PYTHONPATH}

python method/abd_battleships.py \
  --depths 1 2 3 4 \
  --output outputs/abd_battleships_2x2.json \
  --tradeoff-output outputs/abd_battleships_tradeoff.json
