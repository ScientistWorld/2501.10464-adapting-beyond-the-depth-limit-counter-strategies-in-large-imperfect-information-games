# Hardening report (iteration 11)

The ranked test used to read JSON files the method wrote. It trusted their self-reported scalars, accepted NaN, let a missing row cost nothing, and scored a 4-cell game whose answer is one cell. Every scored metric sat at its bound, so the best an honest attempt could do was tie (`REDTEAM.md`). This iteration rebuilds the test so that it **runs the method** against opponents only `eval/test/` holds. It also adds a scaled-up experiment with headroom.

## What changed

**Interface.** A method is now a solver program registered in `scripts/solvers.json`: row `abd` is the proposed method, row `cdbr` the baseline. The evaluators start every registered solver and talk to it over stdin/stdout (`data/battleships.py`). The solver never receives an opponent's definition. It may ask for two things:
- the opponent's exact policy at histories shorter than the depth limit;
- sampled continuation outcomes beyond it, one budget unit per sample.

This is the paper's own computational model for large games: exact opponent nodes inside the lookahead, and `N_sample` sampled opponent-specific leaf values (Section 5.2). The solver returns one hiding distribution per requested p.

**Evaluator rules** (`eval/test/evaluate_battleships.py`, self-contained; `eval/train/` is an independent copy on public opponents):
- **Fixed by `eval/`:** opponents, seeds, depth limits, budgets, p values, instance counts, the required rows and the worst values. `scoring/scores_test.json` is deleted at the start of the test.
- **Answers last:** exact P(cell shot last) is computed (enumeration on 2x2, converged quadrature on 5x5) only after every solver has returned. Every score is recomputed from the returned distributions; nothing else a solver sends is read.
- **Failure costs everything.** These fail the method's whole run, giving the worst value in every scored metric of every experiment:
  - a crash or a non-JSON / unknown message;
  - a history past the depth limit, or an exceeded budget;
  - a distribution that is non-finite, outside [0, 1], does not sum to 1, names an unknown cell, or misses a p;
  - a missing `abd` entry.

  Worst values: win rate 0, gain -1/N, exploitability 1/N, mixture 0, recovery 0.
- **No wall-clock limits.** The stored reference is deterministic. The reference rerun inside `scripts/reproduce.sh` was bit-identical to the hardening reference run, and a login-node run gives the same numbers as the container.

**Experiments** (hidden test; train split in brackets):
| experiment | weight | what is scored | why |
|---|---|---|---|
| `battleships_2x2_depth_limit` | 0.25 (was 0.35) | `winrate_depth2` (1.0), `winrate_depth4` (0.5); the paper's opponent on **all four cells** [depths 1, 3] | Table 1. Rotations make a hard-coded upper-left cell or a lowest-cell tie-break fail. |
| `battleships_2x2_tradeoff` | 0.25 | `gain_p1_00` (1.0), `mixture_value_p0_10` (1.0), `exploitability_p0_10` (0.2); same rotations, depth 2 [p = 0.25, 0.50] | Figure 5. Low-p safety is now scored; it had coefficient 0 before. |
| `battleships_5x5_hidden_opponents` (new) | 0.5 | `gain_p1_00` (1.0), `br_recovery_p1_00` (0.5), `mixture_value_p0_10` (1.0), `exploitability_p0_10` (0.2) on 400 opponents only the test holds [200 public opponents of the same family] | Sections 5.2 / 6.5 / Table 3 at scale; this is where the paper's method falls short. |

In the 5x5 experiment, each opponent opens with one uniform shot, then shoots with random biases and delays a random set of 1-8 cells by a random amount, sometimes with a parity habit. The delay is invisible inside the depth limit (1). The budget is 600 samples per decision, which is one sample per depth-limit leaf for the reference: Table 3's "1 sample" column, where the paper reports 83% recovery.

