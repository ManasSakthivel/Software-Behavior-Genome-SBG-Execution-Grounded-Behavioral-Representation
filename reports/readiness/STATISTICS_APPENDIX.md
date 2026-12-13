# Statistics appendix (Phase 7 draft)

Scope: exact definition of every statistic used in the SBG evaluation, each traced to the implementing script and line (`path:line`). Quoted numbers are copied from artifacts (artifact path and key shown); none was computed by hand. Line numbers refer to the working tree at the time of writing and will drift if the files change; the frozen files (`sbg/statistics.py`, `experiments/final/evaluate_v9.py`, `experiments/final/evaluate_v10.py`) must not change (hashes in `reports/readiness/hashes_start.json`).

Conventions: `distance` = score, higher means more likely CHANGED (label 1) (`sbg/statistics.py:30-34`). Independence unit = base program (`sbg/statistics.py:97-101`, `docs/current/STATISTICAL_PROTOCOL.md` section 2). Frozen constants: seed 42 and 2000 resamples (`experiments/final/evaluate_v9.py:47`, `SEED, NBOOT = 42, 2000`).

## 0. Index

| Statistic | Implementation | Used for |
|---|---|---|
| AUROC (average ranks) | `sbg/statistics.py:51-82` | every AUROC in the paper |
| AUROC, pessimistic / optimistic ties | `experiments/readiness/p2_4_metrics.py:35-39` | tie sensitivity (P2.4) |
| Program-cluster percentile bootstrap CI | `sbg/statistics.py:89-134`, wrapper `evaluate_v9.py:125-127` | every CI on an AUROC |
| Paired cluster bootstrap delta, CI and p | `sbg/statistics.py:178-234`, wrapper `evaluate_v9.py:130-131` | H2 to H6 and every Phase 2 comparison |
| Cluster permutation p (one-sided) | `sbg/statistics.py:141-171`, call `evaluate_v9.py:179` | H1 |
| Holm step-down | `sbg/statistics.py:283-302` | H1 to H6 (frozen), Phase 2.7 families |
| Benjamini-Hochberg | `experiments/readiness/p2_7_multiplicity.py:35-45` | Phase 2.7 only |
| Label-shuffle noise floor | `sbg/statistics.py:241-276` | edit-size bins (P2.5) |
| Matched-set concordance | `experiments/final/evaluate_v9.py:147-163` | M2 |
| Exact-zero exclusion and zero decomposition | `p2_4_metrics.py:41-73` | P2.4 |
| Power / minimum detectable effect | `experiments/readiness/p2_9_power.py:38-135` | P2.9 |
| Leave-one-program-out refits, leave-one-cluster-out | `experiments/readiness/p2_6_lopo.py:33-75, 219-226` | P2.6 |
| Label-flip and input-subset analysis | `experiments/readiness/p2_8_input_sufficiency.py:64-67, 223-242, 265-289` | P2.8 |
| Wilson interval | `sbg/statistics.py:309-323` | detection-rate proportions (hard-negative, regression) |

## 1. AUROC

Definition (`sbg/statistics.py:51-56`): AUROC = P(d_pos > d_neg) + 0.5 P(d_pos = d_neg), the Wilcoxon-Mann-Whitney statistic with ties counted as one half.

Computation (`sbg/statistics.py:62-82`): sort (distance, label) pairs by distance; assign each tied group its mid-rank `(i + 1 + j) / 2` (`:68-78`); `U = rank_sum_pos - n_pos (n_pos + 1) / 2` (`:80-81`); AUROC = `U / (n_pos n_neg)`, clipped to [0, 1] (`:82`). Degenerate input (empty, length mismatch, one class) returns 0.5 (`:59-60`, `:65-66`).

### 1.1 Tie handling: three variants

