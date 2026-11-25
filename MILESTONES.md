# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-04 02:23] - core_claim
- Implemented and verified the paper's 2x2 Battleships depth-limit experiment.
- ABD p=1 reaches 1.00 win rate at depths 1-4, while the CDBR-style baseline remains at 0.25 for depths 1-2.

### [2026-06-04 02:40] - core_claim_plus
- Added the 2x2 robust-adaptation p-sweep from Figure 5 with gain and exploitability metrics.
- Verified the expanded reproduction in compute job `eab12e2a-173` and locally with `python validate.py --compare`.

### [2026-06-04 02:35] - core_claim_plus
- Replaced the earlier closed-form ABD shortcut with explicit matrix-valued depth-limit leaves over the paper's four avoid-cell continuation strategies.
- Local `bash scripts/reproduce.sh && python validate.py --compare` passes; submitting a CPU test job to verify the corrected implementation inside the container.

### [2026-06-04 02:37] - core_claim_plus
- CPU container job `d8b56e71-c2c` passed with exit code 0.
- The job reran `scripts/reproduce.sh` and `python validate.py --compare`; reproduced 2x2 Battleships depth-limit and p-sweep scores match the packaged reference entries, and all structural validation checks passed.

### [2026-06-07 00:32] - core_claim_plus
- Re-audited the existing reproduction against the paper text, method implementation, artifact-based evaluator, and script entry points.
- Local `python -m py_compile`, `bash scripts/reproduce.sh`, and `python validate.py --compare` pass; no further job is needed because the same corrected implementation was already verified in CPU container job `d8b56e71-c2c`.

### [2026-06-07 00:36] - core_claim_plus
- Final verification confirmed problem/method separation, artifact-based scoring, train/test evaluator wiring, and no shared-path or download portability issues.
- `bash scripts/evaluate.sh`, `bash scripts/evaluate_train.sh`, `bash scripts/evaluate_test.sh`, and `python validate.py --compare` all pass.

### [2026-11-25] - core_claim_plus
- Hardening: the ranked test now runs solver programs against opponents held only in `eval/test/` (2x2 Table 1 / Figure 5 on all four delayed-cell rotations, plus 400 hidden 5x5 opponents with a 600-sample budget per decision), recomputes every score and gives failed runs worst values.
- CPU job `63cac2a1-6d9`: ABD reproduces Table 1 and Figure 5. On the hidden 5x5 experiment ABD reaches gain 0.360 and recovery 0.763 (CDBR 0.0 / 0.043). A better sampling variant beats it on every seed, and every shortcut ranks below it. Details in `HARDENING.md`.
