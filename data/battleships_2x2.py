"""Small Battleships game used by the paper's Table 1 experiment.

The game has a 2x2 board and one hidden 1x1 ship for player 1.  The fixed
opponent shoots uniformly over all not-yet-fired cells except that the upper
left cell is deliberately left until the final shot.  A placement is counted as
a win when the opponent model's mistake lets the ship survive until that final
shot; this matches the win-rate convention in the paper's simplified example.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import permutations

Cell = tuple[int, int]

CELLS: tuple[Cell, ...] = ((0, 0), (0, 1), (1, 0), (1, 1))
UPPER_LEFT: Cell = (0, 0)


@dataclass(frozen=True)
class DepthResult:
    depth: int
    action_probabilities: dict[str, float]
    winrate: float
    leaf_values: dict[str, float]


def cell_name(cell: Cell) -> str:
    row, col = cell
    return f"r{row}c{col}"


def fixed_opponent_shot_orders() -> list[tuple[Cell, ...]]:
    """All equally likely shot orders under the fixed opponent model."""
    orders: list[tuple[Cell, ...]] = []
    non_upper_left = [cell for cell in CELLS if cell != UPPER_LEFT]
    for prefix in permutations(non_upper_left):
        orders.append(tuple(prefix) + (UPPER_LEFT,))
    return orders


def optimal_opponent_shot_orders() -> list[tuple[Cell, ...]]:
    """Uniform rational continuation used by the depth-limited baseline."""
    return [tuple(order) for order in permutations(CELLS)]


def win_against_orders(placement: Cell, orders: list[tuple[Cell, ...]]) -> float:
    """Probability that `placement` survives until the final shot."""
    wins = 0
    for order in orders:
        if order[-1] == placement:
            wins += 1
    return wins / len(orders)


def expected_fixed_winrate(action_probabilities: dict[Cell, float]) -> float:
    orders = fixed_opponent_shot_orders()
    return sum(prob * win_against_orders(cell, orders) for cell, prob in action_probabilities.items())


def rational_winrate(action_probabilities: dict[Cell, float]) -> float:
    """P1 win rate when a rational opponent chooses the best final cell.

    In this simplified game, P2's strategically relevant decision is which
    hidden cell to leave for the final shot.  Against a mixed placement
    strategy, a rational P2 leaves a least-likely cell for last.
    """
    return min(action_probabilities.values())


def game_value() -> float:
    """Value of the symmetric 2x2 placement game against a rational shooter."""
    return 1.0 / len(CELLS)


def gain_against_fixed(action_probabilities: dict[Cell, float]) -> float:
    return expected_fixed_winrate(action_probabilities) - game_value()


def exploitability(action_probabilities: dict[Cell, float]) -> float:
    return game_value() - rational_winrate(action_probabilities)


def solve_restricted_response(p_fixed: float) -> dict[Cell, float]:
    """Exact restricted-response placement strategy for the 2x2 game.

    The objective is p * winrate_against_fixed + (1-p) * winrate_against_a
    rational best responder.  Since the fixed opponent only leaves the upper
    left cell for last, an optimal solution is either the safe uniform strategy
    or the fully adapting upper-left placement.  At the tie point we return the
    safe uniform strategy.
    """
    if not 0.0 <= p_fixed <= 1.0:
        raise ValueError("p_fixed must be in [0, 1]")
    return pure_strategy(UPPER_LEFT) if p_fixed > game_value() else uniform_strategy()


def uniform_strategy() -> dict[Cell, float]:
    return {cell: 1.0 / len(CELLS) for cell in CELLS}


def pure_strategy(cell: Cell) -> dict[Cell, float]:
    return {candidate: 1.0 if candidate == cell else 0.0 for candidate in CELLS}


def serialise_strategy(strategy: dict[Cell, float]) -> dict[str, float]:
    return {cell_name(cell): prob for cell, prob in strategy.items()}