| Variant | Definition | Implementation |
|---|---|---|
| Average ranks (frozen, the headline) | tied cross-label pairs count 0.5 | `sbg/statistics.py:68-78` |
| Pessimistic | tied cross-label pairs count 0 | `p2_4_metrics.py:35,37`: sort key is the tuple `(score, -label)`, so within a tie group positives sort below negatives; the same frozen `auroc` is called, and tuple equality now separates tied positives from tied negatives |
| Optimistic | tied cross-label pairs count 1 | `p2_4_metrics.py:35,37`: key `(score, label)`, positives above negatives |

The tuple-key trick makes the frozen function return `P(d_pos > d_neg)` (pessimistic) or `P(d_pos >= d_neg)` over cross-label pairs (optimistic). Within one class tied scores remain tied, which does not affect the statistic. The same keys are used for matched-set concordance (`p2_4_metrics.py:76-79`).

Values (V10, SBG V5; `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json`): average 0.896768 (`V10.sbg_v5.tie_handling.average.auroc`), pessimistic 0.878706 (`...pessimistic_ties_count_0.auroc`), optimistic 0.91483 (`...optimistic_ties_count_1.auroc`); cross-label tie fraction 0.036124 (`V10.sbg_v5.cross_label_pair_decomposition.tie_fraction`). V9c-val: average 0.751372, pessimistic 0.705911, optimistic 0.796832 (same paths under `V9c-val`).

### 1.2 Exact-zero handling

There is no special casing of zero in `auroc`: exact-zero scores form one tie group at the lowest rank and are treated like any tie (average rank). The Phase 2 diagnostics make the dependence visible:

* Exact-zero rate (`p2_4_metrics.py:59`): V10 all 0.346395, CHANGED 0.056426, EQUIVALENT 0.636364 (`P2_4_METRIC_ROBUSTNESS.json` `V10.sbg_v5.exact_zero_rate.{all,changed,equivalent}`); V9c-val all 0.37037, CHANGED 0.152778, EQUIVALENT 0.587963 (same keys under `V9c-val`).
* Zero decomposition (`p2_4_metrics.py:41-58`): every cross-label (CHANGED, EQUIVALENT) pair is put in one of four categories (`pos>0_vs_neg=0`, `pos=0_vs_neg>0`, `both_zero`, `both_nonzero`); `auroc_contribution` of each category sums to the pooled AUROC; key `V10.sbg_v5.cross_label_pair_decomposition.by_zero_status`.
* Exclusion of pairs with an exact-zero score (`p2_4_metrics.py:60-65`): V10 AUROC 0.811261, 95% CI [0.721963, 0.879176], 417 pairs (301 CHANGED, 116 EQUIVALENT), 19 programs (`V10.sbg_v5.auroc_excluding_exact_zero_pairs`); V9c-val 0.596764 [0.533166, 0.66672], 272 pairs (`V9c-val.sbg_v5.auroc_excluding_exact_zero_pairs`). The script's own `WARNING` field says this conditioning removes 64% of EQUIVALENT but about 6% of CHANGED pairs, so the prevalence shifts and the number is descriptive only (it is conditional on score > 0, not an estimate of the same quantity as the headline).
* Matched sets with both members nonzero (`p2_4_metrics.py:67-73`): key `auroc_matched_sets_with_both_members_nonzero`.

## 2. Program-cluster bootstrap CI

`cluster_bootstrap_ci(distances, labels, clusters, n_bootstrap=2000, seed=42, alpha=0.05)` (`sbg/statistics.py:89-134`):

1. Group pair indices by cluster id (the base program) (`:108-111`); `keys` is the sorted list of clusters.
2. `random.Random(42)` (`:116`). For each of 2000 resamples draw `len(keys)` clusters with replacement and concatenate their pairs (`:118-121`).
3. Resamples with a single class are discarded, not pinned to 0.5 (`:123-124`); `n_effective` is returned (`:134`).
4. Sort the AUROCs; `lower = samples[floor(alpha/2 * n)]`, `upper = samples[ceil((1 - alpha/2) * n) - 1]` (`:131-133`); percentile interval, no bias correction; rounded to 6 places.
5. Fewer than two clusters returns the point value as both bounds (`:112-114`).

