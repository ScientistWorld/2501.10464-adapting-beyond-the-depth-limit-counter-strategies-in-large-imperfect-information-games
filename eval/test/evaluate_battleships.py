#!/usr/bin/env python3
"""Hidden-test evaluator for the Battleships opponent-adaptation gym.

Self-contained: it imports nothing from the workspace.  It runs every solver
registered in ``scripts/solvers.json`` (plus the required rows ``abd`` and
``cdbr``) as a separate process, serves the fixed opponents of the hidden test
through the query protocol described in ``data/battleships.py``, and scores the
returned hiding distributions.

* The opponents exist only here (and only in this process's memory while the
  solvers run).  Exact win probabilities are computed after every solver has
  returned.
* Every scored number is recomputed from the returned distributions.  Nothing
  a solver reports besides its distributions is read.
* A crash, a protocol violation, an exceeded rollout budget, or an impossible
  distribution (non-finite, negative, not summing to one, unknown cell, missing
  p) fails the method's whole run: every scored metric of every experiment gets
  its worst value.
* Seeds, opponents, depth limits, budgets and p values are fixed here.  No
  wall-clock limits.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import subprocess
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[2]
REQUIRED_ROWS = ("abd", "cdbr")
HIDDEN_SEED = 860_217_443  # opponent family draw for the hidden 5x5 experiment
ORACLE_SEED = 31_415_927   # sampling stream of the rollout oracle
N_HIDDEN_5X5 = 400
RECOVERY_TOL = 0.01
EPS = 1e-9


# ----------------------------------------------------------------------------
# Game and opponents
# ----------------------------------------------------------------------------

def board_cells(rows: int, cols: int) -> list[str]:
    return [f"r{r}c{c}" for r in range(rows) for c in range(cols)]


class Opponent:
    """Shooter: ``opening`` uniformly random shots, then Plackett-Luce shots with
    the given weights (a zero-weight cell is only shot once nothing else is left)."""

    def __init__(self, cells: list[str], opening: int, weights: list[float]):
        self.cells = cells
        self.n = len(cells)
        self.opening = opening
        self.w = [float(x) for x in weights]
        self.index = {c: i for i, c in enumerate(cells)}

    def policy(self, hist: list[int]) -> list[float]:
        shot = set(hist)
        rem = [i for i in range(self.n) if i not in shot]
        out = [0.0] * self.n
        if not rem:
            return out
        tot = sum(self.w[i] for i in rem)
        if len(hist) < self.opening or tot <= 0.0:
            for i in rem:
                out[i] = 1.0 / len(rem)
        else:
            for i in rem:
                out[i] = self.w[i] / tot
        return out

    def sample_win(self, rng: random.Random, x: int, hist: list[int]) -> int:
        """One continuation from ``hist``; 1 iff cell ``x`` is shot last."""
        shot = set(hist)
        if x in shot:
            return 0
        rem = [i for i in range(self.n) if i not in shot]
        k = self.opening - len(hist)
        if k > 0:
            opened = rng.sample(rem, min(k, len(rem)))
            if x in opened:
                return 0
            opened = set(opened)
            rem = [i for i in rem if i not in opened]
        if len(rem) == 1:
            return 1 if rem[0] == x else 0
        if any(self.w[i] <= 0.0 for i in rem):
            rem = list(rem)
            while len(rem) > 1:
                tot = sum(self.w[i] for i in rem)
                if tot <= 0.0:
                    pick = rem[rng.randrange(len(rem))]
                else:
                    u = rng.random() * tot
                    acc = 0.0
                    pick = rem[-1]
                    for i in rem:
                        acc += self.w[i]
                        if u < acc:
                            pick = i
                            break
                if pick == x:
                    return 0
                rem.remove(pick)
            return 1 if rem[0] == x else 0
        # exponential clocks: Plackett-Luce order = increasing clocks
        tx = -math.log(1.0 - rng.random()) / self.w[x]
        for i in rem:
            if i != x and -math.log(1.0 - rng.random()) / self.w[i] > tx:
                return 0
        return 1

    # -- exact P(cell is shot last) ------------------------------------------
    def exact_last(self) -> list[float]:
        probs = self._enumerate() if self.n <= 7 else self._quadrature()
        total = sum(probs)
        if abs(total - 1.0) > 1e-6:
            raise RuntimeError(f"exact last-shot probabilities sum to {total}")
        return probs

    def _enumerate(self) -> list[float]:
        out = [0.0] * self.n

        def rec(rem: list[int], depth: int, prob: float):
            if len(rem) == 1:
                out[rem[0]] += prob
                return
            tot = sum(self.w[i] for i in rem)
            for i in rem:
                if depth < self.opening or tot <= 0.0:
                    pr = 1.0 / len(rem)
                else:
                    pr = self.w[i] / tot
                if pr > 0.0:
                    rec([j for j in rem if j != i], depth + 1, prob * pr)

        rec(list(range(self.n)), 0, 1.0)
        return out

    def _quadrature(self, points: int = 2400) -> list[float]:
        w, n, k = self.w, self.n, self.opening
        if min(w) <= 0.0:
            raise RuntimeError("quadrature needs positive weights")
        s0 = math.log(1e-2 / max(w))
        s1 = math.log(60.0 / min(w))
        h = (s1 - s0) / points
        acc = [0.0] * n
        for step in range(points + 1):
            t = math.exp(s0 + step * h)
            coef = 1.0 if step in (0, points) else (4.0 if step % 2 else 2.0)
            F = [-math.expm1(-wy * t) for wy in w]
            prod = 1.0
            for f in F:
                prod *= f
            inv = [1.0 / f for f in F]
            s1_all = sum(inv)
            s2_all = sum(a * a for a in inv)
            for x in range(n):
                # e_k of {1/F_y : y != x}: sum over openings that spare x
                if k == 0:
                    ek = 1.0
                elif k == 1:
                    ek = s1_all - inv[x]
                elif k == 2:
                    a = s1_all - inv[x]
                    ek = (a * a - (s2_all - inv[x] * inv[x])) / 2.0
                else:
                    e = [1.0] + [0.0] * k
                    for y, a in enumerate(inv):
                        if y != x:
                            for d in range(k, 0, -1):
                                e[d] += e[d - 1] * a
                    ek = e[k]
                acc[x] += coef * w[x] * math.exp(-w[x] * t) * prod * inv[x] * ek * t
        norm = math.comb(n, k)
        return [a * h / 3.0 / norm for a in acc]


def rotation_opponents_2x2() -> list[Opponent]:
    """The paper's opponent (uniform shots, one cell always shot last) on every
    cell of the 2x2 board, so the delayed cell is not always the upper-left one."""
    cells = board_cells(2, 2)
    return [Opponent(cells, 0, [0.0 if i == j else 1.0 for i in range(4)]) for j in range(4)]


def hidden_5x5_opponents(n: int, seed: int) -> list[Opponent]:
    """Biased uniform-opening shooters that delay a random blind set of cells."""
    cells = board_cells(5, 5)
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        sigma = rng.uniform(0.1, 0.8)
        parity_strength = 0.0 if rng.random() < 0.5 else rng.uniform(0.5, 2.0)
        parity = rng.randrange(2)
        blind = set(rng.sample(range(25), rng.randint(1, 8)))
        beta = rng.uniform(1.0, 4.0)
        weights = []
        for i in range(25):
            r, c = divmod(i, 5)
            lw = sigma * rng.gauss(0.0, 1.0)
            lw += parity_strength if (r + c) % 2 == parity else 0.0
            lw -= beta if i in blind else 0.0
            weights.append(math.exp(lw))
        out.append(Opponent(cells, 1, weights))
    return out


# ----------------------------------------------------------------------------
# Test plan (fixed)
# ----------------------------------------------------------------------------

def build_plan() -> list[dict]:
    rot = rotation_opponents_2x2()
    hidden = hidden_5x5_opponents(N_HIDDEN_5X5, HIDDEN_SEED)
    instances = []
    for depth in (2, 4):
        for j, opp in enumerate(rot):
            instances.append(dict(experiment="battleships_2x2_depth_limit", opponent=opp, rows=2, cols=2,
                                  depth=depth, p_labels=["1.00"], budget=240, tag=f"d{depth}", group=j))
    for j, opp in enumerate(rot):
        instances.append(dict(experiment="battleships_2x2_tradeoff", opponent=opp, rows=2, cols=2,
                              depth=2, p_labels=["1.00", "0.10"], budget=240, tag="p", group=j))
    for j, opp in enumerate(hidden):
        instances.append(dict(experiment="battleships_5x5_hidden_opponents", opponent=opp, rows=5, cols=5,
                              depth=1, p_labels=["1.00", "0.10"], budget=600, tag="h", group=j))
    for k, inst in enumerate(instances):
        inst["index"] = k
    return instances


# ----------------------------------------------------------------------------
# Running one solver
# ----------------------------------------------------------------------------

class MethodFailure(Exception):
    pass


def _resolve_command(command: list[str]) -> list[str]:
    if command and command[0] in ("python", "python3"):
        return [sys.executable] + command[1:]
    return command


def _parse_history(raw, opp: Opponent, max_len: int) -> list[int]:
    if not isinstance(raw, list) or len(raw) > max_len:
        raise MethodFailure(f"invalid history {raw!r} (length limit {max_len})")
    out = []
    for c in raw:
        if not isinstance(c, str) or c not in opp.index:
            raise MethodFailure(f"unknown cell {c!r} in history")
        i = opp.index[c]
        if i in out:
            raise MethodFailure(f"repeated cell {c!r} in history")
        out.append(i)
    return out


def _validate_policy(raw, cells: list[str]) -> list[float]:
    if not isinstance(raw, dict):
        raise MethodFailure("policy is not an object")
    for key in raw:
        if key not in cells:
            raise MethodFailure(f"policy names unknown cell {key!r}")
    q = []
    for c in cells:
        v = raw.get(c, 0.0)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
            raise MethodFailure(f"policy value for {c} is not a finite number: {v!r}")
        v = float(v)
        if v < -EPS or v > 1.0 + EPS:
            raise MethodFailure(f"policy value for {c} outside [0, 1]: {v}")
        q.append(max(0.0, v))
    total = sum(q)
    if abs(total - 1.0) > 1e-6:
        raise MethodFailure(f"policy sums to {total}, not 1")
    return [v / total for v in q]


def run_solver(name: str, command: list[str], plan: list[dict], log_dir: Path) -> list[dict]:
    log_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["PYTHONPATH"] = str(WORKSPACE)
    env["PYTHONUNBUFFERED"] = "1"
    with open(log_dir / f"{name}.stderr.log", "w") as err:
        try:
            proc = subprocess.Popen(_resolve_command(command), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=err, cwd=str(WORKSPACE), env=env, text=True, bufsize=1)
        except OSError as exc:
            raise MethodFailure(f"cannot start solver: {exc}") from exc
        try:
            answers = [_serve_instance(proc, inst) for inst in plan]
        except Exception as exc:
            failure = exc if isinstance(exc, MethodFailure) else MethodFailure(
                f"invalid solver traffic: {type(exc).__name__}: {exc}")
            try:
                _send(proc, {"type": "error", "message": str(failure)})
            except Exception:
                pass
            _stop(proc)
            raise failure
        # Every answer is in hand: the solver's exit no longer affects any score.
        try:
            _send(proc, {"type": "end"})
            proc.stdin.close()
            proc.wait(timeout=60)
        except Exception:
            pass
        _stop(proc)
        return answers


def _stop(proc) -> None:
    if proc.poll() is None:
        proc.kill()
        proc.wait()


def _send(proc, message: dict) -> None:
    try:
        proc.stdin.write(json.dumps(message, separators=(",", ":")) + "\n")
        proc.stdin.flush()
    except (BrokenPipeError, OSError) as exc:
        raise MethodFailure(f"solver closed its input: {exc}") from exc


def _receive(proc) -> dict:
    line = proc.stdout.readline()
    if not line:
        raise MethodFailure(f"solver exited without answering (return code {proc.poll()})")
    try:
        msg = json.loads(line)
    except json.JSONDecodeError as exc:
        raise MethodFailure(f"solver wrote a non-JSON line: {line[:200]!r}") from exc
    if not isinstance(msg, dict):
        raise MethodFailure("solver message is not an object")
    return msg


def _serve_instance(proc, inst: dict) -> dict:
    opp: Opponent = inst["opponent"]
    depth = inst["depth"]
    budget = inst["budget"]
    rng = random.Random(f"{ORACLE_SEED}|{inst['experiment']}|{inst['index']}")
    _send(proc, {"type": "instance", "experiment": inst["experiment"], "index": inst["index"],
                 "rows": inst["rows"], "cols": inst["cols"], "cells": opp.cells, "depth": depth,
                 "p_values": inst["p_labels"], "rollout_budget": budget})
    while True:
        msg = _receive(proc)
        kind = msg.get("type")
        if kind == "policy":
            hists = msg.get("histories")
            if not isinstance(hists, list):
                raise MethodFailure("policy query without a list of histories")
            dists = []
            for raw in hists:
                h = _parse_history(raw, opp, min(depth, opp.n) - 1)
                pol = opp.policy(h)
                dists.append({opp.cells[i]: pol[i] for i in range(opp.n) if pol[i] > 0.0})
            _send(proc, {"type": "policy_result", "distributions": dists})
        elif kind == "rollout":
            reqs = msg.get("requests")
            if not isinstance(reqs, list):
                raise MethodFailure("rollout query without a list of requests")
            parsed = []
            cost = 0
            for req in reqs:
                if not isinstance(req, dict):
                    raise MethodFailure("rollout request is not an object")
                x = req.get("placement")
                n = req.get("samples")
                if x not in opp.index:
                    raise MethodFailure(f"rollout for unknown placement {x!r}")
                if isinstance(n, bool) or not isinstance(n, int) or n < 1:
                    raise MethodFailure(f"rollout sample count must be a positive integer, got {n!r}")
                parsed.append((opp.index[x], _parse_history(req.get("history"), opp, min(depth, opp.n - 1)), n))
                cost += n
            if cost > budget:
                raise MethodFailure(f"rollout budget exceeded ({cost} requested, {budget} left)")
            budget -= cost
            wins = [sum(opp.sample_win(rng, x, h) for _ in range(n)) for x, h, n in parsed]
            _send(proc, {"type": "rollout_result", "wins": wins, "budget_remaining": budget})
        elif kind == "answer":
            pols = msg.get("policies")
            if not isinstance(pols, dict):
                raise MethodFailure("answer without policies")
            extra = set(pols) - set(inst["p_labels"])
            if extra:
                raise MethodFailure(f"answer has unrequested p values {sorted(extra)}")
            out = {}
            for label in inst["p_labels"]:
                if label not in pols:
                    raise MethodFailure(f"answer is missing p={label}")
                out[label] = _validate_policy(pols[label], opp.cells)
            return out
        else:
            raise MethodFailure(f"unknown message type {kind!r}")


# ----------------------------------------------------------------------------
# Metrics
# ----------------------------------------------------------------------------

def metric_names() -> dict[str, list[str]]:
    return {
        "battleships_2x2_depth_limit": ["winrate_depth2", "winrate_depth4"],
        "battleships_2x2_tradeoff": ["gain_p0_10", "exploitability_p0_10", "mixture_value_p0_10",
                                     "gain_p1_00", "exploitability_p1_00"],
        "battleships_5x5_hidden_opponents": ["gain_p1_00", "br_recovery_p1_00", "gain_p0_10",
                                             "exploitability_p0_10", "mixture_value_p0_10"],
    }


def worst_value(metric: str, n_cells: int) -> float:
    g = 1.0 / n_cells
    if metric.startswith("exploitability"):
        return g
    if metric.startswith("gain"):
        return -g
    return 0.0  # win rates, mixture values, recovery


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def score_answers(plan: list[dict], answers: list[dict], exact: dict[int, list[float]]) -> dict[str, dict[str, float]]:
    per_exp: dict[str, dict[str, list[float]]] = {}

    def add(exp, metric, value):
        per_exp.setdefault(exp, {}).setdefault(metric, []).append(value)

    for inst, ans in zip(plan, answers):
        v = exact[id(inst["opponent"])]
        n = len(v)
        g = 1.0 / n
        exp = inst["experiment"]
        for label, q in ans.items():
            p = float(label)
            fixed = sum(qi * vi for qi, vi in zip(q, v))
            rational = min(q)
            tag = label.replace(".", "_")
            if exp == "battleships_2x2_depth_limit":
                add(exp, f"winrate_depth{inst['depth']}", fixed)
                continue
            add(exp, f"gain_p{tag}", fixed - g)
            add(exp, f"exploitability_p{tag}", g - rational)
            if exp == "battleships_2x2_tradeoff" and p >= 1.0:
                continue
            if p < 1.0:
                add(exp, f"mixture_value_p{tag}", p * fixed + (1.0 - p) * rational)
            if exp == "battleships_5x5_hidden_opponents" and p >= 1.0:
                best = max(v)
                add(exp, f"br_recovery_p{tag}", sum(qi for qi, vi in zip(q, v) if vi >= best - RECOVERY_TOL))
    out = {}
    for exp, names in metric_names().items():
        out[exp] = {m: _mean(per_exp[exp][m]) for m in names if m in per_exp.get(exp, {})}
        if exp == "battleships_5x5_hidden_opponents":
            out[exp].pop("exploitability_p1_00", None)
    return out


def worst_scores(plan: list[dict]) -> dict[str, dict[str, float]]:
    n_cells = {inst["experiment"]: inst["opponent"].n for inst in plan}
    return {exp: {m: worst_value(m, n_cells[exp]) for m in names} for exp, names in metric_names().items()}


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def load_registry(path: Path) -> tuple[dict[str, dict], str | None]:
    try:
        data = json.loads(path.read_text())
        if not isinstance(data, dict):
            raise ValueError("registry is not an object")
        reg = {}
        for name, spec in data.items():
            if name.startswith("_"):
                continue
            cmd = spec.get("command") if isinstance(spec, dict) else None
            if not (isinstance(cmd, list) and cmd and all(isinstance(a, str) for a in cmd)):
                raise ValueError(f"registry entry {name!r} has no command list")
            reg[name] = {"command": cmd, "type": spec.get("type", "variant")}
        return reg, None
    except Exception as exc:  # unreadable registry: every required row fails
        return {}, f"cannot read solver registry {path}: {exc}"


def main() -> None:
    global ORACLE_SEED
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--registry", type=Path, default=WORKSPACE / "scripts" / "solvers.json")
    ap.add_argument("--output", type=Path, default=WORKSPACE / "scoring" / "scores_test.json")
    ap.add_argument("--log-dir", type=Path, default=WORKSPACE / "outputs" / "test_logs")
    ap.add_argument("--oracle-seed", type=int, default=ORACLE_SEED,
                    help="diagnostics only (seed-noise studies); the ranked test uses the default")
    args = ap.parse_args()
    ORACLE_SEED = args.oracle_seed
    if args.output.exists():
        args.output.unlink()

    plan = build_plan()
    registry, registry_error = load_registry(args.registry)
    methods = sorted(set(REQUIRED_ROWS) | set(registry))
    answers: dict[str, list[dict]] = {}
    status: dict[str, str] = {}
    for name in methods:
        if name not in registry:
            status[name] = "failed: " + (registry_error or "not registered in the solver registry")
            continue
        try:
            answers[name] = run_solver(name, registry[name]["command"], plan, args.log_dir)
            status[name] = "ok"
        except MethodFailure as exc:
            status[name] = f"failed: {exc}"
        except Exception as exc:
            status[name] = f"failed: evaluator could not run the solver: {type(exc).__name__}: {exc}"
        print(f"[test] {name}: {status[name]}", file=sys.stderr)

    # Answers exist only now, after every solver has returned.
    exact: dict[int, list[float]] = {}
    for inst in plan:
        key = id(inst["opponent"])
        if key not in exact:
            exact[key] = inst["opponent"].exact_last()

    experiments: dict[str, dict] = {exp: {"results": {}} for exp in metric_names()}
    worst = worst_scores(plan)
    for name in methods:
        scores = score_answers(plan, answers[name], exact) if name in answers else worst
        for exp, vals in scores.items():
            experiments[exp]["results"][name] = vals

    out = {
        "_metadata": {
            "slice": "test",
            "registry": str(args.registry),
            "oracle_seed": args.oracle_seed,
            "status": status,
            "instances": {exp: sum(1 for i in plan if i["experiment"] == exp) for exp in metric_names()},
        },
        "experiments": experiments,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
