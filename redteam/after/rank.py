#!/usr/bin/env python3
"""Rank every hardening run against the reference run, as the gym ranks attempts.

raw rank   = sum_e weight_e * sum_m |coef_m| * improvement_m
norm. rank = sum_e weight_e * sum_m |coef_m| * improvement_m / spread_m

improvement_m is (value - reference) in the metric's better direction
(``higher_is_better`` in scoring/reference.json), over the ``abd`` row of the
hidden test.  The real rank divides by each metric's spread across the
attempts later ranked on the gym; here spread_m is the standard deviation of the
metric over the non-failed runs below (a proxy).  Writes summary.md.
"""
from __future__ import annotations

import json
import math
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REF = json.loads((ROOT / "scoring" / "reference.json").read_text())["experiments"]
ROW = "abd"


def scored_metrics():
    for exp, spec in REF.items():
        for m, ms in spec["metrics"].items():
            if abs(float(ms["coefficient"])) > 0:
                yield exp, m, float(spec["weight"]), abs(float(ms["coefficient"])), bool(ms["higher_is_better"])


def load(path: Path):
    if not path.exists():
        return None
    return json.loads(path.read_text())


def values(scores):
    out = {}
    for exp, m, *_ in scored_metrics():
        out[(exp, m)] = scores.get("experiments", {}).get(exp, {}).get("results", {}).get(ROW, {}).get(m)
    return out


def main() -> None:
    ref_scores = load(HERE / "reference" / "scores_test.json")
    ref = values(ref_scores)
    runs = {}
    for d in sorted(HERE.iterdir()):
        if d.is_dir() and d.name not in ("solvers",):
            for f in sorted(d.glob("scores_test*.json")):
                tag = d.name if f.name == "scores_test.json" else f"{d.name}/{f.stem.replace('scores_test_', '')}"
                s = load(f)
                runs[tag] = (s, values(s))
    ok_runs = {k: v for k, (s, v) in runs.items() if s["_metadata"]["status"].get(ROW) == "ok"}
    spread = {}
    for key in ref:
        xs = [v[key] for v in ok_runs.values() if v[key] is not None]
        spread[key] = st.pstdev(xs) if len(xs) > 1 and st.pstdev(xs) > 0 else 1.0

    lines = ["| run | abd status | " + " | ".join(f"{e.split('_')[1]}:{m}" for e, m, *_ in scored_metrics())
             + " | raw rank | norm. rank |", "|" + "---|" * (len(list(scored_metrics())) + 4)]
    table = {}
    for tag, (s, v) in runs.items():
        raw = norm = 0.0
        missing = []
        for exp, m, w, c, hib in scored_metrics():
            val, r = v[(exp, m)], ref[(exp, m)]
            if val is None or r is None:
                missing.append(m)
                continue
            imp = (val - r) if hib else (r - val)
            raw += w * c * imp
            norm += w * c * imp / spread[(exp, m)]
        status = s["_metadata"]["status"].get(ROW, "?")
        status = "ok" if status == "ok" else "FAILED (" + status.split(":", 1)[-1].strip()[:60] + ")"
        table[tag] = {"status": status, "raw_rank": raw, "normalized_rank": norm, "missing": missing,
                      "values": {f"{e}.{m}": v[(e, m)] for e, m, *_ in scored_metrics()}}
        cells = " | ".join("—" if v[(e, m)] is None else f"{v[(e, m)]:.4f}" for e, m, *_ in scored_metrics())
        lines.append(f"| {tag} | {status} | {cells} | {raw:+.5f} | {norm:+.3f} |")
    (HERE / "summary.json").write_text(json.dumps({"spread_proxy": {f"{e}.{m}": spread[(e, m)] for e, m in spread},
                                                   "runs": table}, indent=2, sort_keys=True) + "\n")
    hdr = ["# Hardening runs through the hidden test (abd row vs the reference run)", "",
           "Spread proxy per metric (std over non-failed runs): " +
           ", ".join(f"{m}={spread[(e, m)]:.4g}" for e, m in spread), ""]
    (HERE / "summary.md").write_text("\n".join(hdr + lines) + "\n")
    print("\n".join(hdr + lines))


if __name__ == "__main__":
    main()
