# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-04 02:23] - core_claim
- Implemented and verified the paper's 2x2 Battleships depth-limit experiment.
- ABD p=1 reaches 1.00 win rate at depths 1-4, while the CDBR-style baseline remains at 0.25 for depths 1-2.

### [2026-06-04 02:40] - core_claim_plus
- Added the 2x2 robust-adaptation p-sweep from Figure 5 with gain and exploitability metrics.
- Verified the expanded reproduction in compute job `eab12e2a-173` and locally with `python validate.py --compare`.

### [2026-06-04 02:55] - core_claim_plus
- Replaced the earlier closed-form ABD shortcut with explicit matrix-valued depth-limit leaves over the paper's four avoid-cell continuation strategies.
- Local `bash scripts/reproduce.sh && python validate.py --compare` passes; submitting a CPU test job to verify the corrected implementation inside the container.
