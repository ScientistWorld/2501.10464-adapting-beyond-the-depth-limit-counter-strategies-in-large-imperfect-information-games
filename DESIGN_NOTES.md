# Train/Test Evaluation Design Notes

## Checked

- Reviewed `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh` side by side. They call separate `eval/train/` and `eval/test/` evaluators and write `scoring/scores_train.json` and `scoring/scores_test.json`.
- Checked for hardcoded method defaults. The scripts enumerate JSON artifacts from `outputs/` unless explicit artifact paths are provided.
- Checked for train/test cross-imports and forbidden paper-agreement or wall-clock metrics. No cross-imports or paper-fit metrics were found.
- Confirmed `scoring/scores_train.json` and `scoring/scores_test.json` do not exist.
- Validated `reference.json` parses and every metric entry has `higher_is_better`, `coefficient`, and `description`.

## Changed

- Added method-independent policy consistency metrics to both split evaluators. The evaluators now recompute fixed-opponent win rate, rational win rate, gain, and exploitability from each artifact's serialized `action_probabilities` and score agreement with the reported scalar fields.
- Added the corresponding metrics to `scoring/reference.json`: `slice_policy_consistency_{shallow,deep}` and `slice_tradeoff_consistency_{low_p,high_p}`.
- Changed the visible trade-off low-p point from `p=0.00` to `p=0.25`; the old point was a near-trivial uniform-policy sanity point and provided weak anti-shortcut pressure. The held-out evaluator still uses separate `p=0.10` and `p=1.00` probes.
- Filled missing metric descriptions across `reference.json` so the scoring schema is self-describing.

## Runtime Concerns

- The train/test split currently scores only artifact-backed 2x2 Battleships experiments. `reference.json` also lists Leduc and 5x5 sampling experiments, but the current method artifacts do not emit those experiments and the split evaluators do not score them.
- The consistency checks require every scored result to include a normalized `action_probabilities` dictionary over `r0c0`, `r0c1`, `r1c0`, and `r1c1`. Future methods that only emit scalar metrics will fail the split evaluator until they produce policy artifacts.
- These checks reduce scalar fabrication shortcuts but do not prove the policy came from the paper's algorithm; they are lightweight artifact re-scoring, not method re-execution.

## Fixed Pattern

- Fixed the "trusted reported scalar" shortcut: train/test scoring no longer relies only on artifact-provided win/gain/safety values.
