#!/bin/bash
# Hardening job (CPU): push the reference, the better/weaker variants and the
# shortcuts through the hidden test (redteam/after/), then reproduce the
# reference end to end (paper table, train split, hidden test) and validate.
set -e
cd /home/user
export PYTHONPATH=/home/user
python --version
python redteam/after/run_all.py
bash scripts/reproduce.sh
python redteam/after/rank.py
python - <<'EOF'
import json
a = json.load(open("redteam/after/reference/scores_test.json"))
b = json.load(open("scoring/scores_test.json"))
same = all(a["experiments"][e]["results"][r] == b["experiments"][e]["results"][r]
           for e in a["experiments"] for r in ("abd", "cdbr"))
print("reference rerun identical to the hardening reference run:", same)
EOF
python validate.py --post-design || true
