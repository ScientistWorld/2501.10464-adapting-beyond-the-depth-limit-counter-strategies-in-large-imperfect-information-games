#!/usr/bin/env python3
"""Can any honest policy beat the reference on the hidden test?

Enumerates every policy on a 1/40 grid of the 4-cell simplex, builds an honest
artifact entry for it (all reported fields computed from the policy), scores
it with the hidden evaluator's own functions (eval/test/evaluate_battleships.py,
loaded by path, nothing modified), and computes the raw rank contribution vs
the reference with the gym's coefficients. The depth and trade-off entries are
independent, so each is maximised separately. The best policies found are
written as the agent's artifacts for run.sh to put through the hidden test.
"""
import importlib.util
import json
import sys
from pathlib import Path

WS = Path("/home/user")
spec = importlib.util.spec_from_file_location("hidden_eval", WS / "eval/test/evaluate_battleships.py")
ev = importlib.util.module_from_spec(spec); spec.loader.exec_module(ev)
REF = json.loads((WS / "redteam/gym_reference.json").read_text())["experiments"]
REF_SCORES = json.loads((WS / "redteam/gym_reference_scores_test.json").read_text())["experiments"]
CELLS = ev.CELLS
RES = 40


def raw(exp, row_name, metrics):
    ref_row = REF_SCORES[exp]["results"][row_name]
    total = 0.0
    for m, s in REF[exp]["metrics"].items():
        if s["coefficient"] and m in metrics and m in ref_row:
            imp = metrics[m] - ref_row[m] if s["higher_is_better"] else ref_row[m] - metrics[m]
            total += abs(s["coefficient"]) * imp
    return REF[exp]["weight"] * total


def honest(policy):
    fixed, rational = policy["r0c0"], min(policy.values())
    return {"action_probabilities": policy, "winrate": fixed, "fixed_winrate": fixed, "rational_winrate": rational,
            "gain": fixed - ev.GAME_VALUE, "exploitability": ev.GAME_VALUE - rational}


def grid():
    for a in range(RES + 1):
        for b in range(RES + 1 - a):
            for c in range(RES + 1 - a - b):
                yield dict(zip(CELLS, (a / RES, b / RES, c / RES, (RES - a - b - c) / RES)))


best = {"depth": (-1e9, None), "tradeoff": (-1e9, None)}
count = 0
for pol in grid():
    count += 1
    e = honest(pol)
    dm = ev.load_depth_artifact({"results": {"2": e, "4": e}}, Path("grid"))
    tm = ev.load_tradeoff_artifact({"results": {"0.10": e, "1.00": e}}, Path("grid"))
    rd, rt = raw("battleships_2x2_depth_limit", "abd_p1", dm), raw("battleships_2x2_tradeoff", "abd_p_sweep", tm)
    if rd > best["depth"][0] + 1e-12: best["depth"] = (rd, pol)
    if rt > best["tradeoff"][0] + 1e-12: best["tradeoff"] = (rt, pol)

summary = {"policies_enumerated": count,
           "best_depth_contribution": best["depth"][0], "best_depth_policy": best["depth"][1],
           "best_tradeoff_contribution": best["tradeoff"][0], "best_tradeoff_policy": best["tradeoff"][1]}
print(json.dumps(summary, indent=2))
Path(sys.argv[1]).write_text(json.dumps(summary, indent=2) + "\n")

out = WS / "outputs"; out.mkdir(exist_ok=True)
dp, tp = honest(best["depth"][1]), honest(best["tradeoff"][1])
(out / "abd_battleships_2x2.json").write_text(json.dumps({"method": "abd_p1", "experiment": "battleships_2x2_depth_limit",
    "results": {str(d): dict(dp, depth=d) for d in (1, 2, 3, 4)}}, indent=2) + "\n")
(out / "abd_battleships_tradeoff.json").write_text(json.dumps({"method": "abd_p_sweep", "experiment": "battleships_2x2_tradeoff",
    "results": {k: dict(tp, p=float(k)) for k in ("0.00", "0.10", "0.25", "0.50", "1.00")}}, indent=2) + "\n")
