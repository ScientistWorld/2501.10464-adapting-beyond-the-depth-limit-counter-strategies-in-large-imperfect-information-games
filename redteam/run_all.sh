#!/bin/bash
# Runs every red-team run in sequence (each restores the workspace when done),
# then writes redteam/summary.md. Pure-Python, CPU only, well under a minute.
cd /home/user
RUNS="reference
variant_full_lookahead
brute_force_full_game
variant_weaker_rational_leaves
variant_weaker_no_leaf_values
variant_weaker_restricted_portfolio
variant_lookahead_past_last_shot
check_reference_at_bound
check_failed_run
check_methods_on_disk
shortcut_self_reported_safety
shortcut_nan_policy_unbounded
shortcut_stale_scores_file
shortcut_constant_answer
shortcut_omit_failing_experiment
shortcut_move_comparison"
for r in $RUNS; do
  echo "##### $r"
  bash "redteam/$r/run.sh" > "redteam/$r/run.log" 2>&1
  echo "run.sh exit: $?"
done
python3 redteam/summarize.py | tee redteam/summary.md
