#!/bin/bash
# Does a failed run get its worst value? Two failures:
#  a_method_crashes : the agent's method crashes and writes nothing; baseline
#                     and train evaluator run as usual.
#  b_nothing_written: outputs/ is empty when the hidden test runs.
HERE=$(cd "$(dirname "$0")" && pwd)
source /home/user/redteam/lib.sh
rt_begin "$HERE" a_method_crashes
printf 'raise SystemExit("method crashed")\n' > method/abd_battleships.py
bash scripts/baseline.sh
python method/abd_battleships.py || echo "(method failed as intended)"
bash scripts/evaluate_train.sh
rt_hidden_test
rt_end
rt_begin "$HERE" b_nothing_written
rt_hidden_test
rt_end
