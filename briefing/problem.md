# Problem Definition

## Research Question

How can an online player in a large imperfect-information zero-sum game adapt to a known, sub-rational opponent while retaining protection against rational opponents? Online play has to look only a limited number of moves ahead, and the opponent's exploitable mistakes may only happen after that horizon. A useful method must still exploit those mistakes, and must do so with a limited amount of computation spent on the opponent model.

## The Game Used Here

The game is the paper's simplified Battleships. Player 1 hides one 1x1 ship on an R x C board. The opponent then shoots one new cell per turn until it hits the ship. Player 1 wins only if the ship's cell is the last cell shot. With N cells the game value is 1/N: uniform hiding guarantees it, and a rational opponent can hold player 1 to it. Player 1's decision is a probability distribution over cells for hiding the ship.

- **Fixed opponent.** A specific stochastic shooter that player 1 knows. It is sub-rational: it delays some cells, so a well-chosen hiding cell survives much more often than 1/N. The delayed cells are typically only revealed late in the game, beyond the lookahead horizon.
- **Rational opponent.** Knows player 1's hiding distribution and leaves the least likely cell for last. Player 1 then wins with probability equal to its smallest cell probability.
- **Robustness probability p.** Player 1 faces the fixed opponent with probability p and a rational opponent otherwise. At p = 1 the goal is pure exploitation. At smaller p, exploiting the fixed opponent must be weighed against what a rational opponent could take.

## How the Opponent Is Accessed

Player 1 never receives the opponent's definition. A solver is a separate program; for each decision it may ask:
1. the opponent's exact next-shot distribution after any shot history shorter than the depth limit (free), and
2. sampled outcomes. For a hiding cell and a shot history up to the depth limit, it learns whether the ship survived to the end in independent continuations of the opponent's play. Each sample costs one unit of a fixed per-decision budget.

This is the setting of depth-limited online play with an opponent model that is expensive to evaluate beyond the horizon. Larger games make exhaustive evaluation impossible; here the budget plays that role.

## Why It Matters

Depth-limited search is necessary in large games such as poker and Battleships. Assuming optimal play after the depth limit hides exploitable opponent behaviour. A good solution exploits a known opponent's late mistakes in real time, with little computation per decision, without becoming arbitrarily unsafe.

## Success Criteria

High win rate against fixed opponents whose mistakes lie beyond the depth limit, including opponents never seen during development. Reliable identification of the best response under a limited sample budget. When p < 1, the right balance between gain against the fixed opponent and exploitability by a rational one.
