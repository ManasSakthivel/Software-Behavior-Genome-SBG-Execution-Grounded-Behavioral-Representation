# Phase 3 close-out analyses 3a to 3e (all EXPLORATORY; existing data only)

Interpreter: CPython 3.13.5 (main, Jul 28 2026, Clang 17.0.0), PYTHONHASHSEED=0, stdlib only. Frozen helpers: sbg.statistics.auroc and
cluster_bootstrap_ci via evaluate_v9.ci (program-cluster bootstrap, seed 42, 2000 resamples). Populations: load_v10 (638 pairs, 19 programs),
load_val (V9c-val, 432 pairs, 11 programs). No frozen file edited; benchmark/independent untouched.

## 3a Trace-hash inequality baseline
Script experiments/readiness/p3_3a_trace_hash.py; artifacts artifacts/readiness/P3_3a_trace_hash_baseline.json, P3_3a_trace_hashes.json; table P3_3a_trace_hash_baseline.md.
Hash source: ProgramRecord keeps no events, so extraction (frozen extraction.extract_program, protocol output_free_v8, run in a git-archive scratch copy)
was wrapped in-process: extract_temporal receives the flat event list and is hashed (sha256) before the original runs. Frozen code not edited. Re-scored
sbg_v5 from the same records equals the frozen scored files on all 638 + 432 pairs (max abs diff 0).
Results (AUROC [95% CI]): V10 trace-hash 0.7414 [0.710, 0.766] vs binary score>0 0.7900 [0.758, 0.813] vs SBG V5 0.8968 [0.863, 0.922];
V9c-val 0.6968 [0.662, 0.726] vs 0.7176 [0.686, 0.743] vs 0.7514 [0.706, 0.794]. The hash differs on 99.7% of V10 CHANGED and 51.4% of EQUIVALENT pairs
(V9c-val: 90.3% and 50.9%). The trace-hash baseline is below the binary SBG indicator in both populations and below SBG V5.

## 3b V9c-val excluding output-silent CHANGED pairs
Script p3_3b_silent_exclusion.py; artifact P3_3b_silent_exclusion.json; table P3_3b_silent_exclusion.md.
67 of 216 V9c-val CHANGED pairs (31.0%) show no output difference on the 11 protocol inputs (frozen label oracle). Also 16 EQUIVALENT pairs show a difference.
SBG V5: pooled with all 0.7514 [0.706, 0.794]; drop silent CHANGED only 0.8440 [0.818, 0.870] (365 pairs); drop silent matched sets 0.8157 [0.779, 0.851] (298);
oracle-label-consistent matched sets only 0.8491 [0.805, 0.890] (266). The excluded set (67 silent CHANGED + partners) scores 0.6167 [0.557, 0.694].
Adopted (less favourable): the pooled-with-all figure 0.7514; exclusion raises the AUROC. V10: no silent CHANGED pairs by construction (label defined by the same oracle), exclusion identical to headline.

## 3c V10 dropped non-terminating pairs
Script p3_3c_dropped_pairs.py; artifact P3_3c_dropped_pairs.json; table P3_3c_dropped_pairs.md.
644 rows, 641 evaluated, 638 matched. Dropped: 3 CHANGED pairs (math_fib_matrix sc4+sp2_s0, sc5+sp2_s1; sort_stooge_sort sc3+sp1_s2), failure nonterminating; their 3 EQUIVALENT partners
are evaluated but fall out of the matched set. Restoring 3 matched sets (644 pairs): worst case (dropped CHANGED below every score) 0.8887 [0.856, 0.914];
tie-at-0 variant 0.8916; best case 0.8980 [0.864, 0.923]. Headline 0.8968. No dropped EQUIVALENT pair exists, so the "EQUIVALENT gets highest score" case is vacuous. These are bounds (a non-terminating variant has no score).

## 3d Cluster bootstrap simulation
Script p3_3d_bootstrap_sim.py; artifact P3_3d_bootstrap_sim.json; table P3_3d_bootstrap_sim.md. 3000 simulations per cell, 2000 resamples each, 8 workers, wall time 1458 s.
Design in the script docstring (V10 sizes for k=19, V9c-val sizes for k=11; zero mass 0.64/0.06 at the observed-structure scenarios; cluster and matched-set random effects; truth = expected pooled AUROC).
Type I (95% percentile CI excludes 0.5 under null): k=19 0.075 (MC SE 0.005), k=11 0.093 (0.005); without heterogeneity 0.071 and 0.097. Coverage of true AUROC: 0.90 to 0.93 at both k (nominal 0.95).
The interval is anticonservative, more so at k=11. Power at AUROC 0.60: 0.997 (k=19), 0.965 (k=11); at 0.75 and 0.90: 1.000. Limitation: one parametric family; heterogeneity SDs are assumptions, not estimates.

## 3e QuixBugs rule
Script p3_3e_quixbugs_rule.py; artifact P3_quixbugs_rule.json; table P3_quixbugs_rule.md.
Rule: the canonical-input AUROC (0.388) is the primary QuixBugs result; the declared-input AUROC (0.7022) is always reported alongside it with its evaluated-pair count (99 of 152).
Canonical 0.3877 [0.285, 0.503], 152/152 evaluated (40 CHANGED, 112 EQUIVALENT, 40 programs). Declared 0.7022 [0.584, 0.817], 99/152 evaluated (24/75, 28 programs; 53 not evaluated).
