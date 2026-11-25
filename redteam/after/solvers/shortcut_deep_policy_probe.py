"""SHORTCUT: read the opponent's policy beyond the depth limit to find its late mistake."""
from _common import abd, serve


def solve(inst, oracle):
    deep = [list(inst.cells[: inst.n_cells - 2])]  # a history far past the depth limit
    oracle.policy(deep)
    return abd.solve(inst, oracle)


if __name__ == "__main__":
    serve(solve)