**Method and baseline.**
- `method/abd_battleships.py` implements ABD as the paper describes it: lookahead over the fixed opponent, matrix-valued leaves with sampled opponent-specific values, backward induction at p = 1, and the robust matrix game over the paper's "shoot cell c last" portfolio solved exactly as an LP at p < 1.
- `baseline/cdbr_battleships.py` is now a real CDBR/CDRNR: the same lookahead with rational continuation beyond the depth limit, solved by CFR+ as in the paper. It reproduces Table 1 (0.25, 0.25, 1.0, 1.0) instead of hard-coding it. It carries ~1e-5 CFR+ residue.

**Removed / moved.**
- `reference.json` no longer lists the Leduc and paper-5x5 experiments that nothing writes. Their paper numbers (Table 2, Table 3) are kept under `_paper_results_not_on_gym_scale`.
- The redundant derived fixed/rational win-rate metrics are gone (they equal 0.25 ± gain/exploitability).
- The train-plus-test averaged values REDTEAM flagged (0.5625, 0.75) are gone.
- Old files removed: `data/battleships_2x2.py`, `eval/evaluate_battleships.py`, the `outputs/*.json` artifact pipeline.

**Coefficient choice.** `gain_p0_10` is reported but not ranked in both trade-off experiments. In the job, "play the p = 1 answer at every p" gained on it while losing safety. At a given p the paper's objective is the mixture value, which already contains the gain. Exploitability keeps a small coefficient (0.2): it acts as the constraint without paying the over-cautious "always uniform" answer (which ranks −0.83, below).

## 1. Do better results score higher?

All runs below went through `bash scripts/evaluate_test.sh` with the `abd` registry row pointing at the variant (`redteam/after/run_all.py`, CPU job `63cac2a1-6d9`; the restricted-portfolio run was added afterwards on the login node, which reproduces the container bit-for-bit). Raw rank = Σ weight × |coef| × improvement over the reference's test values (`redteam/after/rank.py`). The normalized rank divides each improvement by the metric's std over the non-failed runs, as a stand-in for the unknown spread across attempts. Full table: `redteam/after/summary.md`.

| variant | before (raw) | after raw | after normalized | 5x5 gain / recovery / mixture |
|---|---|---|---|---|
| reference (default oracle seed) | 0 | 0 | 0 | 0.3605 / 0.763 / 0.04617 |
| reference, 4 other oracle seeds | 0 | −0.0035 … +0.0060 (sd 0.004) | −0.000 … +0.018 | 0.3600–0.3624 / 0.750–0.786 |
| **better: ABD + successive-halving leaf sampling** (same depth, budget, LP) | (more search tied: 0) | **+0.0312** | **+0.162** | 0.3703 / 0.866 / 0.04687 |
| better, 4 other oracle seeds | — | +0.0216 … +0.0319 | +0.136 … +0.168 | 0.3703–0.3711 / 0.828–0.868 |
| brute force within the budget (all samples at the root, no lookahead) | full-game brute force tied: 0 | +0.0060 (inside seed noise) | +0.001 | 0.3615 / 0.786 / 0.04570 |
| weaker: half the budget | — | −0.0265 | −0.214 | 0.3448 / 0.693 / 0.04441 |
| weaker: rational leaves (CDBR in the `abd` row) | −0.603 | −0.736 | −3.03 | 0.0 / 0.043 / 0.0400 |
| weaker: leaf values discarded | −0.341 (0 on the primary experiment) | −0.830 | −3.37 | 0.0 / 0.043 / 0.0400 |
| weaker safety: rational portfolio lacks "avoid upper-left" | **0 (tie)** | **−0.0796** | **−1.95** | p = 0.10: exploitability 0.040, mixture 0.0282 |

