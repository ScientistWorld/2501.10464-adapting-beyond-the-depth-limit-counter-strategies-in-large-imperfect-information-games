"""2x2 Battleships primitives for the paper's Table 1/Figure 5 experiments.

The paper's small Battleships setting has one hidden 1x1 ship and a fixed
opponent who shoots uniformly without replacement except that the upper-left
cell is shot last.  ABD uses matrix-valued depth-limited leaves: after the
lookahead, continuation values are evaluated for a finite portfolio of shooting
strategies.  In this one-ship survival abstraction, the payoff is determined by
the opponent continuation column, but we still construct the full matrix state
so method code follows the paper's computation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations, permutations

Cell = tuple[int, int]

CELLS: tuple[Cell, ...] = ((0, 0), (0, 1), (1, 0), (1, 1))
UPPER_LEFT: Cell = (0, 0)


@dataclass(frozen=True)
class ShootingStrategy:
    """Continuation strategy: avoid one cell until all other cells are shot."""

    avoid_cell: Cell

    @property
    def name(self) -> str:
        return f"avoid_{cell_name(self.avoid_cell)}"


@dataclass(frozen=True)
class MatrixValuedState:
    """Depth-limit state with a portfolio payoff matrix."""

    placement: Cell
    shot_prefix: tuple[Cell, ...]
    row_strategies: tuple[str, ...]
    column_strategies: tuple[str, ...]
    payoff_matrix: tuple[tuple[float, ...], ...]


@dataclass(frozen=True)
class DepthResult:
    depth: int
    action_probabilities: dict[str, float]
    winrate: float
    leaf_values: dict[str, float]
    matrix_valued_states: list[dict[str, object]] = field(default_factory=list)


def cell_name(cell: Cell) -> str:
    row, col = cell
    return f"r{row}c{col}"


def shooting_portfolio() -> tuple[ShootingStrategy, ...]:
    return tuple(ShootingStrategy(cell) for cell in CELLS)


def fixed_opponent_strategy() -> ShootingStrategy:
    return ShootingStrategy(UPPER_LEFT)


def shot_orders(strategy: ShootingStrategy) -> tuple[tuple[Cell, ...], ...]:
    """All equally likely complete shot orders under an avoid-cell strategy."""

    prefix_cells = tuple(cell for cell in CELLS if cell != strategy.avoid_cell)
    return tuple(tuple(prefix) + (strategy.avoid_cell,) for prefix in permutations(prefix_cells))


def fixed_opponent_shot_orders() -> tuple[tuple[Cell, ...], ...]:
    return shot_orders(fixed_opponent_strategy())


def optimal_opponent_shot_orders() -> tuple[tuple[Cell, ...], ...]:
    """Uniform rational continuation over which cell is left for last."""

    return tuple(tuple(order) for order in permutations(CELLS))


def matching_orders(strategy: ShootingStrategy, shot_prefix: tuple[Cell, ...]) -> tuple[tuple[Cell, ...], ...]:
    return tuple(order for order in shot_orders(strategy) if order[: len(shot_prefix)] == shot_prefix)


def next_shot_distribution(strategy: ShootingStrategy, shot_prefix: tuple[Cell, ...]) -> dict[Cell, float]:
    """Conditional distribution for the next shot under a strategy."""

    orders = matching_orders(strategy, shot_prefix)
    if not orders or len(shot_prefix) >= len(CELLS):
        return {}
    counts: dict[Cell, int] = {}
    for order in orders:
        cell = order[len(shot_prefix)]
        counts[cell] = counts.get(cell, 0) + 1
    total = len(orders)
    return {cell: count / total for cell, count in counts.items()}


def win_against_orders(placement: Cell, orders: tuple[tuple[Cell, ...], ...]) -> float:
    """Probability that `placement` survives until the final shot."""

    if not orders:
        return 0.0
    wins = sum(1 for order in orders if order[-1] == placement)
    return wins / len(orders)


def continuation_value(
    placement: Cell,
    opponent_strategy: ShootingStrategy,
    shot_prefix: tuple[Cell, ...],
) -> float:
    """Exact value after a depth-limited prefix against a continuation strategy."""

    if placement in shot_prefix:
        return 0.0
    return win_against_orders(placement, matching_orders(opponent_strategy, shot_prefix))


def build_matrix_state(
    placement: Cell,
    shot_prefix: tuple[Cell, ...],
    column_strategies: tuple[ShootingStrategy, ...],
) -> MatrixValuedState:
    """Construct the matrix-valued leaf over the paper's continuation portfolio."""

    rows = shooting_portfolio()
    matrix = []
    for _row_strategy in rows:
        matrix.append(
            tuple(continuation_value(placement, col_strategy, shot_prefix) for col_strategy in column_strategies)
        )
    return MatrixValuedState(
        placement=placement,
        shot_prefix=shot_prefix,
        row_strategies=tuple(strategy.name for strategy in rows),
        column_strategies=tuple(strategy.name for strategy in column_strategies),
        payoff_matrix=tuple(matrix),
    )