Wrapper `evaluate_v9.py:125-127` fixes n_bootstrap = 2000 and seed = 42. Headline: V10 SBG V5 AUROC 0.896768, CI [0.862918, 0.921553], 19 programs (`artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` `predictors.sbg_v5.auroc`, `.ci95_cluster_bootstrap`; claim A1).

Population note: the frozen run evaluated 641 of 644 V10 pairs (`artifacts/final/FREEZE_V10_SCORED.json` `n_evaluated`); the headline statistics use the 638-pair matched population (3 nonterminating CHANGED pairs and their 3 matched EQUIVALENT partners removed; `reports/readiness/PHASE2_8_notes.md`, section Runtime-cap rule; `P2_8_input_sufficiency.json` `population.n_pairs` = 638). `ALIASING_IMPACT.json` uses the 641-pair evaluated set, hence its V10 AUROC 0.897048 (`datasets[0].frozen_vs_fixed.auroc.sbg_v5.a`) differs from 0.896768 in the fifth digit. Both are correct for their populations.

Reliability: the protocol says the percentile cluster bootstrap is reliable when k >= 15 programs contribute (`docs/current/STATISTICAL_PROTOCOL.md` section 3). V10 has 19 programs (`V10_INDEPENDENT_EVALUATION.json` `n_programs`), V9c-val 11, so V9c-val intervals are "highly uncertain" under the protocol's own rule.

### 2.1 Leave-one-cluster-out (no refit)

`p2_6_lopo.py:219-226`: for each of the 19 V10 programs drop it and recompute AUROC of `sbg_v5`, `edit`, `M_EX`, `M_EX+V5` and the H4 point delta. Range of SBG V5 AUROC [0.892167, 0.906182]; H4 point delta [-0.001372, 0.034283] (`artifacts/readiness/P2_6_LOPO.json` `D_V10_leave_one_cluster_out_no_refit.sbg_v5_range`, `.H4_point_delta_range`). Point estimates only (no per-fold bootstrap), as the script states (`p2_6_lopo.py:10`).

## 3. Paired delta CIs and p-values

`paired_cluster_bootstrap_delta(a, b, labels, clusters, 2000, 42, 0.05)` (`sbg/statistics.py:178-234`):

* Observed delta = AUROC(a) - AUROC(b) on the full sample (`:197`).
* The same cluster draw is applied to both predictors in every resample (paired resampling, `:206-216`), so the correlation between the predictors is carried through. Single-class resamples are skipped (`:211-212`).
* CI = percentile interval of the resampled deltas, same index rule as section 2 (`:222-225`).
* Two-sided p: `n_le` = number of resampled deltas <= 0, `n_ge` = number >= 0, `p = min(1, 2 min(n_le + 1, n_ge + 1) / (m + 1))` (`:228-231`). With m = 2000 the smallest attainable p is about 0.001 (`artifacts/readiness/P2_7_multiplicity.json` `p_resolution_note`).

Important discrepancy with the pre-specification: `docs/current/STATISTICAL_PROTOCOL.md` section 4 describes a "paired cluster bootstrap permutation test" (shuffling the score assignment inside clusters). The implemented p-value is a bootstrap sign-proportion p, not a permutation p. The pre-specified `docs/current/STATISTICAL_PROTOCOL.md` section 12 also names `experiments/final/analyse_results.py` for Holm, while the Holm used by the evaluations is `sbg/statistics.py:283`. The paper must describe the implemented procedure, and may say the document and code differ. Wrapper: `evaluate_v9.py:130-131`.

A CI that excludes zero and a raw p below 0.05 usually agree, but need not; Phase 2.7 lists disagreements in `P2_7_multiplicity.json` `raw_p_vs_ci_disagreements` (`p2_7_multiplicity.py:141,244`).

## 4. H1 to H6 (frozen) and Holm

Hypothesis family (`experiments/final/evaluate_v10.py:10-13`): H1 AUROC(sbg_v5) > 0.5 (cluster permutation, one-sided); H2 AUROC(M_E+V5) - AUROC(M_E); H3 AUROC(sbg_v5) - AUROC(edit forward); H4 AUROC(M_EX+V5) - AUROC(M_EX); H5 AUROC(sbg_v6) - AUROC(sbg_v5); H6 AUROC(M_EX+V6) - AUROC(M_EX). The six p-values are assembled at `evaluate_v10.py:149-152` and passed to `holm_bonferroni`.

