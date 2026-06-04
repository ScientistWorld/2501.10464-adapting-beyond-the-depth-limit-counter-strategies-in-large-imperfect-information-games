# Progress

## What Works

The workspace implements the paper's 2x2 Battleships experiment from Table 1. The method code uses ABD's p=1 special case from Section 5.3: the fixed opponent is used beyond the depth limit, opponent-specific portfolio leaf values are computed, and the best placement is selected by backward induction. A CDBR-style baseline uses opponent-agnostic rational continuation until the depth is large enough to expose the delayed shot.

The workspace also implements the 2x2 robust-adaptation p-sweep corresponding to Figure 5. For the same game, the exact restricted-response solution is computed for p values 0.00, 0.10, 0.25, 0.50, and 1.00, and both gain against the fixed opponent and exploitability against a rational opponent are reported.

## Results

`python validate.py --compare` compares the reproduced scores to the paper:

| Experiment | Method | Paper | Reproduced |
| --- | --- | --- | --- |
| 2x2 Battleships depths 1-4 | CDBR | 0.25, 0.25, 1.00, 1.00 | 0.25, 0.25, 1.00, 1.00 |
| 2x2 Battleships depths 1-4 | ABD p=1 | 1.00, 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00, 1.00 |
| 2x2 Battleships p=1 trade-off | CDBR | gain 0.00, exploitability 0.00 | gain 0.00, exploitability 0.00 |
| 2x2 Battleships p=1 trade-off | ABD | gain 0.75, exploitability 0.25 | gain 0.75, exploitability 0.25 |

Compute job `91ab0b7a-ab3` verified the Table 1 reproduction inside the container with exit code 0. Compute job `eab12e2a-173` verified the expanded Table 1 plus p-sweep reproduction inside the container with exit code 0.

## Remaining

Higher milestones would require implementing the Leduc Hold'em experiments from Figure 6/Table 2 or the sampled 5x5 Battleships experiment from Table 3. The current environment covers the core Table 1 result plus an additional 2x2 p-sweep setting.

## Issues

No external datasets or model weights are needed. The current experiment is small enough to run as a CPU job.

Audit note: the broader Leduc and 5x5 Battleships paper results are not implemented. The Figure 5 p-sweep is reproduced on the exact 2x2 game by reporting derived gain and exploitability metrics rather than digitizing plotted coordinates.

Job `18987009-101` failed before running the experiment because the compute container's clean environment did not include `/home/user` on `PYTHONPATH`, so `baseline/cdbr_battleships.py` could not import `data.battleships_2x2`. Runtime scripts now export `PYTHONPATH=/home/user` before invoking Python, and the same command passes under `env -i`.

Retry job `91ab0b7a-ab3` passed with the fixed scripts.

## Deviations from Paper

The reproduced 2x2 experiments use the same Battleships setting, fixed opponent, four-strategy portfolio, exact continuation values, and ABD special cases described in the paper. Broader Leduc and 5x5 Battleships experiments are documented in `scoring/reference.json` but are not claimed as reproduced in `scoring/scores.json`.
