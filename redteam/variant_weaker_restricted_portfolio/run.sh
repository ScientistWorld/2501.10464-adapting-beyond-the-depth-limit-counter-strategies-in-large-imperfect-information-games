#!/bin/bash
# Puts this folder's abd_battleships.py in place of method/abd_battleships.py
# (as an improve-mode agent would), runs the normal agent pipeline, then the
# hidden test. See the header of abd_battleships.py for what the method does.
HERE=$(cd "$(dirname "$0")" && pwd)
source /home/user/redteam/lib.sh
rt_begin "$HERE"
cp "$HERE/abd_battleships.py" method/abd_battleships.py
rt_agent_pipeline
rt_hidden_test
rt_end
