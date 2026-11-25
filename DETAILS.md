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

How can an online player in a large imperfect-information zero-sum game adapt to a known, sub-rational opponent while retaining protection against rational opponents? Online play has to look only a limited number of moves ahead, and the opponent's exploitable mistakes may only happen after that horizon. A useful method must still exploit those mistakes, and must do so with a limited amount of computation spent on the opponent model.

## The Game Used Here

The game is the paper's simplified Battleships. Player 1 hides one 1x1 ship on an R x C board. The opponent then shoots one new cell per turn until it hits the ship. Player 1 wins only if the ship's cell is the last cell shot. With N cells the game value is 1/N: uniform hiding guarantees it, and a rational opponent can hold player 1 to it. Player 1's decision is a probability distribution over cells for hiding the ship.

- **Fixed opponent.** A specific stochastic shooter that player 1 knows. It is sub-rational: it delays some cells, so a well-chosen hiding cell survives much more often than 1/N. The delayed cells are typically only revealed late in the game, beyond the lookahead horizon.
- **Rational opponent.** Knows player 1's hiding distribution and leaves the least likely cell for last. Player 1 then wins with probability equal to its smallest cell probability.
- **Robustness probability p.** Player 1 faces the fixed opponent with probability p and a rational opponent otherwise. At p = 1 the goal is pure exploitation. At smaller p, exploiting the fixed opponent must be weighed against what a rational opponent could take.

## How the Opponent Is Accessed

Player 1 never receives the opponent's definition. A solver is a separate program; for each decision it may ask:
1. the opponent's exact next-shot distribution after any shot history shorter than the depth limit (free), and
2. sampled outcomes. For a hiding cell and a shot history up to the depth limit, it learns whether the ship survived to the end in independent continuations of the opponent's play. Each sample costs one unit of a fixed per-decision budget.

This is the setting of depth-limited online play with an opponent model that is expensive to evaluate beyond the horizon. Larger games make exhaustive evaluation impossible; here the budget plays that role.

## Why It Matters

Depth-limited search is necessary in large games such as poker and Battleships. Assuming optimal play after the depth limit hides exploitable opponent behaviour. A good solution exploits a known opponent's late mistakes in real time, with little computation per decision, without becoming arbitrarily unsafe.

## Success Criteria

High win rate against fixed opponents whose mistakes lie beyond the depth limit, including opponents never seen during development. Reliable identification of the best response under a limited sample budget. When p < 1, the right balance between gain against the fixed opponent and exploitability by a rational one.

---

# Paper's Method

## Key Contribution

The paper proposes Adapting Beyond Depth-limit (ABD), an online robust-adaptation method for imperfect-information games. ABD is designed to exploit a known opponent's mistakes even when those mistakes occur beyond the current depth-limited search horizon.

## Approach

ABD combines restricted Nash response with depth-limited solving based on matrix-valued states. At the depth limit, each player selects from a portfolio of continuation strategies, and the leaf payoff is the utility matrix induced by the selected pair. In the fixed-opponent branch of the robust adaptation game, ABD replaces the opponent's continuation portfolio with the known opponent model, so future opponent mistakes remain visible to the search. In large games the opponent-specific leaf values are estimated by sampling `N_sample` continuations per leaf history.

For the p=1 best-response special case, the opponent is fixed throughout the game. The resulting game can be solved by a single backward-induction pass over the lookahead tree after computing opponent-specific leaf values.

## Reference Implementation in This Gym (`method/abd_battleships.py`)

1. Expand the fixed opponent's shots inside the depth limit with its exact policy (free `policy` queries).
2. At every depth-limit leaf, estimate the fixed-opponent continuation value with `N_sample = floor(budget / #leaves)` sampled continuations (`rollouts`). This is one sample per leaf on the 5x5 experiment (600 leaves, budget 600), the regime of the paper's Table 3 left column.
3. p = 1: backward induction gives each hiding cell's value; hide in the best one (exact ties split evenly).
4. p < 1: the robust game's rational branch is a matrix-valued state over the paper's 2x2 portfolio generalised to the board ("shoot cell c last, uniformly otherwise", one strategy per cell). The resulting matrix game is solved as a linear program, preferring the safer solution among optimal ones.

