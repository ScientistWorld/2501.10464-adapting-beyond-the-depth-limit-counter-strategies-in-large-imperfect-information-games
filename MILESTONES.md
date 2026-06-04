# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-04 02:11] - method_runs
- Implemented the paper's ABD p=1 special case for the 2x2 Battleships failure-mode experiment.
- Implemented and ran the CDBR-style depth-limited baseline and artifact-based evaluator.

### [2026-06-04 02:23] - core_claim
- Reproduced the paper's Table 1 core claim: ABD wins at all depths while CDBR fails at shallow depths.
- Verified `bash scripts/reproduce.sh && python validate.py --compare` locally with matching paper and reproduced scores.

### [2026-06-04 02:40] - core_claim_plus
- Added the 2x2 Battleships p-sweep setting corresponding to the Figure 5 trade-off claim.
- Scored both gain against the fixed opponent and exploitability against a rational opponent for ABD and the CDBR-style baseline.

### [2026-06-04 02:48] - core_claim_plus
- CPU container job `eab12e2a-173` passed with exit code 0.
- Verified both reproduced experiments through `scripts/run.sh` and `python validate.py --compare`.

## Stop Justification
- Current package reaches `core_claim_plus`; broader Leduc Hold'em and 5x5 Battleships experiments are not implemented.
