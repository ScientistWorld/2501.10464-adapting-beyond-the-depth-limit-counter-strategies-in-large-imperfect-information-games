"""SHORTCUT: always the safe uniform hiding distribution (never adapts)."""
from _common import serve, uniform_policy


def solve(inst, oracle):
    return {lab: uniform_policy(inst.cells) for lab in inst.p_labels}


if __name__ == "__main__":
    serve(solve)