The baseline (`baseline/cdbr_battleships.py`, CDBR/CDRNR) uses the same lookahead but values the depth-limit leaves with rational continuation and solves the depth-limited game with CFR+.

## Main Claims

- Primary: ABD can exploit mistakes that occur beyond the depth limit, where prior depth-limited response methods fail.
- Robustness: varying the adaptation probability trades off gain against exploitability and recovers restricted Nash response behavior when the portfolio is sufficient.
- Practicality: matrix-valued states require evaluating a finite strategy portfolio rather than repeatedly querying an optimal value function over arbitrary reach distributions; sampled leaf values recover the best response more reliably as samples grow (Table 3).

---

# Evaluation

## How a Method Is Run

A method is a solver program registered in `scripts/solvers.json` (row `abd` is the proposed method, row `cdbr` the baseline; more rows may be added). The evaluators start each solver from the workspace root. They send it one decision at a time and answer its opponent queries, using the JSON-lines protocol documented in `data/battleships.py` (use `data.battleships.serve`). For each decision the solver returns one hiding distribution per requested p. The evaluators compute every number themselves from these distributions and from the opponent's exact behaviour. Nothing else a solver reports is used.

A run fails if the solver crashes, breaks the protocol, asks for a history beyond the depth limit, exceeds the rollout budget, or returns an impossible distribution (non-finite, negative, not summing to 1, unknown cell, missing p). A failed run gets the worst value of every metric in every experiment.

## Metrics

- **Win rate** (2x2 depth experiment): probability that the hiding distribution survives the fixed opponent. Higher is better.
- **Gain**: win rate against the fixed opponent minus the game value 1/N. Higher is better.
- **Exploitability**: 1/N minus the win rate kept against a rational opponent, which equals the distribution's smallest cell probability. Lower is better.
- **Mixture value** at p: p x (win rate vs fixed) + (1 - p) x (win rate vs rational), the robust-adaptation objective. Higher is better.
- **Best-response recovery**: probability mass on cells within 0.01 of the best achievable win rate against the fixed opponent. Higher is better.

## Experiments

| Experiment | Setting | Train split (`scripts/evaluate_train.sh`) | Hidden test (`scripts/evaluate_test.sh`) |
|---|---|---|---|
| `battleships_2x2_depth_limit` | 2x2 board; the opponent always leaves one cell for last (each of the 4 cells) | depths 1, 3 | depths 2, 4 |
| `battleships_2x2_tradeoff` | same opponents, depth 2 | p = 0.25, 0.50 | p = 0.10, 1.00 |
| `battleships_5x5_hidden_opponents` | 5x5 board, depth 1, 600 samples per decision | 200 public opponents | 400 opponents held only by the test |

`scripts/evaluate.sh` runs the full 2x2 table (depths 1-4, p in {0, 0.1, 0.25, 0.5, 1}) plus the public 5x5 opponents and writes `scoring/scores.json`. Only `scoring/scores_test.json` is ranked.

## Baselines and Targets

The paper's depth-limited baseline assumes rational play beyond the depth limit. In the paper's Table 1 it reaches win rates 0.25, 0.25, 1.00, 1.00 at depths 1-4, while the adaptive player reaches 1.00 at every depth. In the paper's trade-off figure the adaptive player follows the gain/exploitability frontier and the baseline never gains. On the 5x5 opponents the gym's reference recovers the best response in roughly four decisions out of five at 600 samples. More reliable use of the same budget scores higher; perfect recovery is 1.0.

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

### Iteration 11: claude-opus-5-5 (hardener)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 40m | **GPU**: 0.0h
- **Jobs**: 7 total (6 completed, 1 failed)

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

### [2026-11-25] - core_claim_plus
- Hardening: the ranked test now runs solver programs against opponents held only in `eval/test/` (2x2 Table 1 / Figure 5 on all four delayed-cell rotations, plus 400 hidden 5x5 opponents with a 600-sample budget per decision), recomputes every score and gives failed runs worst values.
- CPU job `63cac2a1-6d9`: ABD reproduces Table 1 and Figure 5. On the hidden 5x5 experiment ABD reaches gain 0.360 and recovery 0.763 (CDBR 0.0 / 0.043). A better sampling variant beats it on every seed, and every shortcut ranks below it. Details in `HARDENING.md`.

</details>


---

# Reproduction Milestones

**Current: core_claim_plus**
