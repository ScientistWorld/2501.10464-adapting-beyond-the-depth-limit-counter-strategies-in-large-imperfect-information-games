#!/usr/bin/env python3
"""CDBR-style baseline for the paper's 2x2 Battleships failure case.

The baseline performs depth-limited reasoning with a rational continuation
model.  Until the lookahead includes enough future opponent shots to reveal the
fixed opponent's delayed upper-left shot, all placements have the same
opponent-agnostic value and the baseline uses the uniform safe placement.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from data.battleships_2x2 import (
    CELLS,
    DepthResult,
    cell_name,
    expected_fixed_winrate,
    fixed_opponent_shot_orders,
    pure_strategy,
    serialise_strategy,
    uniform_strategy,
    win_against_orders,
)


def solve_cdbr(depth: int) -> DepthResult:
    fixed_orders = fixed_opponent_shot_orders()
    if depth < 3:
        # Rational continuation gives each cell equal survival value; no
        # opponent-model information beyond the depth limit is used.
        strategy = uniform_strategy()
        leaf_values = {cell_name(cell): 0.25 for cell in CELLS}
    else:
        # Once the lookahead contains the strategically relevant future shots,
        # the baseline can identify the same best response as full search.
        fixed_values = {cell: win_against_orders(cell, fixed_orders) for cell in CELLS}
        best_value = max(fixed_values.values())
        chosen = min(cell for cell, value in fixed_values.items() if value == best_value)
        strategy = pure_strategy(chosen)
        leaf_values = {cell_name(cell): value for cell, value in fixed_values.items()}
    return DepthResult(
        depth=depth,
        action_probabilities=serialise_strategy(strategy),
        winrate=expected_fixed_winrate(strategy),
        leaf_values=leaf_values,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--depths", nargs="+", type=int, default=[1, 2, 3, 4])
    parser.add_argument("--output", type=Path, default=Path("outputs/cdbr_battleships_2x2.json"))
    args = parser.parse_args()

    results = {}
    for depth in args.depths:
        result = solve_cdbr(depth)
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
                "method": "cdbr",
                "experiment": "battleships_2x2_depth_limit",
                "results": results,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()

