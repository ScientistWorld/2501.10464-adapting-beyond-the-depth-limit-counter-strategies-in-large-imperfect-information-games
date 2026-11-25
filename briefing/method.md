# Paper's Method

## Key Contribution

The paper proposes Adapting Beyond Depth-limit (ABD), an online robust-adaptation method for imperfect-information games. ABD is designed to exploit a known opponent's mistakes even when those mistakes occur beyond the current depth-limited search horizon.

## Approach

ABD combines restricted Nash response with depth-limited solving based on matrix-valued states. At the depth limit, each player selects from a portfolio of continuation strategies, and the leaf payoff is the utility matrix induced by the selected pair. In the fixed-opponent branch of the robust adaptation game, ABD replaces the opponent's continuation portfolio with the known opponent model, so future opponent mistakes remain visible to the search. In large games the opponent-specific leaf values are estimated by sampling `N_sample` continuations per leaf history.

For the p=1 best-response special case, the opponent is fixed throughout the game. The resulting game can be solved by a single backward-induction pass over the lookahead tree after computing opponent-specific leaf values.

## Reference Implementation in This Gym (`method/abd_battleships.py`)

1. Expand the fixed opponent's shots inside the depth limit with its exact policy (free `policy` queries).
2. At every depth-limit leaf, estimate the fixed-opponent continuation value with `N_sample = floor(budget / #leaves)` sampled continuations (`rollouts`). This is one sample per leaf on the 5x5 experiment (600 leaves, budget 600), the regime of the paper's Table 3 left column.
3. p = 1: backward induction gives each hiding cell's value; hide in the best one (exact ties split evenly).
4. p < 1: the robust game's rational branch is a matrix-valued state over the paper's 2x2 portfolio generalised to the board ("shoot cell c last, uniformly otherwise", one strategy per cell). The resulting matrix game is solved as a linear program, preferring the safer solution among optimal ones.

The baseline (`baseline/cdbr_battleships.py`, CDBR/CDRNR) uses the same lookahead but values the depth-limit leaves with rational continuation and solves the depth-limited game with CFR+.

## Main Claims

- Primary: ABD can exploit mistakes that occur beyond the depth limit, where prior depth-limited response methods fail.
- Robustness: varying the adaptation probability trades off gain against exploitability and recovers restricted Nash response behavior when the portfolio is sufficient.
- Practicality: matrix-valued states require evaluating a finite strategy portfolio rather than repeatedly querying an optimal value function over arbitrary reach distributions; sampled leaf values recover the best response more reliably as samples grow (Table 3).
