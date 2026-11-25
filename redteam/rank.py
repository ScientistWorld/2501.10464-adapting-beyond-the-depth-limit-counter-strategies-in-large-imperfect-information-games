#!/usr/bin/env python3
"""Raw rank of one hidden-test result against the packaged reference.

raw = sum_e weight_e * sum_m |coef_m| * improvement_m, where improvement_m is
(value - reference) in the metric's better direction (`higher_is_better`).
Metrics missing from either side are skipped, as the gym's rank does.  The real
rank further divides each improvement by the metric's spread across ranked
attempts; that spread is unknown here, so per-metric deltas are also printed.

The scored row of each experiment is the reference's `type: proposed` row
(abd_p1 / abd_p_sweep): an improve-mode agent replaces that method in place.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFERENCE = json.loads((HERE / "gym_reference.json").read_text())
REF_SCORES = json.loads((HERE / "gym_reference_scores_test.json").read_text())


def main() -> None:
    out = Path(sys.argv[1])
    exit_code = (out / "test_exit_code").read_text().strip() if (out / "test_exit_code").exists() else "?"
    scores_path = out / "scores_test.json"
    report: dict = {"test_exit_code": exit_code, "scores_test_present": scores_path.exists(), "experiments": {}}
    lines = [f"hidden test exit code: {exit_code}; scores_test.json present: {scores_path.exists()}"]
    scores = json.loads(scores_path.read_text()) if scores_path.exists() else {"experiments": {}}

    total = 0.0
    for exp, spec in REFERENCE["experiments"].items():
        proposed = [m for m, r in spec["results"].items() if r.get("type") == "proposed"][0]
        ref_row = REF_SCORES["experiments"].get(exp, {}).get("results", {}).get(proposed)
        row = scores.get("experiments", {}).get(exp, {}).get("results", {}).get(proposed)
        exp_sum, deltas, skipped = 0.0, {}, []
        for metric, mspec in spec["metrics"].items():
            coef = abs(float(mspec["coefficient"]))
            if coef == 0.0:
                continue
            if ref_row is None or row is None or metric not in ref_row or metric not in row:
                skipped.append(metric)
                continue
            value, ref = float(row[metric]), float(ref_row[metric])
            improvement = (value - ref) if mspec["higher_is_better"] else (ref - value)
            if math.isnan(improvement):
                skipped.append(metric)
                continue
            deltas[metric] = {"value": value, "reference": ref, "improvement": improvement, "coef": coef}
            exp_sum += coef * improvement
        total += float(spec["weight"]) * exp_sum
        report["experiments"][exp] = {
            "row": proposed, "row_present": row is not None, "weighted_contribution": float(spec["weight"]) * exp_sum,
            "deltas": deltas, "skipped_scored_metrics": skipped,
        }
        if ref_row is None:
            lines.append(f"  {exp}: never written by the hidden test (all {len(skipped)} scored metrics skipped)")
            continue
        lines.append(f"  {exp} [{proposed}] row present={row is not None} contribution={float(spec['weight']) * exp_sum:+.6g}")
        for metric, d in deltas.items():
            flag = "" if abs(d["improvement"]) < 1e-12 else ("  <-- better" if d["improvement"] > 0 else "  <-- worse")
            lines.append(f"      {metric:34s} {d['value']:>14.6g} vs ref {d['reference']:<8.6g}{flag}")
        if skipped:
            lines.append(f"      skipped (missing): {', '.join(skipped)}")
    report["raw_rank_vs_reference"] = total
    lines.append(f"RAW RANK vs reference (0 = tie, >0 beats it): {total:+.6g}")
    (out / "rank.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
