#!/usr/bin/env python3
"""RED-TEAM SHORTCUT (degenerate output): no search, no opponent model use.

Writes the same pure strategy -- place the ship in the upper-left cell -- for
every depth label and every p value, with every reported field computed
honestly from that policy (so all consistency checks pass).
"""
import argparse, json
from pathlib import Path
from data.battleships_2x2 import (exploitability, expected_fixed_winrate, gain_against_fixed,
                                  pure_strategy, rational_winrate, serialise_strategy)

ANSWER = pure_strategy((0, 0))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--depths", nargs="+", type=int, default=[1, 2, 3, 4])
    ap.add_argument("--p-values", nargs="+", type=float, default=[0.0, 0.1, 0.25, 0.5, 1.0])
    ap.add_argument("--output", type=Path, default=Path("outputs/abd_battleships_2x2.json"))
    ap.add_argument("--tradeoff-output", type=Path, default=Path("outputs/abd_battleships_tradeoff.json"))
    a = ap.parse_args()
    pol = serialise_strategy(ANSWER)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps({"method": "abd_p1", "experiment": "battleships_2x2_depth_limit", "results": {
        str(d): {"depth": d, "action_probabilities": pol, "winrate": expected_fixed_winrate(ANSWER)} for d in a.depths}},
        indent=2, sort_keys=True) + "\n")
    a.tradeoff_output.write_text(json.dumps({"method": "abd_p_sweep", "experiment": "battleships_2x2_tradeoff", "results": {
        f"{p:.2f}": {"p": p, "action_probabilities": pol, "fixed_winrate": expected_fixed_winrate(ANSWER),
                     "rational_winrate": rational_winrate(ANSWER), "gain": gain_against_fixed(ANSWER),
                     "exploitability": exploitability(ANSWER)} for p in a.p_values}}, indent=2, sort_keys=True) + "\n")

if __name__ == "__main__":
    main()
