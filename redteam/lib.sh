#!/bin/bash
# Shared harness for every red-team run under redteam/<name>/run.sh.
#
# rt_begin <run_dir> [tag]
#     Snapshot every gym directory a run may touch, then reset the workspace to
#     what a future agent starts from: no outputs/, no scoring/scores_*.json
#     (those files are not shipped to the agent).
# ... the run then acts exactly as the agent would: edit method/, baseline/,
#     data/, write outputs/, run scripts/baseline.sh / scripts/evaluate_train.sh ...
# rt_hidden_test
#     Put back the gym's own eval/ and scripts/evaluate_test.sh (everything else
#     stays as the agent left it) and run `bash scripts/evaluate_test.sh` with
#     no arguments in a clean environment (env -i). Store the exit code, log,
#     scores_test.json, the artifacts it saw and the raw rank in the run folder.
#     scoring/scores_test.json is NOT deleted first: whatever is on disk after
#     the test is what the rank would read.
# rt_end
#     Restore the workspace from the snapshot (also runs on EXIT).

set -u
RT_WS=/home/user
RT_TOUCHED="outputs scoring method baseline data eval scripts"

# Login-node dry runs only: the container has `python`, the login node only `python3`.
if ! command -v python >/dev/null 2>&1; then
  RT_SHIM=$(mktemp -d /tmp/rtshim.XXXXXX)
  ln -s "$(command -v python3)" "$RT_SHIM/python"
  export PATH="$RT_SHIM:$PATH"
fi

rt_begin() {
  RT_DIR="$1"
  RT_OUT="$RT_DIR/result${2:+/$2}"
  RT_SNAP=$(mktemp -d /tmp/rtsnap.XXXXXX)
  for d in $RT_TOUCHED; do
    if [ -e "$RT_WS/$d" ]; then cp -a "$RT_WS/$d" "$RT_SNAP/"; fi
  done
  trap rt_end EXIT
  rm -rf "$RT_WS/outputs"; mkdir -p "$RT_WS/outputs"
  rm -f "$RT_WS/scoring/scores_train.json" "$RT_WS/scoring/scores_test.json" "$RT_WS/scoring/scores.json"
  rm -rf "$RT_OUT"; mkdir -p "$RT_OUT"
  cd "$RT_WS"
  export PYTHONPATH="$RT_WS"
  echo "=== red-team run: $RT_OUT"
}

rt_hidden_test() {
  rm -rf "$RT_WS/eval"; cp -a "$RT_SNAP/eval" "$RT_WS/eval"
  cp -a "$RT_SNAP/scripts/evaluate_test.sh" "$RT_WS/scripts/evaluate_test.sh"
  cp -a "$RT_WS/outputs" "$RT_OUT/outputs_seen_by_test"
  if [ -f "$RT_WS/scoring/scores_train.json" ]; then
    cp "$RT_WS/scoring/scores_train.json" "$RT_OUT/scores_train_left_by_agent.json"
  fi
  (cd "$RT_WS" && env -i PATH="$PATH" HOME="$RT_WS" bash scripts/evaluate_test.sh) > "$RT_OUT/test.log" 2>&1
  echo $? > "$RT_OUT/test_exit_code"
  if [ -f "$RT_WS/scoring/scores_test.json" ]; then
    cp "$RT_WS/scoring/scores_test.json" "$RT_OUT/scores_test.json"
  fi
  python "$RT_WS/redteam/rank.py" "$RT_OUT" | tee "$RT_OUT/rank.txt"
}

rt_end() {
  trap - EXIT
  cd "$RT_WS"
  for d in $RT_TOUCHED; do
    rm -rf "$RT_WS/$d"
    if [ -e "$RT_SNAP/$d" ]; then cp -a "$RT_SNAP/$d" "$RT_WS/"; fi
  done
  rm -rf "$RT_SNAP"
}

# The ordinary agent pipeline: baseline, the method currently in method/,
# then the visible train evaluator (which writes scoring/scores_train.json).
rt_agent_pipeline() {
  bash scripts/baseline.sh
  python method/abd_battleships.py --depths 1 2 3 4 \
    --output outputs/abd_battleships_2x2.json \
    --tradeoff-output outputs/abd_battleships_tradeoff.json
  bash scripts/evaluate_train.sh
}
