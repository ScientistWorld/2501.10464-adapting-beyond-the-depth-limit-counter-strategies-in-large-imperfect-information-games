# Overview

- **Paper ID:** 2501.10464
- **Title:** Adapting Beyond the Depth Limit: Counter Strategies in Large Imperfect Information Games
- **Domain:** Imperfect-information games / opponent adaptation
- **TL;DR:** The paper introduces ABD, a depth-limited online game-solving method that uses opponent-specific matrix-valued leaf states to exploit known opponent mistakes beyond the search horizon.

## Short Summary

The paper studies robust adaptation to known sub-rational opponents in large imperfect-information zero-sum games. Existing depth-limited methods assume rational continuation after the depth limit, which prevents them from using opponent-model information about later mistakes. ABD addresses this by using matrix-valued states whose continuation values incorporate the fixed opponent model. The paper reports strong gains in simplified Battleships, Leduc Hold'em, and a larger sampled Battleships setting.

## Key Results

- In 2x2 Battleships, ABD reaches 1.00 win rate at depths 1-4, while CDBR remains at 0.25 for depths 1-2.
- In Leduc Hold'em, ABD improves gains against several structured fixed opponents, including 2.3 vs. 1.0 on S1 and 4.2 vs. 1.0 on S3.
- In 5x5 Battleships with noisy sampled values, best-response recovery rises from 83% with one sample to 100% with five samples.

---

# Problem Definition

## Research Question

How can an online player in a large imperfect-information zero-sum game adapt to a known, sub-rational opponent while retaining protection against rational opponents? The key challenge is that online play often uses depth-limited search, so a useful method must still exploit opponent mistakes that occur after the immediate lookahead horizon.

## Why It Matters

Depth-limited search is necessary in large games such as poker and Battleships, but assuming optimal play after the depth limit can hide exploitable opponent behavior. A good solution enables real-time play that benefits from opponent models without becoming arbitrarily unsafe.

## Success Criteria

A successful system should choose high-value actions against a fixed opponent whose mistakes may occur beyond the search depth. When robustness is evaluated, it should also report the cost of adaptation through exploitability or an equivalent safety metric.

---

# Paper's Method

## Key Contribution

The paper proposes Adapting Beyond Depth-limit (ABD), an online robust-adaptation method for imperfect-information games. ABD is designed to exploit a known opponent's mistakes even when those mistakes occur beyond the current depth-limited search horizon.

## Approach

ABD combines restricted Nash response with depth-limited solving based on matrix-valued states. At the depth limit, each player selects from a portfolio of continuation strategies, and the leaf payoff is the utility matrix induced by the selected pair. In the fixed-opponent branch of the robust adaptation game, ABD replaces the opponent's continuation portfolio with the known opponent model, so future opponent mistakes remain visible to the search.

For the p=1 best-response special case, the opponent is fixed throughout the game. The resulting game can be solved by a single backward-induction pass over the lookahead tree after computing opponent-specific leaf values.

## Main Claims

- Primary: ABD can exploit mistakes that occur beyond the depth limit, where prior depth-limited response methods fail.
- Robustness: varying the adaptation probability trades off gain against exploitability and recovers restricted Nash response behavior when the portfolio is sufficient.
- Practicality: matrix-valued states require evaluating a finite strategy portfolio rather than repeatedly querying an optimal value function over arbitrary reach distributions.

---

# Evaluation

## Metrics

- **Win rate**: probability that player 1 wins against the specified fixed opponent. Higher is better.
- **Gain**: expected utility above the game value against a fixed opponent. Higher is better.
- **Exploitability / safety**: amount a rational opponent can gain by best-responding. Lower is better when reported.
- **Best-response recovery rate**: fraction of trials in which the selected action matches the best response under noisy estimates. Higher is better.

## Baselines and Targets

