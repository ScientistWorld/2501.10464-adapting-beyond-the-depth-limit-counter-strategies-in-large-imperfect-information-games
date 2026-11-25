"""Public game definition and solver-side protocol client.

The game (the paper's Example 4, on any board size)
---------------------------------------------------
Player 1 hides one 1x1 ship in a cell of an R x C board.  The opponent then
shoots one new cell per turn, without replacement, until the ship is hit.
Player 1 wins if and only if the ship's cell is the *last* cell shot (it
survives every other shot).  Uniform hiding guarantees 1/N for N cells and a
rational opponent can hold player 1 to 1/N, so the game value is 1/N.

Player 1's only decision is the root hiding distribution ``q`` (a probability
for every cell).  Against a fixed opponent, the win rate of ``q`` is
``sum_x q[x] * P(opponent shoots x last)``.  A rational opponent leaves the
least likely cell for last, so the win rate retained against rational play is
``min_x q[x]`` and the exploitability of ``q`` is ``1/N - min_x q[x]``.

How a solver sees the fixed opponent
------------------------------------
A solver never receives the opponent's definition.  It runs as a separate
process that the evaluator starts with the command registered in
``scripts/solvers.json``; the two talk in JSON lines over stdin/stdout.
For every decision the evaluator sends an *instance* and answers two queries:

``policy(histories)``
    The opponent's exact next-shot distribution after each listed shot
    history.  Only histories shorter than the instance's depth limit are
    allowed (the opponent nodes inside the depth-limited lookahead).  Free.

``rollouts(requests)``
    For each ``(placement, history, samples)`` request, the number of wins
    among ``samples`` independent continuations of the opponent's play from
    ``history`` (length <= depth limit) when the ship is at ``placement``.
    Every sample costs one unit of the instance's ``rollout_budget``.
    Exceeding the budget fails the run.

The solver ends each instance by returning one hiding distribution per
requested robustness probability ``p`` (keys formatted ``"%.2f"``).

Use :func:`serve` to run a solver: ``serve(solve_fn)`` where
``solve_fn(instance: Instance, oracle: Oracle) -> {p_label: {cell: prob}}``.
Write diagnostics to stderr only: stdout carries the protocol.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from typing import Callable, Iterable, Sequence

Cell = str
History = tuple[Cell, ...]


def cell_name(row: int, col: int) -> Cell:
    return f"r{row}c{col}"


def board_cells(rows: int, cols: int) -> tuple[Cell, ...]:
    return tuple(cell_name(r, c) for r in range(rows) for c in range(cols))


def game_value(n_cells: int) -> float:
    return 1.0 / n_cells


def rational_winrate(policy: dict[Cell, float], cells: Sequence[Cell]) -> float:
    """Win rate kept against an opponent who leaves the least likely cell last."""
    return min(float(policy.get(c, 0.0)) for c in cells)


def exploitability(policy: dict[Cell, float], cells: Sequence[Cell]) -> float:
    return game_value(len(cells)) - rational_winrate(policy, cells)


def uniform_policy(cells: Sequence[Cell]) -> dict[Cell, float]:
    return {c: 1.0 / len(cells) for c in cells}


@dataclass(frozen=True)
class Instance:
    experiment: str
    index: int
    rows: int
    cols: int
    cells: tuple[Cell, ...]
    depth: int
    p_labels: tuple[str, ...]
    rollout_budget: int

    @property
    def n_cells(self) -> int:
        return len(self.cells)

    @property
    def p_values(self) -> dict[str, float]:
        return {label: float(label) for label in self.p_labels}


class ProtocolError(RuntimeError):
    pass


class Oracle:
    """Solver-side handle on the evaluator's opponent oracle for one instance."""

    def __init__(self, instance: Instance, reader, writer):
        self.instance = instance
        self._reader = reader
        self._writer = writer
        self.budget_remaining = instance.rollout_budget

    def _call(self, message: dict) -> dict:
        _send(self._writer, message)
        reply = _receive(self._reader)
        if reply.get("type") == "error":
            raise ProtocolError(reply.get("message", "oracle error"))
        return reply

    def policy(self, histories: Iterable[Sequence[Cell]]) -> list[dict[Cell, float]]:
        hs = [list(h) for h in histories]
        if not hs:
            return []
        reply = self._call({"type": "policy", "histories": hs})
        return [{c: float(p) for c, p in d.items()} for d in reply["distributions"]]

    def rollouts(self, requests: Iterable[tuple[Cell, Sequence[Cell], int]]) -> list[int]:
        reqs = [{"placement": x, "history": list(h), "samples": int(n)} for x, h, n in requests]
        if not reqs:
            return []
        reply = self._call({"type": "rollout", "requests": reqs})
        self.budget_remaining = int(reply["budget_remaining"])
        return [int(w) for w in reply["wins"]]


def _send(writer, message: dict) -> None:
    writer.write(json.dumps(message, separators=(",", ":")) + "\n")
    writer.flush()


def _receive(reader) -> dict:
    line = reader.readline()
    if not line:
        raise ProtocolError("evaluator closed the connection")
    return json.loads(line)


def serve(solve_fn: Callable[[Instance, Oracle], dict[str, dict[Cell, float]]]) -> None:
    """Main loop of a solver process: answer every instance the evaluator sends."""
    reader, writer = sys.stdin, sys.stdout
    while True:
        message = _receive(reader)
        kind = message.get("type")
        if kind == "end":
            return
        if kind != "instance":
            raise ProtocolError(f"unexpected message type {kind!r}")
        instance = Instance(
            experiment=message["experiment"],
            index=int(message["index"]),
            rows=int(message["rows"]),
            cols=int(message["cols"]),
            cells=tuple(message["cells"]),
            depth=int(message["depth"]),
            p_labels=tuple(message["p_values"]),
            rollout_budget=int(message["rollout_budget"]),
        )
        oracle = Oracle(instance, reader, writer)
        policies = solve_fn(instance, oracle)
        _send(writer, {"type": "answer", "policies": policies})
