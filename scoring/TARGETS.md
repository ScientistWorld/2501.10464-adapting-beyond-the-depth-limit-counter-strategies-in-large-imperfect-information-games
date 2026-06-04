# Evaluation Targets

## Primary: battleships_2x2_depth_limit

Tests whether a player can exploit a fixed opponent whose predictable mistake occurs after shallow search horizons.

- **Metric**: `winrate_depth1`, `winrate_depth2`, `winrate_depth3`, `winrate_depth4` (higher is better)
- **How to run**: run `bash scripts/reproduce.sh`, or run method and baseline artifacts followed by `bash scripts/evaluate.sh`

## Constraint: baseline_comparison

The benchmark must include the paper's depth-limited baseline under the same game, fixed opponent, win-rate definition, and depths so improvements cannot come from changing the task.

- **Metric**: the same `winrate_depth*` metrics for `cdbr`
- **How to run**: `bash scripts/baseline.sh && bash scripts/evaluate.sh`