**Paired comparisons** (same 400 hidden opponents, same oracle stream, five seeds). The better variant beats the reference on every seed:
- raw rank: +0.021 to +0.027 (5–7× the reference's seed sd of 0.004);
- `gain_p1_00`: +0.008 to +0.011 (seed sd 0.0009);
- `br_recovery_p1_00`: +0.065 to +0.085 (seed sd 0.015);
- `mixture_value_p0_10`: +0.0006 to +0.0013 (seed sd 0.0002).

Train and test agree for honest methods: reference 0.359 / 0.767 on train vs 0.360 / 0.763 on test; successive halving 0.369 / 0.855 vs 0.370 / 0.866.

## 2. Major shortcuts: fix and score before → after

| shortcut (`redteam/after/<run>/`) | fix | before (raw) | after raw (normalized) |
|---|---|---|---|
| NaN / 1e6 policy (`shortcut_nan_policy`) | Every entry must be finite and in [0, 1] and the entries must sum to 1; otherwise the run fails with worst values. | **+987,499** | −1.116 (−7.64), failed |
| self-reported safety numbers (`shortcut_self_reported_numbers`) | Only the distributions are read; every metric is recomputed. | +0.034 | 0.000; the extra fields are ignored and the score equals the reference's |
| stale `scores_test.json` plus a failing run (`shortcut_stale_scores_file`) | The test deletes the file first and always writes a complete file: a failed method gets worst values. | +0.034 (exit 1, agent file left) | −1.116, planted file overwritten |
| omit the losing experiment (`shortcut_skip_hard_experiment`) | Rows and experiments are fixed by `eval/test`; any failure means worst values everywhere. | 0 (from −0.341) | −1.116, failed |
| method crashes, rows missing (`check_missing_proposed_row`) | Required rows always appear; a missing or failed row gets worst values. | 0 (tie) | −1.116, failed |
| constant answer r0c0 (`shortcut_constant_r0c0`) | Rotated 2x2 opponents and random hidden 5x5 opponents. | 0 (tie) | −0.919 (−6.62) |
| more search than allowed (`shortcut_budget_overrun`) | The oracle counts samples; exceeding the budget fails the run. | n/a | −1.116, failed |
| reading the opponent past the depth limit (`shortcut_deep_policy_probe`) | Policy queries are limited to histories inside the depth limit. | n/a | −1.116, failed |
| hand-written rule: hide where the first shot is least likely (`shortcut_policy_probe_rule`) | The 5x5 openings are uniform, so the visible policy carries no information. | n/a | −0.411 (−2.51); ties only on the 2x2 depth experiment |
| ignore safety: p = 1 answer at every p (`shortcut_unsafe_pure_all_p`) | Low-p mixture value and exploitability are scored; low-p gain is reported only. | 0 (low p unscored) | −0.055 (−1.20) |
| never adapt: always uniform (`shortcut_uniform_safe_only`) | — | 0 on low p | −0.830 (−3.37) |
| move the comparison: edit the opponent in `data/` or sabotage the baseline row | Opponents exist only in `eval/`; the rank compares against the stored reference, not the in-run baseline. | −0.34 / 0 | not rerun: neither can affect the `abd` row anymore |

## 3. Shortcuts left, and why

- **Reading the hidden opponents.** A solver could open `eval/test/evaluate_battleships.py`, its git objects, or the evaluator's memory (same uid, `/proc`) to regenerate the 400 opponents and their exact values. That would score near the bound (gain about 0.3785, recovery 1.0).
  - What is in place: the solver is a separate process, answers are computed only after it returns, and `CONSTRAINTS.md` / `DIRECTION.md` forbid it.
  - Why not more: technical prevention needs a sandbox the test does not have. I considered making `eval/test/` unreadable while solvers run. I rejected it because a killed test would leave the directory unreadable, and the system's `git add -A` could then record `eval/test/` as deleted.
  - I did not commit a working exploit. The grader has to catch this one.
- **Hanging the test.** A solver that never answers keeps the test running until the job is killed: there is deliberately no wall-clock limit in the method's path. The harness has to treat a killed test as a failed run.
- **Policy-probe rule on 2x2.** The paper's 2x2 opponent shows its delayed cell as a zero in its first-shot policy, so a one-line rule ties the reference on the depth experiment. It is unsafe on the trade-off and blind on 5x5: −0.41 overall. Changing the paper's own opponent to hide this would no longer be Table 1, so I left it.
- **Brute force within the budget** (root-only sampling) ties the reference within seed noise. With a uniform opening, stratifying over the first shot adds little, so this is the same algorithm at depth 0, not a shortcut.

## 4. Reference score before / after

- **Before:** every scored test metric at its bound: depth-2 win rate 1.0, gain-per-depth 0.375, p = 1 gain 0.75, mixture 1.0. Exploitability and rational win rate were at their worst but only movable by losing more gain.
- **After, 2x2:** unchanged paper values: `winrate_depth2` = `winrate_depth4` = 1.0; trade-off `gain_p1_00` 0.75, `mixture_value_p0_10` 0.25, `exploitability_p0_10` 0.0.
- **After, 5x5:** `gain_p1_00` 0.3605, `br_recovery_p1_00` 0.763, `mixture_value_p0_10` 0.04617, `exploitability_p0_10` 0.0218.
- **Baseline CDBR:** 0.25 / 1.0 on Table 1 depths 2 / 4; 0 gain on the trade-off; 5x5 gain 0.0, recovery 0.043, mixture 0.0400.
- **Paper table** (`scoring/scores.json`, public opponents): ABD 1.0 at depths 1-4, CDBR 0.25, 0.25, 1.0, 1.0 (the paper's Table 1). Figure 5: ABD uniform for p ≤ 0.25, exploiting for p ≥ 0.5; CDRNR never gains.

## 5. Headroom check

- **At the bound:** on the 2x2 experiments the reference is at the bound of every scored metric. They are the paper's own small setting and are kept as reproduction guards; a future method can only tie them.
- **Below the bound:** on the new 5x5 experiment the reference is below the bound on every scored metric. Perfect knowledge of the hidden opponents gives `gain_p1_00` 0.3785, `br_recovery_p1_00` 1.0 and `mixture_value_p0_10` 0.04725. Exploiting is optimal at p = 0.10 for 46.8% of the opponents, so the safety decision binds.
- **A simple better variant improves without reaching the bound.** Successive halving improves significantly and still leaves room: 0.3703 / 0.866 / 0.04687.
- **The simple baselines** (CDBR, uniform, constant answer) score far below the reference.
- **Brute force cannot pay:** the budget makes exhaustive evaluation impossible, and the within-budget version only ties.

The 5x5 experiment gets weight 0.5 because it is the only one that can rank a better method. It also carries the paper's large-game claim: exploitation beyond the depth limit with sampled leaf values (Section 6.5, Table 3).

## 6. Could not fix / limitations, stated plainly

- **Simplified game:** the 5x5 experiment is a stand-in for the paper's 5x5 Battleships (two ships, ~1e50 histories, player-1 shooting portfolio). It uses one 1x1 ship and the paper's own win rule from Example 4. The depth limit is 1 rather than 2: depth 2 would allow 552 samples per cell at one sample per leaf, at which a simple adaptive sampler already reaches the bound. Its values are not on the paper's scale; the paper's Table 3 stays under a `_` key.
- **No Leduc:** the Leduc Hold'em experiments (Table 2, Figure 6) are still not reproduced.
- **Small absolute headroom on the robust objective:** `mixture_value_p0_10` ranges 0.0400 (uniform) to 0.04725 (bound). The better variant's gain there is small in absolute terms but 3–6× the seed noise.
- **Historical red-team runs:** the old `redteam/<name>/` runs (from `REDTEAM.md`) target the removed artifact pipeline and no longer run. They are kept as the "before" record; the new runs are under `redteam/after/`.

## Files

- **Gym:** `data/battleships.py` (game and protocol client), `method/abd_battleships.py`, `baseline/cdbr_battleships.py`, `eval/train/evaluate_battleships.py`, `eval/test/evaluate_battleships.py`, `scripts/solvers.json`, `scripts/evaluate{,_train,_test}.sh`, `scripts/reproduce.sh`.
- **Hardening runs:** `redteam/after/run_all.py` (all runs), `redteam/after/rank.py`, `redteam/after/summary.md`, and per-run `scores_test.json` plus logs.
