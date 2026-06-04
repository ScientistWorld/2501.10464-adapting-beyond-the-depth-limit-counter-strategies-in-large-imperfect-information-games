# Progress

## What Works

The workspace implements the paper's 2x2 Battleships experiment from Table 1. The method code uses ABD's p=1 special case from Section 5.3: the fixed opponent is used beyond the depth limit, opponent-specific portfolio leaf values are computed, and the best placement is selected by backward induction. A CDBR-style baseline uses opponent-agnostic rational continuation until the depth is large enough to expose the delayed shot.

## Results

`python validate.py --compare` compares the reproduced scores to the paper:

| Experiment | Method | Paper | Reproduced |
| --- | --- | --- | --- |
| 2x2 Battleships depths 1-4 | CDBR | 0.25, 0.25, 1.00, 1.00 | 0.25, 0.25, 1.00, 1.00 |
| 2x2 Battleships depths 1-4 | ABD p=1 | 1.00, 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00, 1.00 |

Compute job `91ab0b7a-ab3` verified the same scores inside the container with exit code 0.

## Remaining

Higher milestones would require implementing the robust p-sweep in Figure 5, Leduc Hold'em experiments from Figure 6/Table 2, or the sampled 5x5 Battleships experiment from Table 3. The current environment targets the minimum core claim only.

## Issues

No external datasets or model weights are needed. The current experiment is small enough to run as a CPU job.

Audit note: the broader Leduc and 5x5 Battleships paper results are not implemented. The Figure 5 p-sweep is qualitative in the converted paper and the plotted numeric coordinates are not reliable enough to add as reference targets without risking fabricated scoring. The current milestone therefore remains `core_claim`.

Job `18987009-101` failed before running the experiment because the compute container's clean environment did not include `/home/user` on `PYTHONPATH`, so `baseline/cdbr_battleships.py` could not import `data.battleships_2x2`. Runtime scripts now export `PYTHONPATH=/home/user` before invoking Python, and the same command passes under `env -i`.

Retry job `91ab0b7a-ab3` passed with the fixed scripts.

## Deviations from Paper

The reproduced core experiment uses the same 2x2 Battleships setting, fixed opponent, four-strategy portfolio, exact continuation values, and p=1 ABD special case described in the paper. Broader Leduc and 5x5 Battleships experiments are documented in `scoring/reference.json` but are not claimed as reproduced in `scoring/scores.json`.
