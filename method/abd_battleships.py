#!/usr/bin/env python3
"""ABD reproduction for the paper's 2x2 Battleships experiment.

This implements the p=1 special case described in Section 5.3: because the
opponent is fixed both before and beyond the depth limit, ABD evaluates
opponent-specific matrix-valued leaves once and selects a best response by
backward induction.  The portfolio contains the four pure ship placements.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from data.battleships_2x2 import (
    CELLS,
    DepthResult,
    cell_name,
    exploitability,
    expected_fixed_winrate,
    fixed_opponent_shot_orders,
    gain_against_fixed,
    pure_strategy,
    rational_winrate,
    serialise_strategy,
    solve_restricted_response,
    win_against_orders,
)


def solve_abd(depth: int) -> DepthResult:
    """Solve the ABD matrix-valued depth-limited game for p=1.

    The root action is player 1's ship placement.  At the depth limit, ABD uses
    values computed under each portfolio placement against the fixed opponent
    model, instead of replacing the future with rational/opponent-agnostic play.
    """
    # In this p=1 toy game, the fixed-model leaf values are available at every depth.
    orders = fixed_opponent_shot_orders()
    leaf_values = {cell_name(cell): win_against_orders(cell, orders) for cell in CELLS}
    best_value = max(leaf_values.values())
    best_cells = [cell for cell in CELLS if leaf_values[cell_name(cell)] == best_value]
    chosen = min(best_cells)
    strategy = pure_strategy(chosen)
    return DepthResult(
        depth=depth,
        action_probabilities=serialise_strategy(strategy),
        winrate=expected_fixed_winrate(strategy),
        leaf_values=leaf_values,
    )


def solve_abd_tradeoff(p_values: list[float]) -> dict[str, dict[str, object]]:
    """Solve the exact robust ABD/RNR trade-off for the 2x2 game.

    With the search rooted at the initial placement decision, the matrix-valued
    continuation in ABD is an exact restricted-response game: P1 maximizes the
    mixture of payoff against the fixed opponent and payoff against a rational
    best responder.  `solve_restricted_response` returns that exact solution.
    """
    results: dict[str, dict[str, object]] = {}
    for p in p_values:
        strategy = solve_restricted_response(p)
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

    results = {}
    for depth in args.depths:
        result = solve_abd(depth)
        results[str(depth)] = {
            "depth": depth,
            "action_probabilities": result.action_probabilities,
            "winrate": result.winrate,
            "leaf_values": result.leaf_values,
        }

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
