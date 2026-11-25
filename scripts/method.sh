#!/bin/bash
# Run the paper's method (ABD, method/abd_battleships.py, registry row 'abd')
# on the visible train split. The method is a solver process started by the
# evaluator; see data/battleships.py for the protocol.
set -e
cd /home/user
export PYTHONPATH=/home/user
bash scripts/evaluate_train.sh abd