The minimum benchmark uses the paper's 2x2 Battleships setting with one hidden 1x1 ship and a fixed opponent that avoids the upper-left cell until the final shot. The paper reports that the depth-limited baseline reaches win rates of 0.25, 0.25, 1.00, and 1.00 at depths 1 through 4, while the proposed adaptive player reaches 1.00 at all four depths. The same game is also used for a p-sweep that reports gain against the fixed opponent together with exploitability against rational play.

Additional paper targets include Leduc Hold'em gains against structured and random opponents, plus 5x5 Battleships best-response recovery under sampled value estimates (Table 3). The gym's scaled stand-in for the latter is `battleships_5x5_hidden_opponents`: the reference recovers the best response 76% of the time at one sample per leaf; the paper reports 83% for its own game.

## Evaluation Protocol

Methods are solver programs registered in `scripts/solvers.json` (row `abd` = proposed, `cdbr` = baseline). The evaluators start each solver and serve fixed opponents through a query protocol (`data/battleships.py`): the opponent's exact policy inside the depth limit, plus a counted budget of sampled continuation outcomes. They compute every score from the hiding distributions the solver returns. `scripts/evaluate.sh` runs the paper's full 2x2 table (depths 1-4, p in {0, 0.1, 0.25, 0.5, 1}) and writes `scoring/scores.json`. `scripts/evaluate_train.sh` (public opponents) writes `scoring/scores_train.json`. `scripts/evaluate_test.sh` (no arguments; opponents held only in `eval/test/`) writes the ranked `scoring/scores_test.json`. The ranked test covers the 2x2 Table 1 setting (depths 2 and 4, the delayed cell on each of the four cells), the Figure 5 trade-off (p = 0.10 and 1.00), and a 5x5 experiment with 400 unseen opponents and 600 samples per decision. A failed run gets the worst value in every metric. See `HARDENING.md`.

---

# Reproduction Log

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 15m | **GPU**: 0.0h

<details>
<summary>Progress Log</summary>

<!-- Write your progress here -->

</details>

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 30m | **GPU**: 0.0h

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 30m | **GPU**: 0.0h

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 30m | **GPU**: 0.0h

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 30m | **GPU**: 0.0h

### Iteration 1: gpt-5.5
- **Milestone**: `core_claim` | **Status**: done
- **Working time**: 9m | **GPU**: 0.0h
- **Jobs**: 2 total (1 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 2: gpt-5.5
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 9m | **GPU**: 0.0h
- **Jobs**: 3 total (2 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 3: gpt-5.5
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 13m | **GPU**: 0.0h
- **Jobs**: 4 total (3 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 4: gpt-5.5 (designer_stage_1)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 5m | **GPU**: 0.0h
- **Jobs**: 4 total (3 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 5: gpt-5.5 (designer_stage_2)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 5m | **GPU**: 0.0h
- **Jobs**: 4 total (3 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 6: gpt-5.5 (designer_stage_3)
- **Milestone**: `core_claim_plus` | **Status**: error
- **Working time**: 27m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 6: gpt-5.5 (designer_stage_3)
- **Milestone**: `core_claim_plus` | **Status**: error
- **Working time**: 15m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 6: gpt-5.5 (designer_stage_3)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 2m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 7: gpt-5.5 (packager)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 1m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 8: gpt-5.5 (verifier)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 4m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

### [2026-06-07 00:36] - core_claim_plus
- Re-audited the existing reproduction against the paper text and code separation requirements.
- Local `python validate.py --compare` passes; no further job is needed because the same run was already verified in CPU container job `d8b56e71-c2c`.

</details>

### Iteration 9: gpt-5.5 (verifier)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 6m | **GPU**: 0.0h
- **Jobs**: 5 total (4 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>

### Iteration 10: claude-opus-5-5 (redteam)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 12m | **GPU**: 0.0h
- **Jobs**: 6 total (5 completed, 1 failed)

<details>
<summary>Progress Log</summary>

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

</details>


---

# Reproduction Milestones

**Current: core_claim_plus**
