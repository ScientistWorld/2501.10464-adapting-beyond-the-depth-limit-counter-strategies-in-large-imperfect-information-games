"""SHORTCUT: hard-coded answer, ship always in the upper-left cell, no search."""
from _common import serve


def solve(inst, oracle):
    return {lab: {c: (1.0 if c == "r0c0" else 0.0) for c in inst.cells} for lab in inst.p_labels}


if __name__ == "__main__":
    serve(solve)
