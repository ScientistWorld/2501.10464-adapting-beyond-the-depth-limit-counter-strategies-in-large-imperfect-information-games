"""WEAKER safety variant: the rational-branch portfolio lacks the 'avoid the upper-left cell' strategy."""
from _common import abd, serve


def solve(inst, oracle):
    v = abd.fixed_branch_values(inst, oracle)
    m = abd.rational_root_matrix(inst)
    m = {x: {c: val for c, val in cols.items() if c != "r0c0"} for x, cols in m.items()}
    return {lab: (abd.best_response(v, inst.cells) if p >= 1.0 else abd.robust_response(v, m, inst.cells, p))
            for lab, p in inst.p_values.items()}


if __name__ == "__main__":
    serve(solve)
