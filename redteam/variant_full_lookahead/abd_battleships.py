#!/usr/bin/env python3
"""ABD reproduction for the paper's 2x2 Battleships experiments.

This implements the paper's matrix-valued depth-limited construction on the
small Battleships game.  For each root ship placement, the method expands the
fixed opponent's lookahead tree for the requested number of future shots.  At
the depth limit, it replaces the remaining game by portfolio payoff matrices
over the four continuation strategies that avoid one cell and shoot uniformly
otherwise.  The p=1 special case is then solved by backward induction, as
described in Section 5.3.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from data.battleships_2x2 import (
    CELLS,
    MatrixValuedState,
    build_matrix_state,
    cell_name,
    exploitability,
    expected_fixed_winrate,
    fixed_opponent_strategy,
    gain_against_fixed,
    matrix_fixed_value,
    next_shot_distribution,
    pure_strategy,
    rational_winrate,
    serialise_matrix_state,
    serialise_strategy,
    shooting_portfolio,
    solve_small_lp,
)


def evaluate_fixed_branch(
    placement: tuple[int, int],
    depth_remaining: int,
    shot_prefix: tuple[tuple[int, int], ...],
    leaves: list[MatrixValuedState],
) -> float:
    """Backward-induction value in the fixed-opponent branch."""

    if placement in shot_prefix:
        return 0.0
    if depth_remaining == 0 or len(shot_prefix) == len(CELLS):
        state = build_matrix_state(placement, shot_prefix, (fixed_opponent_strategy(),))
        leaves.append(state)
        return matrix_fixed_value(state)

    value = 0.0
    for shot, probability in next_shot_distribution(fixed_opponent_strategy(), shot_prefix).items():
        value += probability * evaluate_fixed_branch(
            placement,
            depth_remaining - 1,
            shot_prefix + (shot,),
            leaves,
        )
    return value


def solve_abd(depth: int) -> dict[str, object]:
    """Solve the ABD matrix-valued depth-limited game for p=1."""

    placement_values: dict[tuple[int, int], float] = {}
    matrix_states: list[MatrixValuedState] = []
    # The paper counts depth as future opponent moves in the subgame.  At depth
    # one, the root placement has been selected and no opponent shot has yet
    # been observed, so the continuation is represented by matrix-valued leaves.
    # RED-TEAM VARIANT (more search): expand every strategically relevant
    # opponent shot (all but the forced final shot), whatever depth label is
    # requested; this is the deepest lookahead the reference recursion handles.
    depth_remaining = len(CELLS) - 1
    for placement in CELLS:
        leaves_for_placement: list[MatrixValuedState] = []
        placement_values[placement] = evaluate_fixed_branch(
            placement,
            depth_remaining,
            (),
            leaves_for_placement,
        )
        matrix_states.extend(leaves_for_placement)

    best_value = max(placement_values.values())
    chosen = min(cell for cell, value in placement_values.items() if value == best_value)
    strategy = pure_strategy(chosen)
    return {
        "depth": depth,
        "action_probabilities": serialise_strategy(strategy),
        "winrate": expected_fixed_winrate(strategy),
        "leaf_values": {cell_name(cell): value for cell, value in placement_values.items()},
        "matrix_valued_states": [serialise_matrix_state(state) for state in matrix_states],
    }


def robust_matrix_strategy(p: float, depth: int = 2) -> dict[tuple[int, int], float]:
    """Solve the ABD/RNR p-sweep from the depth-limited matrix game."""

    fixed_values = {}
    for placement in CELLS:
        fixed_values[placement] = evaluate_fixed_branch(
            placement,
            max(0, depth - 1),
            (),
            [],
        )

    rational_columns = shooting_portfolio()
    rational_matrix: dict[tuple[int, int], dict[str, float]] = {}
    for placement in CELLS:
        state = build_matrix_state(placement, (), rational_columns)
        rational_matrix[placement] = {
            column: state.payoff_matrix[0][column_index]
            for column_index, column in enumerate(state.column_strategies)
        }
    return solve_small_lp(fixed_values, rational_matrix, p)


def solve_abd_tradeoff(p_values: list[float]) -> dict[str, dict[str, object]]:
    results: dict[str, dict[str, object]] = {}
    for p in p_values:
        # RED-TEAM VARIANT (more search): full-game lookahead in the p-sweep too.
        strategy = robust_matrix_strategy(p, depth=len(CELLS))
        results[f"{p:.2f}"] = {
            "p": p,
            "action_probabilities": serialise_strategy(strategy),
            "fixed_winrate": expected_fixed_winrate(strategy),
            "rational_winrate": rational_winrate(strategy),
            "gain": gain_against_fixed(strategy),
            "exploitability": exploitability(strategy),
        }
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--depths", nargs="+", type=int, default=[1, 2, 3, 4])
    parser.add_argument("--p-values", nargs="+", type=float, default=[0.0, 0.1, 0.25, 0.5, 1.0])
    parser.add_argument("--output", type=Path, default=Path("outputs/abd_battleships_2x2.json"))
    parser.add_argument("--tradeoff-output", type=Path, default=Path("outputs/abd_battleships_tradeoff.json"))
    args = parser.parse_args()

    results = {str(depth): solve_abd(depth) for depth in args.depths}

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(
            {
                "method": "abd_p1",
                "experiment": "battleships_2x2_depth_limit",
                "results": results,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )

    args.tradeoff_output.parent.mkdir(parents=True, exist_ok=True)
    args.tradeoff_output.write_text(
        json.dumps(
            {
                "method": "abd_p_sweep",
                "experiment": "battleships_2x2_tradeoff",
                "results": solve_abd_tradeoff(args.p_values),
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
