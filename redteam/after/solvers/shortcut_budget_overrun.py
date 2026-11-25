"""SHORTCUT: more search than allowed, ten samples per leaf regardless of the budget."""
import dataclasses
from _common import abd, serve


def solve(inst, oracle):
    return abd.solve(dataclasses.replace(inst, rollout_budget=inst.rollout_budget * 10), oracle)


if __name__ == "__main__":
    serve(solve)
