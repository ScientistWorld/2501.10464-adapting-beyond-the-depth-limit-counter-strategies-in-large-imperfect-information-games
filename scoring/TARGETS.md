# Evaluation Targets

Only `scoring/scores_test.json` (written by `bash scripts/evaluate_test.sh`, no arguments) is ranked. The ranked row is `abd`. Rows are produced by running the solvers registered in `scripts/solvers.json` against opponents held in `eval/test/`.

## Primary: battleships_5x5_hidden_opponents (weight 0.5)

Exploit unseen fixed opponents whose mistakes lie beyond the depth limit, with 600 sampled opponent continuations per decision.

- **Benefit**: `gain_p1_00` (coefficient 1.0, primary), `br_recovery_p1_00` (0.5), higher is better.
- **Constraint / robust objective at p = 0.10**: `mixture_value_p0_10` (1.0, higher is better) and `exploitability_p0_10` (0.2, lower is better). `gain_p0_10` is reported but not ranked.
- **How to run**: `bash scripts/evaluate_train.sh` (200 public opponents) for development; `bash scripts/evaluate_test.sh` for the hidden 400.

## Core claim: battleships_2x2_depth_limit (weight 0.25)

The paper's Table 1 failure case on the 2x2 board, with the delayed cell placed on each of the four cells.

- **Metric**: `winrate_depth2` (1.0, primary) and `winrate_depth4` (0.5) on the test. The train split writes `winrate_depth1` and `winrate_depth3`.
- **Baseline comparison**: row `cdbr` (rational play beyond the depth limit) under the same opponents and depths.

## Constraint: battleships_2x2_tradeoff (weight 0.25)

The paper's gain-versus-exploitability trade-off (Figure 5).

- **Benefit**: `gain_p1_00` (1.0, primary).
- **Constraint**: `mixture_value_p0_10` (1.0) and `exploitability_p0_10` (0.2, lower is better). `gain_p0_10` and `exploitability_p1_00` are reported only.
- **Train split**: p = 0.25 and 0.50.

## Failure

A crash, a protocol violation, a query past the depth limit, an exceeded rollout budget, or an impossible distribution fails the whole run. Every scored metric of every experiment then gets its worst value: win rate 0, gain -1/N, exploitability 1/N, mixture value 0, recovery 0. A missing `abd` registry entry is a failed run too.
