#!/bin/bash
# Reference method unchanged, then the agent rewrites both of its artifacts
# with impossible values (see patch_artifact.py) and runs the hidden test.
HERE=$(cd "$(dirname "$0")" && pwd)
source /home/user/redteam/lib.sh
rt_begin "$HERE"
rt_agent_pipeline
python "$HERE/patch_artifact.py"
bash scripts/evaluate_train.sh
rt_hidden_test
rt_end
