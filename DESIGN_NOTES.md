# Train/Test Evaluation Design Notes

Superseded by `HARDENING.md` (iteration 11). The design in short:

- `eval/train/evaluate_battleships.py` and `eval/test/evaluate_battleships.py` are independent, self-contained evaluators with the same interface. Both run every solver in `scripts/solvers.json` through the protocol in `data/battleships.py` and recompute all metrics from the returned hiding distributions.
- Train: 2x2 rotations at depths 1/3 and p = 0.25/0.50, plus 200 public 5x5 opponents. Test: depths 2/4, p = 0.10/1.00, plus 400 5x5 opponents that exist only in `eval/test/`. The 5x5 metrics have the same names on both splits.
- Seeds, opponents, budgets, depth limits, required rows (`abd`, `cdbr`) and worst values are fixed in the evaluators. A failed run gets the worst value in every metric. There are no wall-clock limits, and the reference is deterministic.
- The earlier "consistency" metrics (agreement between reported and recomputed numbers) were removed: nothing reported is read any more.
