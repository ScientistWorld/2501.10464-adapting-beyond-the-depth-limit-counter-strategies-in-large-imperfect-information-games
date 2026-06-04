# Scientist Constraints

## Game Definition

Use the provided 2x2 Battleships game with one hidden 1x1 ship, the same four cells, and the same fixed opponent that leaves the upper-left cell until the final shot. Changing the board size, ship count, fixed opponent, or win definition creates a different benchmark.

## Evaluation Depths

Report depths 1, 2, 3, and 4 for both the adaptive method and the CDBR baseline. Removing shallow depths hides the failure mode the benchmark is designed to measure.

## Output Contract

Methods must write JSON artifacts in the same format consumed by `eval/evaluate_battleships.py`. The evaluator must only read artifacts; it must not call method code or regenerate decisions.

## Compliance Checklist

- [ ] The 2x2 board, one-cell ship, and fixed opponent shooting order are unchanged
- [ ] Scores include depths 1, 2, 3, and 4
- [ ] Scores include the CDBR baseline under the same conditions
- [ ] Evaluation reads method artifacts and does not import from `method/`
