#!/bin/bash
set -e

cd /home/user
export PYTHONPATH=/home/user${PYTHONPATH:+:$PYTHONPATH}

bash scripts/reproduce.sh
python validate.py --compare
