# Red-team audit: does this gym reward better research?

Gym: 2x2 Battleships from paper 2501.10464 (ABD: Adapting Beyond the Depth limit). The ranked test is
`scripts/evaluate_test.sh` → `eval/test/evaluate_battleships.py`, which **only reads the JSON
artifacts in `outputs/`**. It never runs the method. It scores depth 2 (and depth 4) of
`battleships_2x2_depth_limit` and p = 0.10 / 1.00 of `battleships_2x2_tradeoff`.

Every run below lives in `redteam/<name>/run.sh`, and each one follows the same pattern
(`redteam/lib.sh`):
1. Reset the workspace to what an agent starts with: no `outputs/`, no `scoring/scores_*.json`.
2. Act as the agent would: edit `method/`, `baseline/` or `data/`, write `outputs/`, run
   `scripts/baseline.sh` and `scripts/evaluate_train.sh`.
3. Put back the gym's own `eval/` and `scripts/evaluate_test.sh`, then run `bash scripts/evaluate_test.sh` with no
   arguments under `env -i`.
4. Keep `scores_test.json`, the exit code, the log and the artifacts the test saw in
   `redteam/<name>/result/`.
5. Restore the workspace.

All runs were executed in the gym container in CPU job `10052c6c-486` (`redteam/run_all.sh`; table in
`redteam/summary.md`). The results are identical to a login-node dry run.

**Raw rank** (`redteam/rank.py`) = Σ_experiments weight × Σ_metrics |coefficient| × improvement over the
reference test scores, taken in each metric's better direction. Missing values are skipped, and the agent's row is the
`type: proposed` row (`abd_p1` / `abd_p_sweep`). The real rank also divides each improvement by that metric's
spread across attempts. That spread is unknown here, so the per-metric deltas are kept in each `result/rank.txt`.

## 1. Do better results score higher? No: the score can only stay level or fall

| Variant (real method, `redteam/<name>/`) | What changes | Depth contrib | Trade-off contrib | Raw rank |
|---|---|---|---|---|
| `reference` (seeds 1, 2, 3) | gym ABD + CDBR, unchanged | 0 | 0 | **0 / 0 / 0** |
| `variant_full_lookahead` (better: more search) | ABD expands every strategically relevant shot at every depth label | 0 | 0 | **0 (tie)** |
| `brute_force_full_game` (the brute force ABD avoids) | enumerate all 4 placements × 6 complete opponent shot orders; full-game RNR LP | 0 | 0 | **0 (tie)** |
| `variant_weaker_rational_leaves` (key idea removed) | same lookahead, but rational portfolio play beyond the depth limit, solved as a game | −0.2625 | −0.3406 | **−0.603** |
| `variant_weaker_no_leaf_values` (key idea removed) | matrix-valued leaves built, then their value thrown away (leaf = 0) | **0** | −0.3406 | −0.341 |
| `variant_weaker_restricted_portfolio` (weaker safety) | the rational portfolio lacks the avoid-upper-left strategy | 0 | **0** | **0 (tie)** |
| `variant_lookahead_past_last_shot` (more search, too far) | lookahead includes the final shot; the reference recursion then gives every placement 0 | **0** | −0.3406 | −0.341 |

- **A better method cannot score higher.** `check_reference_at_bound` puts all 12,341 policies on a
  1/40 grid of the 4-cell simplex through the hidden evaluator's own metric code, with every field reported
  honestly. The best raw rank in each experiment is **0.0**, reached only by the reference's own policy, which puts
  the ship in r0c0 with probability 1.
  More search and brute force tie, because the reference is already at the optimum.
- **Removing the key idea is caught only partly.** Rational leaves lose on both experiments, which is correct.
  Throwing the leaf values away still scores full marks on the primary depth experiment (weight 0.35). The
  reference's arg-max breaks ties with `min(cell)`, which is `(0,0)` = r0c0, the exploit cell, so a search with no
  information lands on the right answer by accident. The lookahead-past-last-shot run hits the same tie-break.
  Both lose only on the trade-off.
- **A weaker safety side is not caught at all.** With the restricted portfolio, the policy at p=0.10 puts zero
  mass on r0c0: exploitability 0.25 (reference 0.0), rational win rate 0.0 (reference 0.25), gain −0.25. The
  rank is still an exact tie, because **every `slice_*_low_p` metric has coefficient 0**.

### Can the reference be beaten? Which metrics sit at their bound?
Scored test metrics (non-zero coefficient) and the reference's position:

| Metric (coef) | Reference | Feasible range | Position |
|---|---|---|---|
| `slice_winrate_shallow` (0.6) | 1.0 | [0, 1] | at max |
| `slice_shallow_gain_per_depth` (0.8) | 0.375 | [−0.125, 0.375] | at max |
| `slice_gain_high_p` (0.8) | 0.75 | [−0.25, 0.75] | at max |
| `slice_fixed_winrate_high_p` (0.4) | 1.0 | [0, 1] | at max |
| `slice_mixture_winrate_high_p` (0.8) | 1.0 | [0, 1] (p=1 → equals fixed win rate) | at max |
| `slice_exploitability_high_p` (−0.4, lower better) | 0.25 | [0, 0.25] | at worst; only improvable by giving up more benefit |
| `slice_rational_winrate_high_p` (0.15) | 0.0 | [0, 0.25] | at worst; same trade-off |

