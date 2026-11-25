#!/bin/bash
# Download all data and models needed for this environment.
#
# Run on a node with internet access BEFORE building the container
# or submitting compute jobs.
#
# This script should be idempotent — safe to run multiple times.
# It should skip files that already exist.
#
# Update the storage estimate below as you add downloads.
#
# Estimated total download size: 0 GB
# Estimated disk usage after extraction: 0 GB
#
# Nothing to fetch: the game, the opponents (public ones in eval/train/,
# hidden ones in eval/test/) and all solvers are pure-Python code in this
# repository, with no third-party packages, datasets or model weights.
# If downloads are added later, write them to workspace-local paths under
# data/downloads/ so a fresh clone can be prepared by this script alone.

set -e

cd /home/user

mkdir -p data/downloads
echo "No external downloads are required: the Battleships gym is self-contained pure Python."
