#!/bin/bash
# Paper table on public opponents: the 2x2 Battleships game of Table 1 /
# Figure 5 at every depth (1-4) and every p (0, 0.1, 0.25, 0.5, 1), plus the
# public 5x5 opponents. Runs every solver in scripts/solvers.json through the
# same query protocol as the train/test splits and writes scoring/scores.json.
set -e
cd /home/user
export PYTHONPATH=/home/user
mkdir -p scoring
python eval/train/evaluate_battleships.py --plan paper --registry scripts/solvers.json \
  --output scoring/scores.json
