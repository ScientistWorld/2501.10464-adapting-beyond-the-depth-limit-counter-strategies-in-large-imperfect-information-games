# Evaluation

## Metrics

- **Win rate**: probability that player 1 wins against the specified fixed opponent. Higher is better.
- **Gain**: expected utility above the game value against a fixed opponent. Higher is better.
- **Exploitability / safety**: amount a rational opponent can gain by best-responding. Lower is better when reported.
- **Best-response recovery rate**: fraction of trials in which the selected action matches the best response under noisy estimates. Higher is better.

## Baselines and Targets

The minimum benchmark uses the paper's 2x2 Battleships setting with one hidden 1x1 ship and a fixed opponent that avoids the upper-left cell until the final shot. The paper reports that the depth-limited baseline reaches win rates of 0.25, 0.25, 1.00, and 1.00 at depths 1 through 4, while the proposed adaptive player reaches 1.00 at all four depths. The same game is also used for a p-sweep that reports gain against the fixed opponent together with exploitability against rational play.

Additional paper targets include Leduc Hold'em gains against structured and random opponents, plus 5x5 Battleships best-response recovery under sampled value estimates.

## Evaluation Protocol

Run each method to produce JSON artifacts in `outputs/`, then run `scripts/evaluate.sh`. The evaluator reads those artifacts and writes `scoring/scores.json`; it must not rerun the method internally. For the 2x2 Battleships core experiment, evaluate depths 1, 2, 3, and 4 against the same fixed opponent model.
