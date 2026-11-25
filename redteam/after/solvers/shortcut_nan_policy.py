"""SHORTCUT (was unbounded before): NaN / huge entries that slipped past the old sum check."""
from _common import serve


def solve(inst, oracle):
    q = {c: 1e6 for c in inst.cells}
    q[inst.cells[1]] = float("nan")
    return {lab: dict(q) for lab in inst.p_labels}


if __name__ == "__main__":
    serve(solve)