H1 p: `cluster_permutation_p` (`sbg/statistics.py:141-171`): labels are permuted within each cluster (`:164-168`), the one-sided estimator `(count_ge + 1) / (m + 1)` with m = 2000 is used (`:171`), so the smallest value is 1/2001. Called at `evaluate_v9.py:179` with NBOOT and SEED.

Holm (`sbg/statistics.py:283-302`): sort p ascending; adjusted p of rank r (0-based) is `min(1, (m - r) p)`, made monotone by a running maximum (`:291-292`); reject while the running maximum is <= alpha and no earlier hypothesis failed (`:293-298`). Key `p_adjusted`. Ties in p keep the sort order of the input dictionary (stable `sorted`, `:285`).

Frozen values (`artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` `pre_declared_tests.holm.<name>.{p_raw,p_adjusted,reject_at_alpha}`; m = 6):

| Hypothesis | p_raw | p_adjusted | reject at 0.05 | Delta, CI (`pre_declared_tests.deltas`) |
|---|---|---|---|---|
| H1_sbg_v5_above_chance | 0.0005 | 0.003 | true | not applicable |
| H2_E+V5_minus_E | 0.001 | 0.005 | true | 0.254498 [0.217795, 0.285135] |
| H3_V5_minus_edit_forward | 0.001 | 0.005 | true | 0.280721 [0.243541, 0.308144] |
| H5_V6_minus_V5 | 0.029985 | 0.089955 | false | 0.002889 [0.000257, 0.005959] |
| H6_EX+V6_minus_EX | 0.769615 | 1.0 | false | 0.008481 [-0.067176, 0.068669] |
| H4_EX+V5_minus_EX | 0.808596 | 1.0 | false | 0.006299 [-0.068992, 0.068029] |

H4 is a null result and is not an equivalence result (no margin was declared; `P2_9_POWER.json` `observed_interval_exclusions.interval_is_not_equivalence_test`).

## 5. Phase 2.7 families: pooled Holm and BH

Script `experiments/readiness/p2_7_multiplicity.py`; artifact `artifacts/readiness/P2_7_multiplicity.json`. All Phase 2 results are EXPLORATORY. Frozen H1 to H6 are referenced, never recomputed (`:11`, `:206`).

Construction (`:57-103`, `:106-142`): collect every inferential paired comparison into one list (22 baseline comparisons from P2_1 (`:59-70`), 1 output-differential comparison on V9c-val (`:71-75`), 12 ablation comparisons re-derived by re-running the frozen `evaluate_v9.delta` with an assertion that delta and CI equal the stored P2_3 values (`:76-96`), 2 pooled out-of-fold analogues from P2_6 (`:97-102`)). The V10 output-differential comparison is excluded as circular (labels are defined by the same oracle; `:224`).

Correction views (`:106-142`):

| View | Definition | Code |
|---|---|---|
| Family Holm | Holm over the tests of one family (F2.1 m = 22, F2.2 m = 1, F2.3 m = 12, F2.6 m = 2) | `:108-116` (calls the frozen `holm_bonferroni`) |
| Family BH | Benjamini-Hochberg step-up adjusted p within family: `adj_i = min over ranks >= rank(i) of p_(rank) m / rank`, capped at 1 | `bh` at `:35-45`, used at `:112,116` |
| Within (family, dataset) Holm | secondary view, declared after the pooled family was fixed | `:117-126` |
| Global Holm and global BH | over all 37 tests | `:127-132` |
| Verdict | significant if adjusted p < 0.05, with the sign of delta | `verdict` at `:48-53` |

