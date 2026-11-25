# Progress

## What Works

The gym reproduces the paper's 2x2 Battleships experiments (Table 1, Figure 5) and adds a scaled-up hidden-opponent experiment in the regime of the paper's large-game study (Sections 5.2 / 6.5, Table 3). Methods are solver programs (`scripts/solvers.json`). The evaluators run them against fixed opponents through a query protocol (`data/battleships.py`) and compute every score themselves.

- `method/abd_battleships.py`: ABD. Depth-limited lookahead over the fixed opponent, matrix-valued leaves with sampled opponent-specific values, backward induction at p = 1, and the robust matrix game over the paper's "shoot cell c last" portfolio solved as an LP at p < 1.
- `baseline/cdbr_battleships.py`: CDBR/CDRNR. The same lookahead with rational continuation beyond the depth limit, solved by CFR+.

## Results (hidden test, `scoring/scores_test.json`)

| Experiment | ABD | CDBR | Paper |
|---|---|---|---|
| 2x2 win rate, depth 2 / 4 (all four rotations) | 1.00 / 1.00 | 0.25 / 1.00 | ABD 1.00 / 1.00, CDBR 0.25 / 1.00 |
| 2x2 trade-off: gain at p = 1; mixture value and exploitability at p = 0.10 | 0.75; 0.25, 0.00 | 0.00; 0.25, 0.00 | ABD on the RNR frontier, CDRNR no gain |
| 5x5 hidden opponents: gain / best-response recovery at p = 1 | 0.360 / 0.763 | 0.000 / 0.043 | paper's own 5x5 game: 83% recovery at 1 sample |
| 5x5 at p = 0.10: mixture value / exploitability | 0.0462 / 0.0218 | 0.0400 / 0.0000 | — |

The paper table (`scoring/scores.json`) reproduces Table 1 at all four depths and the Figure 5 switch from safe to exploiting play between p = 0.25 and p = 0.5.

## Hardening (iteration 11)

See `HARDENING.md`. The test now runs the method on opponents only `eval/test/` holds, recomputes everything, and gives failed runs worst values. It has headroom on the 5x5 experiment: a better sampling variant beats the reference by 5–7× the seed noise, and the bound is still above it. All shortcuts from `REDTEAM.md` are closed or no longer pay.

## Remaining

Leduc Hold'em (Table 2, Figure 6) and the paper's two-ship 5x5 game are not reproduced.

## Issues

None open. CPU only, pure Python, no downloads. `bash scripts/run.sh` reproduces the reference end to end and runs `python validate.py --post-design`.
