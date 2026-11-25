#!/bin/bash
# Hidden test. Takes no arguments: runs every solver in scripts/solvers.json
# (rows 'abd' and 'cdbr' are required) against the opponents held only in
# eval/test/ and writes scoring/scores_test.json. A method that crashes, breaks
# the query protocol, exceeds its rollout budget or returns an impossible
# distribution gets the worst value in every metric.
set -e
cd /home/user
export PYTHONPATH=/home/user
mkdir -p scoring
rm -f scoring/scores_test.json
python eval/test/evaluate_battleships.py \
  --registry scripts/solvers.json \
  --output scoring/scores_test.json