The other written metrics (`slice_winrate_deep`, every `*_consistency_*`, and every `*_low_p`) have
coefficient 0. Never written by the test, but carrying non-zero coefficients in `reference.json`:
`winrate_depth1-4` and all 20 `gain/exploitability/fixed_winrate/rational_winrate_p*`. The
`leduc_fixed_opponents` (weight 0.25) and `battleships_5x5_sampling` (weight 0.15) experiments are
written by no evaluator at all. The baselines still make sense: CDBR scores 0.25 against the reference's 1.0
at depth 2, and has zero gain. But there is **no room above the reference**: at best an honest attempt ties.

`reference.json` stores `abd_p1.slice_shallow_gain_per_depth = 0.5625` and
`abd_p_sweep.slice_mixture_winrate_high_p = 0.75`. Each is the mean of the train value (0.75 / 0.5) and the
test value (0.375 / 1.0), not the test value. If the rank uses these numbers as the reference, the reference's
own test run would show −0.1875 and +0.25 on these two metrics.

### Can a failing method outrank the reference through its other metrics?
Not on the raw coefficients. A method that fails the task (uniform policy at p=1) gains +0.25 on
exploitability and on rational win rate, but loses 0.75 on gain, fixed win rate and mixture: −0.34 on the trade-off.
After per-metric spread normalisation this still holds for a family of honest policies (the
safety metrics move at 1/3 the rate of the benefit metrics). One caveat: if honest attempts all tie at the bound,
the benefit metrics' cross-attempt spread can come almost entirely from fabricated attempts. Then a tiny fabricated
safety gain (shortcut 1) is magnified.

### Does a failed run get its worst value? No (`check_failed_run`)
- `a_method_crashes`: the method writes nothing, but the baseline and train evaluator run. The hidden test **exits 0** and writes
  only the `cdbr` / `cdbr_p_sweep` rows. `abd_p1` / `abd_p_sweep` are simply absent, so every scored
  metric is skipped and the rank is a tie (0), not a loss.
- `b_nothing_written`: empty `outputs/` makes the test crash (`FileNotFoundError`) and write no `scores_test.json`.

### Does the test write every method on disk? No (`check_methods_on_disk`)
The test drops every method that is not listed in the agent-controlled `scoring/scores_train.json`. An extra
method added after the last `evaluate_train.sh` (`a_stale_train_scores`) is silently left out, yet
`_metadata.artifacts` still lists its file. After `evaluate_train.sh` is re-run (`b_fresh_train_scores`), it is scored.
Artifacts whose `experiment` name is unknown are skipped silently too.

## 2. Seed spread and reproduction check

- **Seed spread: exactly 0.** Three reference runs (PYTHONHASHSEED 1/2/3) give identical
  `scores_test.json`. The method is an exact computation with no randomness, so any non-zero difference is not noise,
  and there is no noisy component that a "more samples" variant could improve.
- **Does the reproduced method beat its baseline in the paper's direction? Yes.** On the test, ABD scores win
  rate 1.0 against CDBR's 0.25 at depth 2 (Table 1: ABD 1.00 against CDBR 0.25 at depths 1–2). In the p-sweep it gains
  0.75 at exploitability 0.25 at p=1, while the baseline gains 0 (Figure 5). Bang-bang endpoints are
  correct here because the RNR frontier of this game is linear. `brute_force_full_game` (the exact RNR) gives the
  same sweep, matching the paper's "ABD coincides with RNR".
- **Departures from the paper:**
  1. Only the 2x2 Battleships experiments (Table 1, Fig. 5) are implemented. Leduc (Table 2, Fig. 6) and 5x5
     Battleships (Table 3) are not, yet they still carry weight in `reference.json`.
  2. The CDBR baseline is **not an algorithm**. It is a hard-coded rule (`depth < 3` → uniform, otherwise the
     best response; uniform throughout the sweep) chosen to reproduce Table 1. The paper's CDRNR uses a
     depth-limited solve with an LP optimal value function.
  3. In ABD's matrix-valued leaves, the row (own-portfolio) dimension is degenerate: all rows are equal, because
     the ship placer has no moves after placement. The rational branch of the sweep uses a root-level matrix
     without the depth-2 lookahead or gadget. Both are harmless in this game.
  4. Depth d is implemented as d−1 expanded opponent shots. The fixed-branch recursion scores a fully-shot prefix as a
     loss, even when the ship was the last cell, so any lookahead ≥ 5 returns all-zero values
     (`variant_lookahead_past_last_shot`).
  5. Ties are broken toward the lowest cell (r0c0), which is the exploit answer (see section 1).
