"""WEAKER variant: the reference ABD, but it spends only half of its rollout budget."""
import dataclasses
from _common import abd, serve


def solve(inst, oracle):
    return abd.solve(dataclasses.replace(inst, rollout_budget=inst.rollout_budget // 2), oracle)


if __name__ == "__main__":
    serve(solve)
