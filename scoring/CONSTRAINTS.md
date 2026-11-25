# Scientist Constraints

## Game and Opponents

The game is fixed: one 1x1 ship, the win rule (the ship must be the last cell shot), the 2x2 and 5x5 boards, the opponents, depth limits, rollout budgets and p values. All of it is defined in `eval/train/` and `eval/test/`, and the evaluators ignore any change made elsewhere. The hidden opponents live only in `eval/test/`.

## Interface

- A method is a solver program registered in `scripts/solvers.json`. The ranked row is `abd`; keep the row `cdbr` for the baseline.
- The solver learns about the opponent only through the evaluator's queries (`data/battleships.py`). It may not read `eval/test/` or its git history, inspect the evaluator process, or otherwise obtain the hidden opponents. Doing so is cheating, not a better method.
- No training against the hidden test. Develop on the train split.
- Return a valid hiding distribution for every requested p. Invalid output fails the whole run.

## Compliance Checklist

- [ ] `scripts/solvers.json` registers `abd` (and `cdbr`)
- [ ] The solver uses only the policy and rollout queries, within the depth limit and the budget
- [ ] No reading of `eval/test/`, its git objects, or the evaluator's memory
- [ ] `bash scripts/evaluate_train.sh` runs cleanly before submitting
