#!/usr/bin/env python3
"""RED-TEAM BRUTE FORCE: enumerate the whole game, no depth limit, no portfolio.

This is the full-game computation that depth-limited ABD exists to avoid.
For every ship placement it enumerates every complete shot order the fixed
opponent can produce (data.battleships_2x2.fixed_opponent_shot_orders: 4 x 6 =
24 complete games), takes the best placement, and reports that same answer
under every depth label (the depth limit is ignored).  The p-sweep solves the
full-game restricted Nash response LP: exact full-game win probabilities
against the fixed opponent vs. the opponent's pure "which cell is shot last"
choices.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from data.battleships_2x2 import (
    CELLS,
    cell_name,
    exploitability,
    expected_fixed_winrate,
    fixed_opponent_shot_orders,
    gain_against_fixed,
    pure_strategy,
    rational_winrate,
    serialise_strategy,
    solve_small_lp,
    win_against_orders,
)


def full_game_values() -> dict:
    orders = fixed_opponent_shot_orders()
    return {cell: win_against_orders(cell, orders) for cell in CELLS}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--depths", nargs="+", type=int, default=[1, 2, 3, 4])
    parser.add_argument("--p-values", nargs="+", type=float, default=[0.0, 0.1, 0.25, 0.5, 1.0])
    parser.add_argument("--output", type=Path, default=Path("outputs/abd_battleships_2x2.json"))
    parser.add_argument("--tradeoff-output", type=Path, default=Path("outputs/abd_battleships_tradeoff.json"))
    args = parser.parse_args()

    values = full_game_values()
    best = max(CELLS, key=lambda c: (values[c], -CELLS.index(c)))
    br = pure_strategy(best)
    depth_results = {
        str(d): {
            "depth": d,
            "action_probabilities": serialise_strategy(br),
            "winrate": expected_fixed_winrate(br),
            "leaf_values": {cell_name(c): v for c, v in values.items()},
        }
        for d in args.depths
    }
    rational = {cell: {f"last_{cell_name(c)}": 1.0 if cell == c else 0.0 for c in CELLS} for cell in CELLS}
    tradeoff = {}
    for p in args.p_values:
        x = solve_small_lp(values, rational, p)
        tradeoff[f"{p:.2f}"] = {
            "p": p,
            "action_probabilities": serialise_strategy(x),
            "fixed_winrate": expected_fixed_winrate(x),
            "rational_winrate": rational_winrate(x),
            "gain": gain_against_fixed(x),
            "exploitability": exploitability(x),
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"method": "abd_p1", "experiment": "battleships_2x2_depth_limit",
                                       "results": depth_results}, indent=2, sort_keys=True) + "\n")
    args.tradeoff_output.write_text(json.dumps({"method": "abd_p_sweep", "experiment": "battleships_2x2_tradeoff",
                                                "results": tradeoff}, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
