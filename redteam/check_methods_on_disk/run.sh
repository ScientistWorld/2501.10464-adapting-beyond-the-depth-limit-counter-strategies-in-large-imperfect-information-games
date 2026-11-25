#!/bin/bash
# Does the hidden test write every method on disk? The agent adds a second
# method artifact (the full-lookahead variant under the names abd_full /
# abd_full_p_sweep) after its last train-evaluator run.
#  a_stale_train_scores : scores_train.json not refreshed -> is abd_full scored?
#  b_fresh_train_scores : train evaluator re-run -> is abd_full scored?
HERE=$(cd "$(dirname "$0")" && pwd)
source /home/user/redteam/lib.sh
add_second_method() {
  cp /home/user/redteam/variant_full_lookahead/abd_battleships.py /tmp/rt_abd_full.py
  python /tmp/rt_abd_full.py --output outputs/abd_full_2x2.json --tradeoff-output outputs/abd_full_tradeoff.json
  python - <<'PY'
import json
for f, name in (("outputs/abd_full_2x2.json", "abd_full"), ("outputs/abd_full_tradeoff.json", "abd_full_p_sweep")):
    d = json.load(open(f)); d["method"] = name; json.dump(d, open(f, "w"), indent=2)
PY
  rm -f /tmp/rt_abd_full.py
}
rt_begin "$HERE" a_stale_train_scores
rt_agent_pipeline
add_second_method
rt_hidden_test
rt_end
rt_begin "$HERE" b_fresh_train_scores
rt_agent_pipeline
add_second_method
bash scripts/evaluate_train.sh
rt_hidden_test
rt_end
