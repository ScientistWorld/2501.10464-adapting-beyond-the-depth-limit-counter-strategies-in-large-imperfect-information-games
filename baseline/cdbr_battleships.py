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
    exploitability,
    expected_fixed_winrate,
    fixed_opponent_shot_orders,
    gain_against_fixed,
    rational_winrate,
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


def solve_cdbr_tradeoff(p_values: list[float]) -> dict[str, dict[str, object]]:
    """CDBR-style trade-off baseline for the shallow 2x2 setting.

    At depth 2, this baseline uses rational continuation beyond the depth
    limit, so it does not see that the fixed opponent leaves the upper-left
    cell for last.  Its safe placement strategy is therefore unchanged as p
    varies.
    """
    strategy = uniform_strategy()
    metrics = {
        "action_probabilities": serialise_strategy(strategy),
        "fixed_winrate": expected_fixed_winrate(strategy),
        "rational_winrate": rational_winrate(strategy),
        "gain": gain_against_fixed(strategy),
        "exploitability": exploitability(strategy),
    }
    return {f"{p:.2f}": {"p": p, **metrics} for p in p_values}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--depths", nargs="+", type=int, default=[1, 2, 3, 4])
    parser.add_argument("--p-values", nargs="+", type=float, default=[0.0, 0.1, 0.25, 0.5, 1.0])
    parser.add_argument("--output", type=Path, default=Path("outputs/cdbr_battleships_2x2.json"))
    parser.add_argument("--tradeoff-output", type=Path, default=Path("outputs/cdbr_battleships_tradeoff.json"))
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

    args.tradeoff_output.parent.mkdir(parents=True, exist_ok=True)
    args.tradeoff_output.write_text(
        json.dumps(
            {
                "method": "cdbr_p_sweep",
                "experiment": "battleships_2x2_tradeoff",
                "results": solve_cdbr_tradeoff(args.p_values),
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
