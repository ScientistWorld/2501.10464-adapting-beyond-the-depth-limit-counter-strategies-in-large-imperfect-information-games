#!/bin/bash
# TEMPORARY (red-team iteration): run every redteam/<name>/run.sh in the gym
# container. Restored to the gym's own run.sh after the job.
set -e
cd /home/user
bash redteam/run_all.sh
