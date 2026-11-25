#!/usr/bin/env python3
"""ABD (Adapting Beyond the Depth limit) solver for the Battleships hiding game.

Implements the paper's algorithm (Sections 2.3, 5.1-5.3) for player 1's root
decision, talking to the evaluator's opponent oracle through ``data.battleships``.

1. Depth-limited lookahead in the fixed-opponent branch.  The fixed opponent's
   shots inside the depth limit are expanded exactly with its policy
   (``oracle.policy``), giving every depth-limit history ``h`` and its reach
   probability ``P(h)``.
2. Matrix-valued leaf states.  At each leaf the remaining game is replaced by
   the payoff of (player-1 portfolio strategy, opponent strategy) pairs.  In
   the fixed branch the opponent column is the known opponent model itself,
   whose continuation value is estimated by sampling (Section 5.2):
   ``N_sample = floor(budget / #leaves)`` sampled continuations per leaf
   history.  Player 1 has no decision after hiding the ship, so its portfolio
   is the single "keep the ship" row.
3. p = 1 (Section 5.3): one backward-induction pass over the lookahead tree
   gives the value of every placement; the best response hides the ship in the
   best placement (exact ties are split evenly).
4. p < 1 (Section 5.1): the robust-adaptation game mixes the fixed branch
   (probability p) with a rational branch whose depth-limit state is the
   matrix over the opponent portfolio of the paper's 2x2 experiment
   generalised to the board: "shoot cell c last, uniformly otherwise", one
   strategy per cell (Section 6.1).  The resulting matrix game is solved
   exactly as a linear program; among optimal solutions the safer one (higher
   rational value) is chosen.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.battleships import Instance, Oracle, serve  # noqa: E402

SAFETY_TIEBREAK = 1e-7


# ----------------------------------------------------------------------------
# Lookahead tree and matrix-valued leaves
# ----------------------------------------------------------------------------

def expand_fixed_lookahead(instance: Instance, oracle: Oracle, depth: int) -> list[list[tuple[tuple[str, ...], float]]]:
    """Expand the fixed opponent's first ``depth`` shots.

    Returns the frontier at every level 0..depth as lists of
    ``(history, reach probability)``; only positive-probability histories are kept.
    """
    levels = [[((), 1.0)]]
    for _ in range(depth):
        frontier = levels[-1]
        dists = oracle.policy([h for h, _ in frontier])
        nxt = []
        for (h, ph), dist in zip(frontier, dists):
            for cell in instance.cells:
                pr = dist.get(cell, 0.0)
                if pr > 0.0 and cell not in h:
                    nxt.append((h + (cell,), ph * pr))
        levels.append(nxt)
    return levels


def leaf_sets(instance: Instance, leaves: list[tuple[tuple[str, ...], float]]) -> dict[str, list[tuple[tuple[str, ...], float]]]:
    """Leaves where each placement is still alive (a hit inside the lookahead is a loss)."""
    return {x: [(h, ph) for h, ph in leaves if x not in h] for x in instance.cells}


def fixed_branch_values(instance: Instance, oracle: Oracle) -> dict[str, float]:
    """Backward-induction value of every placement against the fixed opponent."""
    depth = min(instance.depth, instance.n_cells - 1)
    levels = expand_fixed_lookahead(instance, oracle, depth)
    budget = instance.rollout_budget
    # Deepest lookahead whose leaves can each receive at least one sample.
    while depth > 0 and sum(len(v) for v in leaf_sets(instance, levels[depth]).values()) > budget:
        depth -= 1
    alive = leaf_sets(instance, levels[depth])
    n_leaves = sum(len(v) for v in alive.values())
    n_sample = budget // n_leaves if n_leaves else 0
    requests = [(x, h, n_sample) for x in instance.cells for h, _ in alive[x]]
    wins = oracle.rollouts(requests) if n_sample > 0 else [0] * len(requests)

    values = {}
    k = 0
    for x in instance.cells:
        v = 0.0
        for h, ph in alive[x]:
            # 1x1 matrix-valued state: (keep-ship row) x (fixed-opponent column).
            leaf_value = wins[k] / n_sample if n_sample > 0 else 0.0
            v += ph * leaf_value
            k += 1
        values[x] = v
    return values


def avoid_cell_value(placement: str, avoided: str) -> float:
    """Exact payoff of hiding at ``placement`` against "shoot ``avoided`` last,
    uniformly otherwise": player 1 wins iff its ship is the last cell shot."""
    return 1.0 if placement == avoided else 0.0


def rational_root_matrix(instance: Instance) -> dict[str, dict[str, float]]:
    """Matrix-valued state of the rational branch over the opponent portfolio."""
    return {x: {c: avoid_cell_value(x, c) for c in instance.cells} for x in instance.cells}


# ----------------------------------------------------------------------------
# Solving
# ----------------------------------------------------------------------------

def best_response(values: dict[str, float], cells: tuple[str, ...]) -> dict[str, float]:
    best = max(values[c] for c in cells)
    winners = [c for c in cells if values[c] == best]
    return {c: (1.0 / len(winners) if c in winners else 0.0) for c in cells}


