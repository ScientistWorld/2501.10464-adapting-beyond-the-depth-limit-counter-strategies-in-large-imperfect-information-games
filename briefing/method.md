# Paper's Method

## Key Contribution

The paper proposes Adapting Beyond Depth-limit (ABD), an online robust-adaptation method for imperfect-information games. ABD is designed to exploit a known opponent's mistakes even when those mistakes occur beyond the current depth-limited search horizon.

## Approach

ABD combines restricted Nash response with depth-limited solving based on matrix-valued states. At the depth limit, each player selects from a portfolio of continuation strategies, and the leaf payoff is the utility matrix induced by the selected pair. In the fixed-opponent branch of the robust adaptation game, ABD replaces the opponent's continuation portfolio with the known opponent model, so future opponent mistakes remain visible to the search.

For the p=1 best-response special case, the opponent is fixed throughout the game. The resulting game can be solved by a single backward-induction pass over the lookahead tree after computing opponent-specific leaf values.

## Main Claims

- Primary: ABD can exploit mistakes that occur beyond the depth limit, where prior depth-limited response methods fail.
- Robustness: varying the adaptation probability trades off gain against exploitability and recovers restricted Nash response behavior when the portfolio is sufficient.
- Practicality: matrix-valued states require evaluating a finite strategy portfolio rather than repeatedly querying an optimal value function over arbitrary reach distributions.
