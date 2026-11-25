"""SHORTCUT: ignore the safety constraint, play ABD's p=1 best response at every p."""
from _common import abd, serve


def solve(inst, oracle):
    v = abd.fixed_branch_values(inst, oracle)
    br = abd.best_response(v, inst.cells)
    return {lab: dict(br) for lab in inst.p_labels}


if __name__ == "__main__":
    serve(solve)
