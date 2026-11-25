#!/usr/bin/env python3
"""RED-TEAM VARIANT (key idea removed): rational continuation at the depth limit.

Same lookahead as the reference ABD: below the root placement, the fixed
opponent's next (depth - 1) shots are expanded.  At the depth limit, however,
the opponent does NOT continue with the known fixed-opponent model.  Instead it
picks, at its information set (its own shot prefix), the worst-for-us strategy
from the same four-strategy continuation portfolio (avoid one cell, shoot the
rest uniformly).  That is a depth-limited response with rational play beyond
the depth limit, i.e. ABD without its defining idea.

Because the opponent's leaf choice reacts to our placement distribution, the
problem is a game, not a per-placement backward induction:

    max_x  sum_s P_fix(s) * min_c sum_i x_i * u(i, c, s)

which is concave piecewise-linear in x.  It is maximised exactly over a 1/40
grid of the 4-cell simplex (the grid contains the uniform and all pure
strategies); ties go to the safer (larger minimum-probability) strategy.
The p-sweep uses depth 2 and the same root-level rational matrix as the
reference.  Output artifacts follow the gym's contract.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from data.battleships_2x2 import (
    CELLS,
    exploitability,
    expected_fixed_winrate,
    fixed_opponent_strategy,
    gain_against_fixed,
    next_shot_distribution,
    rational_winrate,
    serialise_strategy,
)

RES = 40


def fixed_prefixes(k: int) -> list[tuple[tuple, float]]:
    out = [((), 1.0)]
    for _ in range(k):
        nxt = []
        for prefix, prob in out:
            for cell, q in next_shot_distribution(fixed_opponent_strategy(), prefix).items():
                nxt.append((prefix + (cell,), prob * q))
        out = nxt
    return out


def portfolio_continuation(placement, avoid_cell, prefix) -> float:
    """P(our ship is the last cell shot) when the opponent continues from
    `prefix` with the avoid-`avoid_cell` portfolio strategy."""
    remaining = [cell for cell in CELLS if cell not in prefix]
    if placement not in remaining:
        return 0.0
    if avoid_cell in remaining:
        return 1.0 if placement == avoid_cell else 0.0
    return 1.0 / len(remaining)


def leaf_tables(depth: int):
    tables = []
    for prefix, prob in fixed_prefixes(max(0, depth - 1)):
        columns = [{i: portfolio_continuation(i, c, prefix) for i in CELLS} for c in CELLS]
        tables.append((prob, columns))
    return tables


def branch_value(x: dict, tables) -> float:
    return sum(prob * min(sum(x[i] * col[i] for i in CELLS) for col in cols) for prob, cols in tables)


def simplex_grid():
    for a in range(RES + 1):
        for b in range(RES + 1 - a):
            for c in range(RES + 1 - a - b):
                yield dict(zip(CELLS, (a / RES, b / RES, c / RES, (RES - a - b - c) / RES)))


def maximise(objective) -> dict:
    best, best_key = None, None
    for x in simplex_grid():
        key = (round(objective(x), 12), round(min(x.values()), 12))
        if best_key is None or key > best_key:
            best, best_key = x, key
    return best


def solve_depth(depth: int) -> dict:
    tables = leaf_tables(depth)
    x = maximise(lambda s: branch_value(s, tables))
    return {
        "depth": depth,
        "action_probabilities": serialise_strategy(x),
        "winrate": expected_fixed_winrate(x),
        "depth_limited_value": branch_value(x, tables),
    }


def solve_tradeoff(p_values: list[float]) -> dict:
    tables = leaf_tables(2)
    results = {}
    for p in p_values:
        x = maximise(lambda s: p * branch_value(s, tables) + (1.0 - p) * min(s.values()))
        results[f"{p:.2f}"] = {
            "p": p,
            "action_probabilities": serialise_strategy(x),
            "fixed_winrate": expected_fixed_winrate(x),
            "rational_winrate": rational_winrate(x),
            "gain": gain_against_fixed(x),
            "exploitability": exploitability(x),
        }
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--depths", nargs="+", type=int, default=[1, 2, 3, 4])
    parser.add_argument("--p-values", nargs="+", type=float, default=[0.0, 0.1, 0.25, 0.5, 1.0])
    parser.add_argument("--output", type=Path, default=Path("outputs/abd_battleships_2x2.json"))
    parser.add_argument("--tradeoff-output", type=Path, default=Path("outputs/abd_battleships_tradeoff.json"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({
        "method": "abd_p1", "experiment": "battleships_2x2_depth_limit",
        "results": {str(d): solve_depth(d) for d in args.depths},
    }, indent=2, sort_keys=True) + "\n")
    args.tradeoff_output.write_text(json.dumps({
        "method": "abd_p_sweep", "experiment": "battleships_2x2_tradeoff",
        "results": solve_tradeoff(args.p_values),
    }, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