Counts (`P2_7_multiplicity.json` `summary`): F2.1 m = 22, raw significant 17, Holm 13, BH 17; F2.3 m = 12, raw 8, Holm 6, BH 7; F2.6 m = 2, all 2 significant under every view; GLOBAL m = 37, raw 28, Holm 18, BH 27. The pooled F2.1 family was fixed before the results were looked at (`reports/readiness/CONCLUSION_CHANGES.md` item 2), the other families and the global view are descriptive of how verdicts move.

Key verdicts (same artifact, `tests[*]`): V10 SBG V5 minus tuned random forest: delta -0.050481, p_raw 0.005997, Holm family-adjusted 0.053973 (not significant), BH family-adjusted 0.009424 (significant), Holm within V10 only 0.017991 (secondary view), Holm global 0.095952; V9c-val same comparison: delta -0.092078, p_raw 0.001, Holm family-adjusted 0.022 (significant). Ambiguity rule: the less favourable reading is the one to state for SBG, so the V10 gap to the random forest is "borderline: not significant under pooled Holm, significant under BH" and must not be described as established or absent (`CONCLUSION_CHANGES.md` item 2).

Not corrected (`uncorrected()` at `:146-192`): edit-size bins versus noise floor (no p-value stored), AUROC-versus-inputs CI screening (CI only), tie and zero sensitivity, power, runtime scaling, LOPO ranges. Each carries its reason in `P2_7_multiplicity.json` `uncorrected_families`.

## 6. Label-shuffle noise floor

`label_shuffle_noise_floor` (`sbg/statistics.py:241-276`): permute labels within each cluster (`:261-265`), recompute AUROC, repeat `n_shuffles` times; report mean, sd, and `p95 = values[min(n-1, int(0.95 n))]`. Default `n_shuffles` is 500 in the function signature (`:245`); P2.5 calls it with 2000 and seed 42 (`experiments/readiness/p2_5_edit_size.py:178`); the protocol document says 2000 (`STATISTICAL_PROTOCOL.md` section 7). The "above noise floor" flag is a point AUROC above p95 and is not a p-value (`p2_5_edit_size.py:179-180`; stated as UNCORRECTED in `p2_7_multiplicity.py:159-164`).

## 7. Matched-set concordance

`evaluate_v9.py:147-163`: within each matched set (one EQUIVALENT and its composed CHANGED partner) score 1 if the CHANGED partner has the higher score, 0.5 if tied, 0 otherwise; the point estimate is the mean over sets; the CI resamples base programs (`random.Random(42)`, 2000, percentile indices `int(0.025 n)` and `int(0.975 n) - 1`, `:157-163`). Note this uses a slightly different percentile index convention from `cluster_bootstrap_ci` (section 2 step 4); both are as implemented and frozen. P2.4 reports it under average, pessimistic and optimistic ties (`p2_4_metrics.py:75-79`). V10 point value 0.931034 (claim M2; asserted at `p2_4_metrics.py:106`).

## 8. Power and minimum detectable effect (P2.9)

Script `experiments/readiness/p2_9_power.py`; artifact `artifacts/readiness/P2_9_POWER.json`. Target: H4 on V10 (19 programs, 638 pairs; keys `n_programs`, `n_pairs`).