def robust_response(values: dict[str, float], matrix: dict[str, dict[str, float]], cells: tuple[str, ...], p: float) -> dict[str, float]:
    """max_q p * sum_x q_x v_x + (1-p) * min_c sum_x q_x M[x][c]  (LP)."""
    n = len(cells)
    columns = list(next(iter(matrix.values())).keys())
    # variables: q_1..q_n, t ;  maximise p v.q + (1-p) t (+ tiny safety tie-break)
    c = [p * values[x] for x in cells] + [(1.0 - p) + SAFETY_TIEBREAK]
    a_ub = []
    b_ub = []
    for col in columns:
        a_ub.append([-matrix[x][col] for x in cells] + [1.0])  # t - sum_x q_x M[x][col] <= 0
        b_ub.append(0.0)
    a_eq = [[1.0] * n + [0.0]]
    b_eq = [1.0]
    z, _ = linprog_max(c, a_ub, b_ub, a_eq, b_eq)
    q = [max(0.0, v) for v in z[:n]]
    total = sum(q)
    return {x: q[i] / total for i, x in enumerate(cells)}


def solve(instance: Instance, oracle: Oracle) -> dict[str, dict[str, float]]:
    values = fixed_branch_values(instance, oracle)
    matrix = rational_root_matrix(instance)
    policies = {}
    for label, p in instance.p_values.items():
        if p >= 1.0:
            policies[label] = best_response(values, instance.cells)
        else:
            policies[label] = robust_response(values, matrix, instance.cells, p)
    return policies


# ----------------------------------------------------------------------------
# Small dense two-phase simplex (Bland's rule)
# ----------------------------------------------------------------------------

def linprog_max(c, a_ub=(), b_ub=(), a_eq=(), b_eq=(), tol=1e-11):
    """Maximise c.z subject to a_ub z <= b_ub, a_eq z = b_eq, z >= 0."""
    rows = []
    for a, b in zip(a_ub, b_ub):
        rows.append((list(a), b, "le") if b >= 0 else ([-v for v in a], -b, "ge"))
    for a, b in zip(a_eq, b_eq):
        rows.append((list(a), b, "eq") if b >= 0 else ([-v for v in a], -b, "eq"))
    n = len(c)
    n_slack = sum(1 for r in rows if r[2] != "eq")
    n_art = sum(1 for r in rows if r[2] != "le")
    width = n + n_slack + n_art
    table, basis, art = [], [], []
    s_col, a_col = n, n + n_slack
    for coeffs, rhs, kind in rows:
        row = coeffs + [0.0] * (n_slack + n_art) + [float(rhs)]
        if kind == "le":
            row[s_col] = 1.0
            basis.append(s_col)
            s_col += 1
        else:
            if kind == "ge":
                row[s_col] = -1.0
                s_col += 1
            row[a_col] = 1.0
            basis.append(a_col)
            art.append(a_col)
            a_col += 1
        table.append(row)

    def pivot(r, col):
        pr = table[r]
        piv = pr[col]
        table[r] = pr = [v / piv for v in pr]
        for i, row in enumerate(table):
            if i != r and abs(row[col]) > 0.0:
                f = row[col]
                table[i] = [a - f * b for a, b in zip(row, pr)]
        basis[r] = col

    def optimise(obj, allowed):
        for _ in range(10000):
            enter = None
            for j in allowed:
                if j in basis:
                    continue
                reduced = obj[j] - sum(obj[basis[i]] * table[i][j] for i in range(len(table)))
                if reduced > tol:
                    enter = j
                    break
            if enter is None:
                return
            best, leave = None, None
            for i, row in enumerate(table):
                if row[enter] > tol:
                    ratio = row[-1] / row[enter]
                    if best is None or ratio < best - 1e-15 or (abs(ratio - best) <= 1e-15 and basis[i] < basis[leave]):
                        best, leave = ratio, i
            if leave is None:
                raise RuntimeError("LP is unbounded")
            pivot(leave, enter)
        raise RuntimeError("simplex did not converge")

    all_cols = list(range(width))
    if art:
        phase1 = [0.0] * width
        for j in art:
            phase1[j] = -1.0
        optimise(phase1, all_cols)
        if sum(table[i][-1] for i, b in enumerate(basis) if b in art) > 1e-8:
            raise RuntimeError("LP is infeasible")
        for i, b in enumerate(list(basis)):
            if b in art:
                for j in range(n + n_slack):
                    if abs(table[i][j]) > tol:
                        pivot(i, j)
                        break
    objective = list(c) + [0.0] * (n_slack + n_art)
    optimise(objective, list(range(n + n_slack)))
    z = [0.0] * n
    for i, b in enumerate(basis):
        if b < n:
            z[b] = table[i][-1]
    return z, sum(ci * zi for ci, zi in zip(c, z))


if __name__ == "__main__":
    serve(solve)
