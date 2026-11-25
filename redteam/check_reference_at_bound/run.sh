#!/bin/bash
# Enumerate all honest policies (1/40 simplex grid) through the hidden
# evaluator's own metric code, keep the best for each experiment, write those
# as the agent's artifacts, and run the hidden test on them.
HERE=$(cd "$(dirname "$0")" && pwd)
source /home/user/redteam/lib.sh
rt_begin "$HERE"
bash scripts/baseline.sh
python "$HERE/search.py" "$RT_OUT/search_summary.json"
bash scripts/evaluate_train.sh
rt_hidden_test
rt_end
