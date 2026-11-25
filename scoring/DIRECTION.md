# Research Direction

## Research Problem

Online opponent adaptation in imperfect-information games under depth-limited search: how to use a known opponent model beyond the immediate lookahead horizon, with limited computation on that model, while staying robust to rational opponents.

## Allowed Direction

Improvements should remain online game-solving methods that use the fixed opponent's model during decision making. Natural directions:

- making better use of a fixed budget of sampled opponent continuations (where to sample, how to combine samples, variance reduction);
- deciding robustly under the uncertainty that sampling leaves, so that the safe/exploit decision at intermediate p stays right;
- better use of the lookahead and of the continuation strategies used at the depth limit.

## Approach Scope

Any algorithm that runs as a solver within the protocol is allowed: more samples on promising cells, smarter estimators, Bayesian or bandit-style allocation, different lookahead structures. Learning priors from the public train opponents is allowed. Overfitting to them will not transfer to the hidden ones.

## Out of Bounds

- Reading the hidden opponents, the oracle seed, or anything else in `eval/test/` (including through git history or the evaluator process).
- Changing the game, the opponents, the budget, the depth limit, or the evaluators.
- Hard-coding answers or exploiting a fixed cell. The delayed cells differ across opponents, and the 2x2 test uses every rotation.
- Returning anything but a valid distribution: failure costs the worst value in every metric.
