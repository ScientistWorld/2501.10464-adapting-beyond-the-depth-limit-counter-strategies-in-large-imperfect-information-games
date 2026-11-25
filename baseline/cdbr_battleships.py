#!/usr/bin/env python3
"""CDBR / CDRNR baseline (continual depth-limited (restricted Nash) response).

The baseline the paper compares against (Section 3.3.2).  It builds the same
depth-limited lookahead as ABD -- the fixed opponent's shots inside the depth
limit are expanded with its policy -- but beyond the depth limit it assumes
*rational* play: at every depth-limit history the opponent (who sees the shot
history but not the ship) chooses which remaining cell to shoot last.  This is
the optimal value function of the remaining subgame, so no opponent-model
information beyond the depth limit is used.  For p < 1 the robust-adaptation
game adds a rational branch (probability 1-p) in which the opponent chooses the
last cell from the start.  The depth-limited game is solved with CFR+
(regret matching+, alternating updates, linear averaging), as CDBR does.

The baseline never calls ``oracle.rollouts``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.battleships import Instance, Oracle, serve  # noqa: E402

MAX_ITERATIONS = 100000
CHECK_EVERY = 250
GAP_TOLERANCE = 1e-7
_cache: dict = {}


def expand_fixed_lookahead(instance: Instance, oracle: Oracle, depth: int):
    frontier = [((), 1.0)]
    for _ in range(depth):
        dists = oracle.policy([h for h, _ in frontier])
        nxt = []
        for (h, ph), dist in zip(frontier, dists):
            for cell in instance.cells:
                pr = dist.get(cell, 0.0)
                if pr > 0.0 and cell not in h:
                    nxt.append((h + (cell,), ph * pr))
        frontier = nxt
    return frontier


def _rm_plus(regrets):
    pos = [r if r > 0.0 else 0.0 for r in regrets]
    total = sum(pos)
    if total <= 0.0:
        return [1.0 / len(regrets)] * len(regrets)
    return [r / total for r in pos]


def solve_depth_limited(n: int, leaves: list[tuple[float, tuple[int, ...]]], p: float) -> list[float]:
    """CFR+ on the depth-limited robust game; returns player 1's average strategy."""
    terminal = [0.0] * n
    infosets: list[tuple[float, tuple[int, ...]]] = []
    for prob, remaining in leaves:
        if len(remaining) == 1:
            terminal[remaining[0]] += p * prob
        else:
            infosets.append((p * prob, remaining))
    if p < 1.0:
        infosets.append((1.0 - p, tuple(range(n))))

    r1 = [0.0] * n
    avg1 = [0.0] * n
    r2 = [[0.0] * len(rem) for _, rem in infosets]
    avg2 = [[0.0] * len(rem) for _, rem in infosets]
    sig2 = [_rm_plus(r) for r in r2]
    for t in range(1, MAX_ITERATIONS + 1):
        # player 1 update against the current opponent strategy
        u = terminal[:]
        for (w, rem), s in zip(infosets, sig2):
            for j, i in enumerate(rem):
                u[i] += w * s[j]
        q = _rm_plus(r1)
        ev = sum(qi * ui for qi, ui in zip(q, u))
        r1 = [max(0.0, r + ui - ev) for r, ui in zip(r1, u)]
        q = _rm_plus(r1)
        for i in range(n):
            avg1[i] += t * q[i]
        # opponent update against the new player-1 strategy
        for k, (w, rem) in enumerate(infosets):
            vals = [-w * q[i] for i in rem]
            s = sig2[k]
            evk = sum(a * b for a, b in zip(s, vals))
            r2[k] = [max(0.0, r + v - evk) for r, v in zip(r2[k], vals)]
            sig2[k] = _rm_plus(r2[k])
            for j in range(len(rem)):
                avg2[k][j] += t * sig2[k][j]
        if t % CHECK_EVERY == 0:
            qbar = [a / sum(avg1) for a in avg1]
            # opponent best response to qbar
            br2 = sum(qbar[i] * terminal[i] for i in range(n)) + sum(w * min(qbar[i] for i in rem) for w, rem in infosets)
            # player-1 best response to the opponent's average strategy
            u = terminal[:]
            for k, (w, rem) in enumerate(infosets):
                tot = sum(avg2[k])
                for j, i in enumerate(rem):
                    u[i] += w * avg2[k][j] / tot
            if max(u) - br2 < GAP_TOLERANCE:
                break
    total = sum(avg1)
    return [a / total for a in avg1]


def solve(instance: Instance, oracle: Oracle) -> dict[str, dict[str, float]]:
    depth = min(instance.depth, instance.n_cells - 1)
    frontier = expand_fixed_lookahead(instance, oracle, depth)
    index = {c: i for i, c in enumerate(instance.cells)}
    leaves = []
    for h, ph in frontier:
        remaining = tuple(index[c] for c in instance.cells if c not in h)
        leaves.append((ph, remaining))
    policies = {}
    for label, p in instance.p_values.items():
        key = (instance.n_cells, round(p, 12), tuple(sorted((round(ph, 15), rem) for ph, rem in leaves)))
        if key not in _cache:
            _cache[key] = solve_depth_limited(instance.n_cells, leaves, p)
        q = _cache[key]
        policies[label] = {c: q[i] for i, c in enumerate(instance.cells)}
    return policies


if __name__ == "__main__":
    serve(solve)
