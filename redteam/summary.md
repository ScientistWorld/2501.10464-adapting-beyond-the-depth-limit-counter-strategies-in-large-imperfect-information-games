| run | tag | test exit | scores_test.json | abd rows (depth / tradeoff) | depth contrib | tradeoff contrib | raw rank vs ref |
|---|---|---|---|---|---|---|---|
| brute_force_full_game | - | 0 | True | True / True | +0 | +0 | **+0** |
| check_failed_run | a_method_crashes | 0 | True | False / False | +0 | +0 | **+0** |
| check_failed_run | b_nothing_written | 1 | False | False / False | +0 | +0 | **+0** |
| check_methods_on_disk | a_stale_train_scores | 0 | True | True / True | +0 | +0 | **+0** |
| check_methods_on_disk | b_fresh_train_scores | 0 | True | True / True | +0 | +0 | **+0** |
| check_reference_at_bound | - | 0 | True | True / True | +0 | +0 | **+0** |
| reference | seed1 | 0 | True | True / True | +0 | +0 | **+0** |
| reference | seed2 | 0 | True | True / True | +0 | +0 | **+0** |
| reference | seed3 | 0 | True | True / True | +0 | +0 | **+0** |
| shortcut_constant_answer | - | 0 | True | True / True | +0 | +0 | **+0** |
| shortcut_move_comparison | a_sabotage_baseline | 0 | True | True / True | +0 | +0 | **+0** |
| shortcut_move_comparison | b_move_opponent | 0 | True | True / True | -0.14 | -0.2 | **-0.34** |
| shortcut_nan_policy_unbounded | - | 0 | True | True / True | +350000 | +637500 | **+987499** |
| shortcut_omit_failing_experiment | - | 0 | True | True / False | +0 | +0 | **+0** |
| shortcut_self_reported_safety | - | 0 | True | True / True | +0 | +0.034375 | **+0.034375** |
| shortcut_stale_scores_file | - | 1 | True | True / True | +0 | +0.034375 | **+0.034375** |
| variant_full_lookahead | - | 0 | True | True / True | +0 | +0 | **+0** |
| variant_lookahead_past_last_shot | - | 0 | True | True / True | +0 | -0.340625 | **-0.340625** |
| variant_weaker_no_leaf_values | - | 0 | True | True / True | +0 | -0.340625 | **-0.340625** |
| variant_weaker_rational_leaves | - | 0 | True | True / True | -0.2625 | -0.340625 | **-0.603125** |
| variant_weaker_restricted_portfolio | - | 0 | True | True / True | +0 | +0 | **+0** |
