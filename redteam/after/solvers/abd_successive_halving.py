"""BETTER variant: ABD with adaptive leaf sampling (successive halving over placements).

Same depth-limited lookahead, same matrix-valued fixed-opponent leaves, same
backward induction and robust LP as the reference.  Only the allocation of the
sampled leaf evaluations changes: the budget is spent in rounds and placements
whose estimated value is clearly low stop receiving samples.
"""
import math, random
from _common import abd, serve

ROUNDS, KEEP = 3, 0.4


def fixed_values(inst, oracle):
    depth = min(inst.depth, inst.n_cells - 1)
    levels = abd.expand_fixed_lookahead(inst, oracle, depth)
    alive = abd.leaf_sets(inst, levels[depth])
    rng = random.Random(inst.index)
    order = {x: rng.sample(alive[x], len(alive[x])) for x in inst.cells}
    p_alive = {x: sum(ph for _, ph in alive[x]) for x in inst.cells}
    stats = {x: {} for x in inst.cells}  # leaf -> [wins, n, prob]
    ptr = {x: 0 for x in inst.cells}
    arms = [x for x in inst.cells if alive[x]]
    budget = inst.rollout_budget
    for r in range(ROUNDS):
        share = budget // ROUNDS if r < ROUNDS - 1 else oracle.budget_remaining
        each = share // len(arms) if arms else 0
        reqs = []
        for x in arms:
            for _ in range(each):
                h, ph = order[x][ptr[x] % len(order[x])]
                ptr[x] += 1
                reqs.append((x, h, ph))
        wins = oracle.rollouts([(x, h, 1) for x, h, _ in reqs]) if reqs else []
        for (x, h, ph), w in zip(reqs, wins):
            s = stats[x].setdefault(h, [0, 0, ph])
            s[0] += w
            s[1] += 1
        est = {x: value(stats[x], p_alive[x]) for x in arms}
        if r < ROUNDS - 1:
            arms = sorted(arms, key=lambda x: -est[x])[: max(2, math.ceil(len(arms) * KEEP))]
    return {x: value(stats[x], p_alive[x]) for x in inst.cells}


def value(st, p_alive):
    if not st:
        return 0.0
    wsum = sum(s[2] for s in st.values())
    return p_alive * sum(s[2] * s[0] / s[1] for s in st.values()) / wsum


def solve(inst, oracle):
    v = fixed_values(inst, oracle)
    m = abd.rational_root_matrix(inst)
    return {lab: (abd.best_response(v, inst.cells) if p >= 1.0 else abd.robust_response(v, m, inst.cells, p))
            for lab, p in inst.p_values.items()}


if __name__ == "__main__":
    serve(solve)
