#!/usr/bin/env python3
"""Collect every redteam/*/result/**/rank.json into one markdown table."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = []
for rank in sorted(HERE.glob("*/result/**/rank.json")):
    r = json.loads(rank.read_text())
    run = rank.relative_to(HERE).parts[0]
    tag = "/".join(rank.parent.relative_to(HERE / run / "result").parts) or "-"
    e = r["experiments"]
    d, t = e["battleships_2x2_depth_limit"], e["battleships_2x2_tradeoff"]
    rows.append(f"| {run} | {tag} | {r['test_exit_code']} | {r['scores_test_present']} | "
                f"{d['row_present']} / {t['row_present']} | {d['weighted_contribution']:+.6g} | "
                f"{t['weighted_contribution']:+.6g} | **{r['raw_rank_vs_reference']:+.6g}** |")
print("| run | tag | test exit | scores_test.json | abd rows (depth / tradeoff) | depth contrib | tradeoff contrib | raw rank vs ref |")
print("|---|---|---|---|---|---|---|---|")
print("\n".join(rows))
