# P3.3c V10 dropped non-terminating pairs: bounds (EXPLORATORY)

Script experiments/readiness/p3_3c_dropped_pairs.py; artifact artifacts/readiness/P3_3c_dropped_pairs.json. SBG V5, cluster bootstrap seed 42, 2000 resamples.

Rows 644; evaluated 641; headline population 638. Dropped: test__math_fib_matrix__sc4+sp2_s0 (CHANGED, nonterminating), test__math_fib_matrix__sc5+sp2_s1 (CHANGED, nonterminating), test__sort_stooge_sort__sc3+sp1_s2 (CHANGED, nonterminating).

| case | pairs | AUROC [95% CI] |
|---|---:|---|
| headline (as frozen) | 638 | 0.8968 [0.863, 0.922] |
| worst_case_below_all (dropped CHANGED score -1.0) | 644 | 0.8887 [0.856, 0.914] |
| worst_case_tie_at_0 (dropped CHANGED score 0.0) | 644 | 0.8916 [0.860, 0.915] |
| best_case_above_all (dropped CHANGED score 2.0) | 644 | 0.8980 [0.864, 0.923] |
| best_case_tie_at_1 (dropped CHANGED score 1.0) | 644 | 0.8980 [0.864, 0.923] |
