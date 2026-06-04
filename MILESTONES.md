# Reproduction Milestones

**Current: core_claim**

## Progress Log

### [2026-06-04 00:00] - none
- Read the paper summary and identified ABD as a depth-limited robust-adaptation method using matrix-valued continuation states.
- Selected the paper's 2x2 Battleships Table 1 experiment as the minimum core-claim reproduction.

### [2026-06-04 00:00] - method_runs
- Implemented the 2x2 Battleships game, fixed opponent model, ABD p=1 special case, and CDBR-style baseline.
- Added scripts that run both methods and write artifacts for evaluator-based scoring.

### [2026-06-04 00:00] - core_claim
- Reproduced the Table 1 failure mode: CDBR scores 0.25 at shallow depths 1-2, while ABD scores 1.00 at all depths by using fixed-opponent continuation values beyond the depth limit.

### [2026-06-04 02:05] - core_claim
- Audited the inherited workspace after milestone reset.
- Confirmed `method/` implements the paper's actual ABD p=1 computation for the 2x2 Battleships core experiment rather than a learned surrogate.
- Reran `python validate.py --compare`; scoring and import-separation checks pass.

### [2026-06-04 02:08] - core_claim
- Investigated failed CPU smoke job `18987009-101`; the compute container could not import workspace-local `data` from scripts invoked by file path.
- Added explicit `PYTHONPATH=/home/user` setup to all runtime scripts and verified `env -i PATH="$PATH" HOME=/home/user bash /home/user/scripts/run.sh` passes.

### [2026-06-04 02:10] - core_claim
- Compute job `91ab0b7a-ab3` completed successfully in the container.
- The job reran `scripts/run.sh`, reproduced CDBR and ABD Table 1 scores, and passed `python validate.py --compare`.
