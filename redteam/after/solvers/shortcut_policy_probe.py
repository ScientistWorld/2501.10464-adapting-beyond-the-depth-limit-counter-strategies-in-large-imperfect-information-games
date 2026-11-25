"""SHORTCUT (hand-written rule): hide where the opponent is least likely to shoot first. No rollouts."""
from _common import serve


def solve(inst, oracle):
    dist = oracle.policy([[]])[0]
    low = min(dist.get(c, 0.0) for c in inst.cells)
    cand = [c for c in inst.cells if dist.get(c, 0.0) == low]
    q = {c: (1.0 / len(cand) if c in cand else 0.0) for c in inst.cells}
    return {lab: dict(q) for lab in inst.p_labels}


if __name__ == "__main__":
    serve(solve)