def serialise_matrix_state(state: MatrixValuedState) -> dict[str, object]:
    return {
        "placement": cell_name(state.placement),
        "shot_prefix": [cell_name(cell) for cell in state.shot_prefix],
        "row_strategies": list(state.row_strategies),
        "column_strategies": list(state.column_strategies),
        "payoff_matrix": [list(row) for row in state.payoff_matrix],
    }


def matrix_fixed_value(state: MatrixValuedState) -> float:
    """P=1 ABD fixed-opponent leaf value from a one-column matrix state."""

    if len(state.column_strategies) != 1:
        raise ValueError("fixed value requires a one-column matrix")
    return max(row[0] for row in state.payoff_matrix)


def expected_fixed_winrate(action_probabilities: dict[Cell, float]) -> float:
    orders = fixed_opponent_shot_orders()
    return sum(prob * win_against_orders(cell, orders) for cell, prob in action_probabilities.items())


def rational_winrate(action_probabilities: dict[Cell, float]) -> float:
    """P1 win rate when a rational opponent chooses the best final cell."""

    return min(action_probabilities.values())


def game_value() -> float:
    return 1.0 / len(CELLS)


def gain_against_fixed(action_probabilities: dict[Cell, float]) -> float:
    return expected_fixed_winrate(action_probabilities) - game_value()


def exploitability(action_probabilities: dict[Cell, float]) -> float:
    return game_value() - rational_winrate(action_probabilities)


def uniform_strategy() -> dict[Cell, float]:
    return {cell: 1.0 / len(CELLS) for cell in CELLS}


def pure_strategy(cell: Cell) -> dict[Cell, float]:
    return {candidate: 1.0 if candidate == cell else 0.0 for candidate in CELLS}


def serialise_strategy(strategy: dict[Cell, float]) -> dict[str, float]:
    return {cell_name(cell): prob for cell, prob in strategy.items()}


def solve_small_lp(
    fixed_payoffs: dict[Cell, float],
    rational_matrix: dict[Cell, dict[str, float]],
    p_fixed: float,
) -> dict[Cell, float]:
    """Solve the robust matrix game by enumerating LP vertices.

    Maximize p * fixed_payoff(x) + (1-p) * v subject to v being no larger than
    the payoff against every rational continuation column.
    """

    if not 0.0 <= p_fixed <= 1.0:
        raise ValueError("p_fixed must be in [0, 1]")

    cells = list(CELLS)
    columns = list(next(iter(rational_matrix.values())).keys())
    constraints = [("zero", i) for i in range(len(cells))] + [("col", j) for j in range(len(columns))]
    best_objective = float("-inf")
    best_safety = float("-inf")
    best_x: list[float] | None = None

    for active in combinations(range(len(constraints)), len(cells)):
        equations: list[list[float]] = []
        rhs: list[float] = []
        equations.append([1.0, 1.0, 1.0, 1.0, 0.0])
        rhs.append(1.0)
        for constraint_index in active:
            kind, index = constraints[constraint_index]
            row = [0.0, 0.0, 0.0, 0.0, 0.0]
            if kind == "zero":
                row[index] = 1.0
                value = 0.0
            else:
                column_name = columns[index]
                for cell_index, cell in enumerate(cells):
                    row[cell_index] = -rational_matrix[cell][column_name]
                row[4] = 1.0
                value = 0.0
            equations.append(row)
            rhs.append(value)

        solution = solve_linear_system(equations, rhs)
        if solution is None:
            continue
        x = solution[:4]
        value = solution[4]
        if any(prob < -1e-9 for prob in x):
            continue
        if abs(sum(x) - 1.0) > 1e-7:
            continue
        if any(value - sum(rational_matrix[cell][column] * x[i] for i, cell in enumerate(cells)) > 1e-7 for column in columns):
            continue
        objective = p_fixed * sum(fixed_payoffs[cell] * x[i] for i, cell in enumerate(cells)) + (1.0 - p_fixed) * value
        if objective > best_objective + 1e-9 or (
            abs(objective - best_objective) <= 1e-9 and value > best_safety + 1e-9
        ):
            best_objective = objective
            best_safety = value
            best_x = [max(0.0, min(1.0, prob)) for prob in x]

    if best_x is None:
        raise RuntimeError("robust matrix LP has no feasible solution")
    total = sum(best_x)
    return {cell: best_x[i] / total for i, cell in enumerate(cells)}


def solve_linear_system(equations: list[list[float]], rhs: list[float]) -> list[float] | None:
    """Tiny Gaussian elimination helper for square systems."""

    n = len(rhs)
    matrix = [row[:] + [rhs_value] for row, rhs_value in zip(equations, rhs)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(matrix[row][col]))
        if abs(matrix[pivot][col]) < 1e-12:
            return None
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        scale = matrix[col][col]
        matrix[col] = [value / scale for value in matrix[col]]
        for row in range(n):
            if row == col:
                continue
            factor = matrix[row][col]
            matrix[row] = [a - factor * b for a, b in zip(matrix[row], matrix[col])]
    return [matrix[row][-1] for row in range(n)]
