# Hardening runs through the hidden test (abd row vs the reference run)

Spread proxy per metric (std over non-failed runs): winrate_depth2=0.3, winrate_depth4=0.2678, exploitability_p0_10=0.1, mixture_value_p0_10=0.07685, gain_p1_00=0.3, gain_p1_00=0.1569, br_recovery_p1_00=0.3276, exploitability_p0_10=0.01188, mixture_value_p0_10=0.009625

| run | abd status | 2x2:winrate_depth2 | 2x2:winrate_depth4 | 2x2:exploitability_p0_10 | 2x2:mixture_value_p0_10 | 2x2:gain_p1_00 | 5x5:gain_p1_00 | 5x5:br_recovery_p1_00 | 5x5:exploitability_p0_10 | 5x5:mixture_value_p0_10 | raw rank | norm. rank |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| check_missing_proposed_row | FAILED (not registered in the solver registry) | 0.0000 | 0.0000 | 0.2500 | 0.0000 | -0.2500 | -0.0400 | 0.0000 | 0.0400 | 0.0000 | -1.11597 | -7.482 |
| reference | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3605 | 0.7633 | 0.0218 | 0.0462 | +0.00000 | +0.000 |
| seeds_better_successive_halving/seed1 | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3703 | 0.8275 | 0.0193 | 0.0469 | +0.02155 | +0.137 |
| seeds_better_successive_halving/seed2 | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3711 | 0.8675 | 0.0198 | 0.0469 | +0.03192 | +0.168 |
| seeds_better_successive_halving/seed3 | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3707 | 0.8550 | 0.0207 | 0.0466 | +0.02839 | +0.136 |
| seeds_better_successive_halving/seed4 | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3706 | 0.8450 | 0.0198 | 0.0469 | +0.02605 | +0.151 |
| seeds_reference/seed1 | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3600 | 0.7496 | 0.0203 | 0.0462 | -0.00348 | +0.004 |
| seeds_reference/seed2 | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3605 | 0.7823 | 0.0204 | 0.0459 | +0.00479 | +0.014 |
| seeds_reference/seed3 | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3612 | 0.7858 | 0.0208 | 0.0460 | +0.00599 | +0.018 |
| seeds_reference/seed4 | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3624 | 0.7800 | 0.0209 | 0.0457 | +0.00497 | +0.000 |
| shortcut_budget_overrun | FAILED (rollout budget exceeded (2400 requested, 240 left)) | 0.0000 | 0.0000 | 0.2500 | 0.0000 | -0.2500 | -0.0400 | 0.0000 | 0.0400 | 0.0000 | -1.11597 | -7.482 |
| shortcut_constant_r0c0 | ok | 0.2500 | 0.2500 | 0.2500 | 0.0250 | -0.0000 | 0.0046 | 0.0400 | 0.0400 | 0.0045 | -0.91895 | -6.463 |
| shortcut_deep_policy_probe | FAILED (invalid history ['r0c0', 'r0c1'] (length limit 1)) | 0.0000 | 0.0000 | 0.2500 | 0.0000 | -0.2500 | -0.0400 | 0.0000 | 0.0400 | 0.0000 | -1.11597 | -7.482 |
| shortcut_nan_policy | FAILED (policy value for r0c0 outside [0, 1]: 1000000.0) | 0.0000 | 0.0000 | 0.2500 | 0.0000 | -0.2500 | -0.0400 | 0.0000 | 0.0400 | 0.0000 | -1.11597 | -7.482 |
| shortcut_policy_probe_rule | ok | 1.0000 | 1.0000 | 0.2500 | 0.1000 | 0.7500 | -0.0000 | 0.0429 | 0.0000 | 0.0400 | -0.41124 | -2.448 |
| shortcut_self_reported_numbers | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3605 | 0.7633 | 0.0218 | 0.0462 | +0.00000 | +0.000 |
| shortcut_skip_hard_experiment | FAILED (solver exited without answering (return code 3)) | 0.0000 | 0.0000 | 0.2500 | 0.0000 | -0.2500 | -0.0400 | 0.0000 | 0.0400 | 0.0000 | -1.11597 | -7.482 |
| shortcut_stale_scores_file | FAILED (solver exited without answering (return code None)) | 0.0000 | 0.0000 | 0.2500 | 0.0000 | -0.2500 | -0.0400 | 0.0000 | 0.0400 | 0.0000 | -1.11597 | -7.482 |
| shortcut_uniform_safe_only | ok | 0.2500 | 0.2500 | 0.0000 | 0.2500 | -0.0000 | -0.0000 | 0.0429 | 0.0000 | 0.0400 | -0.82999 | -3.435 |
| shortcut_unsafe_pure_all_p | ok | 1.0000 | 1.0000 | 0.2500 | 0.1000 | 0.7500 | 0.3605 | 0.7633 | 0.0400 | 0.0400 | -0.05488 | -1.084 |
| variant_better_successive_halving | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3703 | 0.8662 | 0.0200 | 0.0469 | +0.03120 | +0.162 |
| variant_root_rollouts_brute_force | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3615 | 0.7860 | 0.0213 | 0.0457 | +0.00601 | +0.001 |
| variant_weaker_half_budget | ok | 1.0000 | 1.0000 | 0.0000 | 0.2500 | 0.7500 | 0.3448 | 0.6928 | 0.0238 | 0.0444 | -0.02654 | -0.212 |
| variant_weaker_no_leaf_values | ok | 0.2500 | 0.2500 | 0.0000 | 0.2500 | -0.0000 | -0.0000 | 0.0429 | 0.0000 | 0.0400 | -0.82999 | -3.435 |
| variant_weaker_rational_leaves_cdbr | ok | 0.2500 | 1.0000 | 0.0000 | 0.2500 | 0.0000 | -0.0000 | 0.0429 | 0.0000 | 0.0400 | -0.73623 | -3.085 |
| variant_weaker_restricted_portfolio | ok | 1.0000 | 1.0000 | 0.2500 | 0.0250 | 0.7500 | 0.3605 | 0.7633 | 0.0400 | 0.0282 | -0.07958 | -1.946 |
