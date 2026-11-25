"""Brute force within the budget: no lookahead, every rollout spent evenly at the root."""
from _common import abd, serve


def solve(inst, oracle):
    n = inst.rollout_budget // inst.n_cells
    wins = oracle.rollouts([(x, (), n) for x in inst.cells])
    v = {x: w / n for x, w in zip(inst.cells, wins)}
    m = abd.rational_root_matrix(inst)
    return {lab: (abd.best_response(v, inst.cells) if p >= 1.0 else abd.robust_response(v, m, inst.cells, p))
            for lab, p in inst.p_values.items()}


if __name__ == "__main__":
    serve(solve)
