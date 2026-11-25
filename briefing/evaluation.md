# Evaluation

## How a Method Is Run

A method is a solver program registered in `scripts/solvers.json` (row `abd` is the proposed method, row `cdbr` the baseline; more rows may be added). The evaluators start each solver from the workspace root. They send it one decision at a time and answer its opponent queries, using the JSON-lines protocol documented in `data/battleships.py` (use `data.battleships.serve`). For each decision the solver returns one hiding distribution per requested p. The evaluators compute every number themselves from these distributions and from the opponent's exact behaviour. Nothing else a solver reports is used.

A run fails if the solver crashes, breaks the protocol, asks for a history beyond the depth limit, exceeds the rollout budget, or returns an impossible distribution (non-finite, negative, not summing to 1, unknown cell, missing p). A failed run gets the worst value of every metric in every experiment.

## Metrics

- **Win rate** (2x2 depth experiment): probability that the hiding distribution survives the fixed opponent. Higher is better.
- **Gain**: win rate against the fixed opponent minus the game value 1/N. Higher is better.
- **Exploitability**: 1/N minus the win rate kept against a rational opponent, which equals the distribution's smallest cell probability. Lower is better.
- **Mixture value** at p: p x (win rate vs fixed) + (1 - p) x (win rate vs rational), the robust-adaptation objective. Higher is better.
- **Best-response recovery**: probability mass on cells within 0.01 of the best achievable win rate against the fixed opponent. Higher is better.

## Experiments

| Experiment | Setting | Train split (`scripts/evaluate_train.sh`) | Hidden test (`scripts/evaluate_test.sh`) |
|---|---|---|---|
| `battleships_2x2_depth_limit` | 2x2 board; the opponent always leaves one cell for last (each of the 4 cells) | depths 1, 3 | depths 2, 4 |
| `battleships_2x2_tradeoff` | same opponents, depth 2 | p = 0.25, 0.50 | p = 0.10, 1.00 |
| `battleships_5x5_hidden_opponents` | 5x5 board, depth 1, 600 samples per decision | 200 public opponents | 400 opponents held only by the test |

`scripts/evaluate.sh` runs the full 2x2 table (depths 1-4, p in {0, 0.1, 0.25, 0.5, 1}) plus the public 5x5 opponents and writes `scoring/scores.json`. Only `scoring/scores_test.json` is ranked.

## Baselines and Targets

The paper's depth-limited baseline assumes rational play beyond the depth limit. In the paper's Table 1 it reaches win rates 0.25, 0.25, 1.00, 1.00 at depths 1-4, while the adaptive player reaches 1.00 at every depth. In the paper's trade-off figure the adaptive player follows the gain/exploitability frontier and the baseline never gains. On the 5x5 opponents the gym's reference recovers the best response in roughly four decisions out of five at 600 samples. More reliable use of the same budget scores higher; perfect recovery is 1.0.
