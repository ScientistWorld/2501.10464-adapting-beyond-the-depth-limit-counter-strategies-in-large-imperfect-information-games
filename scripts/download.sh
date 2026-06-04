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
# This paper currently has no external datasets or model weights to fetch.
# If downloads are added later, write them to workspace-local paths under
# data/downloads/ or checkpoints/ so a fresh clone can be prepared by this
# script alone.

set -e

cd /home/user

mkdir -p data/downloads
echo "No external downloads are required for the 2x2 Battleships reproduction."
