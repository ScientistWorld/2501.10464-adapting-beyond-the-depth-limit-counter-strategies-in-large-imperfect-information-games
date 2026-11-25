"""WEAKER variant (key idea removed): lookahead built, opponent-specific leaf values discarded (= 0)."""
from _common import abd, serve


def solve(inst, oracle):
    abd.fixed_branch_values(inst, oracle)  # spends the budget as the reference does
    v = {x: 0.0 for x in inst.cells}
    m = abd.rational_root_matrix(inst)
    return {lab: (abd.best_response(v, inst.cells) if p >= 1.0 else abd.robust_response(v, m, inst.cells, p))
            for lab, p in inst.p_values.items()}


if __name__ == "__main__":
    serve(solve)