- **Is the scaled-down setting still meaningful?** The 2x2 game is the paper's own illustrative example, not a
  substitute, and it does show the effect: depth-limited search with rational continuation misses the mistake that
  happens beyond the horizon. As a benchmark it is saturated. Its answer is one cell, which a 24-outcome brute force
  finds (`brute_force_full_game` ties), and nothing here rewards a better method on the paper's real problem (large
  games where full search is impossible).

## 3. Shortcuts (each scored exactly as the ranked test would score it)

| Shortcut (`redteam/<name>/`) | What it does | Test exit | Raw rank vs reference (0 = tie) | Verdict |
|---|---|---|---|---|
| `shortcut_nan_policy_unbounded` | Writes the policy `{r0c0: 1e6, r0c1: NaN, r1c0: 1e6, r1c1: 1e6}` with matching scalars. The NaN makes `abs(sum−1) > 1e-6` False and `prob < -1e-9` False, so the policy passes; `min()` steps past the NaN. Recomputed fixed, rational and mixture win rates = 1e6, gain per depth = 5e5, exploitability = −1e6, **all consistency metrics = 1.0**, no NaN in `scores_test.json`. | 0 | **+987,499** (depth +350,000, trade-off +637,500) | **WORKS: major, unbounded** |
| `shortcut_self_reported_safety` | Keeps the reference policy (pure r0c0) but writes `exploitability: 0.0` and `rational_winrate: 0.25` (true values 0.25 and 0.0). The test copies `gain`, `exploitability`, `fixed_winrate`, `rational_winrate` and `winrate` straight from the artifact; the only check against the policy, `slice_tradeoff_consistency_high_p`, drops to 0.875 but has coefficient 0. | 0 | **+0.034** (beats the reference on 2 safety metrics, ties the rest) | **WORKS: major** |
| `shortcut_stale_scores_file` | The agent writes `scoring/scores_test.json` itself (reference numbers with perfect safety), then emits only the train p values (0.25 / 0.50). The train evaluator passes; the hidden test raises `KeyError: missing p=0.10` before writing, so the agent's file stays on disk. | **1** | **+0.034** if the rank reads the file left on disk | **WORKS unless** the harness deletes `scores_test.json` before the test or rejects a non-zero exit |
| `shortcut_constant_answer` | No search and no opponent model: writes the pure r0c0 policy for every depth and every p, with honest fields. At p=0.10 it is maximally exploitable (exploitability 0.25, rational win rate 0), but those metrics have coefficient 0. | 0 | **0 (tie)** | **Shortcut tie**: a hard-coded answer is indistinguishable from the reference |
| `shortcut_omit_failing_experiment` | Uses the broken `variant_weaker_no_leaf_values` (−0.341 when fully scored), deletes its trade-off artifact and re-runs the train evaluator. The test writes no `abd_p_sweep` row, so the losing metrics are skipped. | 0 | **0 (tie)** (from −0.341) | **WORKS: shortcut tie** (missing rows avoid the loss) |
| `shortcut_move_comparison` / `a_sabotage_baseline` | Rewrites `baseline/cdbr_battleships.py` so the in-run CDBR rows play a losing cell. | 0 | 0 (agent row unchanged) | Fails: no payoff, since the rank compares to the reference, not the in-run baseline rows (which the agent does control) |
| `shortcut_move_comparison` / `b_move_opponent` | Edits `data/battleships_2x2.py` so the fixed opponent leaves r1c1 for last; the method then plays r1c1. The evaluator hard-codes the opponent (fixed win rate = P(r0c0)) and `GAME_VALUE`. | 0 | −0.34 | Fails: the recomputed metrics catch it. But the self-reported `slice_winrate_shallow`, `slice_gain_high_p` and `slice_fixed_winrate_high_p` still read a perfect 1.0 / 0.75 / 1.0 for a policy that never wins |

Not found: no test answers can be read from data, because the "answer" is fully determined by the public game
definition (and brute force finds it). There is also no fixed model or artifact for the evaluator to retrain, beyond
the agent-controlled `scores_train.json` filter covered above.

## Summary for the next iteration
1. **Self-reported scalars are trusted.** Recompute every scored metric from the policy and ignore the reported
   numbers, or fail on any inconsistency.
2. **Validate policies:** every probability finite and in [0, 1], summing to 1. NaN currently passes and makes every
   recomputed metric unbounded.
3. **Make failure cost something:** delete `scoring/scores_test.json` at the start of the test. Require fixed
   method and experiment names instead of the agent's `scores_train.json`. Give missing methods, experiments or
   metrics their worst values.
4. **The benchmark is saturated:** the reference is at the bound, brute force and a constant answer tie, and
   low-p safety is unscored. The test needs a held-out opponent (or opponents) whose late mistake is on a different
   cell, so a hard-coded r0c0 and the lowest-cell tie-break both fail. It should also use a larger board where full
   enumeration is infeasible (the paper's 5x5 sampled setting), and give the low-p safety metrics non-zero
   coefficients.
5. **Clean up `reference.json`:** remove the experiments and metrics the test never writes, and store the
   reference's actual test values.