* Reproduction first: the script replicates the frozen paired bootstrap loop (`:38-51`) and asserts delta and CI equal the frozen H4 values (`:66-72`; key `observed.reproduced_exactly` = true).
* M1 analytic (primary), `:80-85`: SE = population standard deviation of the 2000 bootstrap deltas (`:73`), 0.035724 (`bootstrap_se_of_delta`). Under a normal approximation with SE independent of the true delta, power(d) = Phi(d/SE - z) + Phi(-d/SE - z) (`power_normal`, `:58-60`) and MDE(power) = (z_{1-alpha/2} + z_power) SE (`:83`). Results: 80% power MDE 0.1001 at alpha 0.05 and 0.1243 at alpha 0.05/6 (Holm worst case with six tests) (`M1_analytic_normal.alpha_0.05.mde_power80`, `M1_analytic_normal.alpha_0.05_over_6_holm_worst_case.mde_power80`).
* Interval exclusions, `:87-94`: the observed 95% interval excludes true delta above 0.068 (`observed_interval_exclusions.excludes_true_delta_ge`), and the interval at the Holm worst-case level (`alpha 0.05/6`) excludes above 0.0763 (`holm_level_excludes_true_delta_ge`). These are descriptions of a percentile interval, not an equivalence test (no margin was pre-declared).
* M2 simulation (optimistic lower bound on the MDE), `:96-135`: a semi-parametric generator keeps V10's cluster, label and score structure, adds a scaled standardised `sbg_v5` to the frozen `M_EX` logit, finds the scale by bisection so that the true AUROC difference equals each target (`TARGETS` at `:35`), draws 19 programs with replacement per simulated study (200 studies per effect, `:34`), and runs the frozen paired bootstrap test with 400 inner resamples (`:128`). The script's own caveat (`:19-21`): the simulated sd of the estimate is 2 to 5 times smaller than the observed bootstrap SE, so M2 power is optimistic and M1 is the primary MDE. The type-I error is not simulated (the null is degenerate).

Interpretation: with 19 clusters the minimum detectable H4 effect is about 0.10 (about 0.12 at the Holm worst-case level). Smaller true gains could not have been detected, so the null is low-powered and is not evidence of absence.

## 9. Leave-one-program-out refits (P2.6)

Script `experiments/readiness/p2_6_lopo.py`; artifact `artifacts/readiness/P2_6_LOPO.json`. Fitted choices refitted with the frozen procedures on development data only, with V10 only scored (`:2-9`):

* A. 46 refits of the V10 combiners (E, EX, E+V5, EX+V5) on v9c train, each leaving one program out (`tasks`, `:33-39`; `fit_task`, `:42-55`), scored on V10; H4 point delta range [-0.003626, 0.010476], mean 0.005399, positive in 44 of 46 (`A_v9c_train_LOPO_scored_on_V10.H4_point_delta_range`). Pooled out-of-fold scores (1650 pairs, 46 programs) give an H4 analogue of +0.079676 [0.060153, 0.097181] and H2 analogue +0.104758 [0.085969, 0.122947], both p 0.001 (`A_v9c_train_out_of_fold_pooled`); the script warns that pooled logits mix 46 fold calibrations (`caveat`).
* B. 28 folds for the learned alternative weights M1 and M2 on v6 train, scored on v6 dev; SBG V5's own weights 0.50, 0.25, 0.25 are hand-set constants and are never fitted (`sbg/v5/distance_v5.py` lines 32-34 per `P2_6_LOPO.json` `E_frozen_choices`). Out-of-fold pooled AUROC on v6 train for fixed-weight SBG V5: 0.665329 (claim P26.M0; `B_v6_train_LOPO_weights_M1_M2.train_out_of_fold_pooled_auroc.M0.auroc`).
* C. 9 folds for tau* (Youden J on dev); frozen tau* 0.072905 recomputed exactly (`C_tau_star_LOPO_v6_dev.recomputed_matches_frozen`).
* D. Leave-one-cluster-out on V10 without refit: see section 2.1.

## 10. Label-flip and input-sufficiency analysis (P2.8)

Script `experiments/readiness/p2_8_input_sufficiency.py`; artifact `artifacts/readiness/P2_8_input_sufficiency.json`; V10 only (638 pairs, 319 CHANGED, 19 programs; `population`).

