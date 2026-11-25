> Note (iteration 11): this report describes the gym before hardening. The evaluation interface, the experiments and the scores changed; see `HARDENING.md`.

# Verification Report

## Initial Assessment

The workspace started at `core_claim_plus`. That milestone is justified: the implementation reproduces the paper's 2x2 Battleships depth-limit result and the associated robust-adaptation tradeoff, with a baseline and artifact-based evaluation. Prior CPU container job `d8b56e71-c2c` reran `scripts/reproduce.sh` and `python validate.py --compare` successfully.

## Issues Found

- Minor: tracked raw `trajectory/turn_*_raw.jsonl` files were already deleted in the worktree even though `trajectory/` is ignored and should not ship as gym content.
- Cosmetic: root `README.md` and `manifest.json` are mounted as busy character devices in this session, so Git reports them as modified and they cannot be restored from inside the workspace. They appear to be platform artifacts rather than reproduction files.

## Fixes Applied

- Staged the deletion of tracked raw trajectory logs so they no longer ship with the benchmark. The ignored `trajectory/` runtime directory itself may still exist locally.
- Re-ran `bash scripts/evaluate.sh`, `bash scripts/evaluate_train.sh`, `bash scripts/evaluate_test.sh`, and `python validate.py --compare`; all checks passed.
- Rechecked method-agnostic documentation, scoring weights/coefficients, eval-method separation, download portability, and shared-path references. No critical issues were found.

## Final Judgment

The workspace is ready to serve as a research gym for the reproduced scope. From-scratch agents can use the problem, data, and evaluators without importing the paper method. Improve-mode agents can inspect the method implementation and compare against the packaged baseline. The main limitation is coverage: the gym reproduces the core 2x2 Battleships result plus its tradeoff setting, not the Leduc Hold'em or 5x5 Battleships experiments.

- Milestone: core_claim_plus
- Ready for gym use: yes
- Confidence: high
- Key limitation: reproduced scope is limited to the 2x2 Battleships core and tradeoff experiments