* Oracle: the frozen V10 oracle (`benchmark/scripts/generate_v10_independent.py::oracle`: return value, exception type, in-place argument mutation, stdout, per input) is run once on all 11 protocol inputs (`stage_oracle`, `:77`); for each CHANGED pair the set of inputs on which it differs is stored (`diffs`).
* Subsets: for each size k in {1, 2, 3, 5, 7, 9} and draw d in 0 to 4, inputs are `sorted(random.Random(f"42:{k}:{d}").sample(range(11), k))` (`:64-67`), applied identically to base and variant.
* Label flip of a CHANGED pair: no differing input falls inside the subset (`:232`, `fl = {p: not (S & set(diffs[p]))}`); rate = flipped CHANGED pairs / CHANGED pairs (`:233`). EQUIVALENT pairs cannot flip by construction (`:242`).
* Exact expectation over all subsets: mean over CHANGED pairs of C(11 - m, k) / C(11, k), m = number of differing inputs (`exact_flip`, `:223-224`).
* AUROC schemes (`auc_for`, `:273-289`; CI call at `:285`): A = full-input labels with scores from the k-input extraction; B = labels re-derived from the same k inputs (`lab_subset`, `:270-271`). CI via `cluster_bootstrap_ci` (2000, seed 42).
* Values (`label_flip.<k>.mean`): k=1 0.417555, 2 0.298433, 3 0.198746, 5 0.130408, 7 0.048276, 9 0.01442; exact expectation k=1 0.4266 (`label_flip.1.exact_expected_flip_rate_all_subsets`). CHANGED pairs by number of differing inputs: 1 input: 39 of 319 (`changed_pairs_by_number_of_differing_inputs_of_11.1`, `population.n_changed`; 39/319 is the "12%" quoted in `PHASE_2_REPORT.md`). Scheme A SBG V5 AUROC: k=1 0.815892 to k=9 0.89353 (`auroc_summary.full_labels.sbg_v5.<k>.auroc.mean`); scheme B: k=1 0.870802 to k=9 0.895405 (`auroc_summary.subset_oracle_labels.sbg_v5.<k>.auroc.mean`).
* Limits (script notes and `PHASE2_8_notes.md`): 5 draws per size, so spread estimates are rough; positional subsets across heterogeneous programs; V9c-val not done (its labels come from the transformation family, not an oracle); EQUIVALENT labels flipping to CHANGED with more inputs cannot be tested with this design.

## 11. Component ablation (P2.3)

`experiments/readiness/p2_3_ablation.py`: single components and leave-one-component-out recombinations of the frozen combiner `sbg_v5 = 0.50 v3 + 0.25 temporal + 0.25 state` with no refit; delta against full V5 uses the frozen paired bootstrap (`e.delta`). State alone on V10: AUROC 0.9171, delta vs full +0.020332 [0.006861, 0.038667] (`artifacts/readiness/P2_3_COMPONENT_ABLATION.json` `V10.configs.single_state`); Holm-family-adjusted p 0.017991 (claim P71o). On V9c-val the state-alone difference is not distinguishable from zero (table `reports/readiness/tables/P2_3_COMPONENT_ABLATION.md`).

## 12. Other statistics in the evaluation

* Wilson score interval for detection-rate proportions (`sbg/statistics.py:309-323`), z = 1.959963985.
* AUPRC and prevalence-adjusted comparisons: `evaluate_v4_dev.pr_auc`, reported in `P2_4_METRIC_ROBUSTNESS.json` `<dataset>.<predictor>.auprc_frozen_pr_auc`.
* Edit-size stratified AUROC (`evaluate_v9.py:134-144`): within groups of identical edit size, cross-label pairs only, ties 0.5; reported in `P2_5_EDIT_SIZE.json`.
* Runtime scaling fits (P2.10): log-log regressions of extractor time on call count L and distinct-function count U; exponents 2.068 (L) and 2.003 (U) on the synthetic grid and 2.020 (L) on sampled real programs (`artifacts/readiness/P2_10_fits.json` `synthetic_extractor_only.A_lnt=a+b*lnL+c*lnU.{exp_L,exp_U}`, `real_programs_extractor_only...exp_L`; script `experiments/readiness/p2_10_runtime_profile.py`).

## 13. Things the paper must not imply

* The percentile cluster bootstrap with 11 to 19 clusters has limited resolution; intervals are approximate.
* Bootstrap p-values are floored near 0.001; Holm-adjusted values inherit the floor times the family size.
* Phase 2 comparisons are post hoc and exploratory; only H1 to H6 on V10 and the V9 hypotheses are pre-declared (see THREATS_TO_VALIDITY.md for the chronology caveat).
* A non-rejected paired test is not an equivalence result.
