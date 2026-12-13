# P2.7 Multiplicity audit (EXPLORATORY)

Two-sided paired program-cluster bootstrap p-values (seed 42, 2000 resamples; floor about 0.001). Holm via the frozen `sbg.statistics.holm_bonferroni`; BH step-up written in the script. Verdicts at alpha 0.05. `family` = within-section family; `global` = Holm / BH over all tests listed below. Frozen H1-H6 are not recomputed (Holm already applied in `evaluate_v10.py`).

## Inventory

| section | artifact | analyses | inferential tests | treatment |
|---|---|---|---|---|
| 2.1 | `P2_1_baselines.json` | 11 baselines x 2 datasets (SBG V5 minus method, paired cluster bootstrap) | 22 | Holm + BH over all 22 (F2.1); per-dataset view secondary |
| 2.2 | `P2_2_output_diff.json` | output-differential oracle minus SBG V5 on V9c-val and V10 | 1 | F2.2 contains V9c-val only; V10 delta is circular (the oracle defines the labels), listed but excluded from correction |
| 2.3 | `P2_3_COMPONENT_ABLATION.json` | 3 single components + 3 leave-one-out x 2 datasets, each minus full V5 | 12 | Holm + BH over 12 (F2.3) with RE-DERIVED p |
| 2.4 | `P2_4_METRIC_ROBUSTNESS.json` | tie handling, zero-score decomposition, zero exclusion, AUPRC, concordance for 4 scores x 2 datasets | 0 | descriptive; no tests |
| 2.5 | `P2_5_EDIT_SIZE.json` | exact edit-size stratification, balanced resample, section-6 bins vs noise floor, larger-variant fraction | 0 | CIs only; noise-floor flags UNCORRECTED (no p stored) |
| 2.6 | `P2_6_LOPO.json` | LOPO refits of combiners / weights / tau*, leave-one-cluster-out, 2 pooled out-of-fold paired deltas | 2 | Holm + BH over the 2 p-values (F2.6); ranges descriptive |
| 2.8 | `P2_8_input_sufficiency.json` | label flip vs k, AUROC vs k (two label schemes) x 5 draws | 0 | descriptive curves; CI-vs-0.5 screening UNCORRECTED (CIs only) |
| 2.9 | `P2_9_POWER.json` | minimum detectable effect, interval exclusions, simulation for the frozen H4 test | 0 | no new test; frozen H4 p referenced (A8p, A8h) |
| 2.10 | `P2_10_*.json` | runtime harvest, synthetic grid, sampled programs, interpreter follow-up, log-log fits | 0 | descriptive |
| frozen | `V10_INDEPENDENT_EVALUATION.json / V9_VAL_EVALUATION.json` | H1-H6 (preregistered) | 6 | Holm already applied in evaluate_v10.py; referenced only (A1h, A3h, A4h, A8h, A11h) |

## Per-comparison verdicts (raw vs Holm-family vs BH-family vs Holm-global)

| comparison | dataset | delta | 95% CI | p raw | p Holm (fam) | p Holm (fam, within dataset) | p BH (fam) | p Holm (glob) | raw verdict | Holm family | BH family | Holm global | p source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.1/V10/edit_size_forward | V10 | +0.2807 | [+0.2435, +0.3081] | 0.0010 | 0.0220 | 0.0110 | 0.0024 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.1/V10/edit_size_reversed | V10 | +0.5128 | [+0.4806, +0.5401] | 0.0010 | 0.0220 | 0.0110 | 0.0024 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.1/V10/M_X_frozen_logistic | V10 | +0.1039 | [+0.0308, +0.1826] | 0.0040 | 0.0400 | 0.0160 | 0.0068 | 0.0680 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | not significant **CHANGED** | stored |
| 2.1/V10/M_EX_frozen_logistic | V10 | +0.1060 | [+0.0327, +0.1859] | 0.0030 | 0.0330 | 0.0150 | 0.0055 | 0.0570 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | not significant **CHANGED** | stored |
| 2.1/V10/M_X_tuned_logistic | V10 | +0.0760 | [+0.0161, +0.1418] | 0.0100 | 0.0800 | 0.0200 | 0.0137 | 0.1499 | SIGNIFICANT (+) | not significant **CHANGED** | SIGNIFICANT (+) | not significant **CHANGED** | stored |
| 2.1/V10/M_EX_tuned_logistic | V10 | +0.0917 | [+0.0346, +0.1539] | 0.0020 | 0.0260 | 0.0140 | 0.0040 | 0.0460 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.1/V10/RF_X_tuned | V10 | -0.0124 | [-0.0428, +0.0249] | 0.4528 | 1.0000 | 0.4528 | 0.4981 | 1.0000 | not significant | not significant | not significant | not significant | stored |
| 2.1/V10/RF_EX_tuned | V10 | -0.0505 | [-0.0836, -0.0170] | 0.0060 | 0.0540 | 0.0180 | 0.0094 | 0.0960 | SIGNIFICANT (-) | not significant **CHANGED** | SIGNIFICANT (-) | not significant **CHANGED** | stored |
| 2.1/V10/token_bag | V10 | +0.3152 | [+0.2754, +0.3430] | 0.0010 | 0.0220 | 0.0110 | 0.0024 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.1/V10/structural_AST_distance | V10 | +0.3053 | [+0.2636, +0.3348] | 0.0010 | 0.0220 | 0.0110 | 0.0024 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.1/V10/SBG_V5_state_only | V10 | -0.0203 | [-0.0387, -0.0069] | 0.0020 | 0.0260 | 0.0140 | 0.0040 | 0.0460 | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | stored |
| 2.1/V9c-val/edit_size_forward | V9c-val | +0.1402 | [+0.0922, +0.1802] | 0.0010 | 0.0220 | 0.0110 | 0.0024 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.1/V9c-val/edit_size_reversed | V9c-val | +0.3625 | [+0.3195, +0.4075] | 0.0010 | 0.0220 | 0.0110 | 0.0024 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.1/V9c-val/M_X_frozen_logistic | V9c-val | +0.0841 | [+0.0152, +0.1654] | 0.0100 | 0.0800 | 0.0600 | 0.0137 | 0.1499 | SIGNIFICANT (+) | not significant **CHANGED** | SIGNIFICANT (+) | not significant **CHANGED** | stored |
| 2.1/V9c-val/M_EX_frozen_logistic | V9c-val | +0.0611 | [-0.0105, +0.1441] | 0.1119 | 0.4478 | 0.3358 | 0.1296 | 0.6717 | not significant | not significant | not significant | not significant | stored |
| 2.1/V9c-val/M_X_tuned_logistic | V9c-val | +0.0622 | [+0.0095, +0.1240] | 0.0160 | 0.0960 | 0.0800 | 0.0207 | 0.1919 | SIGNIFICANT (+) | not significant **CHANGED** | SIGNIFICANT (+) | not significant **CHANGED** | stored |
| 2.1/V9c-val/M_EX_tuned_logistic | V9c-val | +0.0479 | [-0.0047, +0.1090] | 0.0830 | 0.4148 | 0.3318 | 0.1014 | 0.6637 | not significant | not significant | not significant | not significant | stored |
| 2.1/V9c-val/RF_X_tuned | V9c-val | +0.0041 | [-0.0335, +0.0406] | 0.7946 | 1.0000 | 0.9855 | 0.7946 | 1.0000 | not significant | not significant | not significant | not significant | stored |
| 2.1/V9c-val/RF_EX_tuned | V9c-val | -0.0921 | [-0.1358, -0.0504] | 0.0010 | 0.0220 | 0.0110 | 0.0024 | 0.0370 | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | stored |
| 2.1/V9c-val/token_bag | V9c-val | +0.1870 | [+0.1389, +0.2270] | 0.0010 | 0.0220 | 0.0110 | 0.0024 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.1/V9c-val/structural_AST_distance | V9c-val | +0.1544 | [+0.1089, +0.1884] | 0.0010 | 0.0220 | 0.0110 | 0.0024 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.1/V9c-val/SBG_V5_state_only | V9c-val | -0.0110 | [-0.0404, +0.0240] | 0.4928 | 1.0000 | 0.9855 | 0.5162 | 1.0000 | not significant | not significant | not significant | not significant | stored |
| 2.2/V9c-val/out_diff | V9c-val | +0.0452 | [+0.0111, +0.0806] | 0.0130 | 0.0130 | 0.0130 | 0.0130 | 0.1689 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | not significant **CHANGED** | stored |
| 2.3/V9c-val/single_v3 | V9c-val | -0.0115 | [-0.0219, +0.0002] | 0.0560 | 0.2249 | 0.1799 | 0.0746 | 0.5037 | not significant | not significant | not significant | not significant | RE-DERIVED |
| 2.3/V9c-val/single_temporal | V9c-val | -0.1325 | [-0.1766, -0.0802] | 0.0010 | 0.0120 | 0.0060 | 0.0040 | 0.0370 | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | RE-DERIVED |
| 2.3/V9c-val/single_state | V9c-val | +0.0110 | [-0.0240, +0.0404] | 0.4928 | 0.9855 | 0.9855 | 0.5375 | 1.0000 | not significant | not significant | not significant | not significant | RE-DERIVED |
| 2.3/V9c-val/loo_drop_v3(temporal+state) | V9c-val | -0.0009 | [-0.0289, +0.0227] | 0.9985 | 0.9985 | 0.9985 | 0.9985 | 1.0000 | not significant | not significant | not significant | not significant | RE-DERIVED |
| 2.3/V9c-val/loo_drop_temporal(v3+state) | V9c-val | +0.0057 | [+0.0002, +0.0133] | 0.0450 | 0.2249 | 0.1799 | 0.0675 | 0.4498 | SIGNIFICANT (+) | not significant **CHANGED** | not significant | not significant **CHANGED** | RE-DERIVED |
| 2.3/V9c-val/loo_drop_state(v3+temporal) | V9c-val | -0.0152 | [-0.0261, -0.0021] | 0.0270 | 0.1619 | 0.1349 | 0.0463 | 0.2969 | SIGNIFICANT (-) | not significant **CHANGED** | SIGNIFICANT (-) | not significant **CHANGED** | RE-DERIVED |
| 2.3/V10/single_v3 | V10 | -0.0150 | [-0.0268, -0.0053] | 0.0010 | 0.0120 | 0.0060 | 0.0040 | 0.0370 | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | RE-DERIVED |
| 2.3/V10/single_temporal | V10 | -0.0898 | [-0.1539, -0.0318] | 0.0020 | 0.0180 | 0.0080 | 0.0048 | 0.0460 | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | RE-DERIVED |
| 2.3/V10/single_state | V10 | +0.0203 | [+0.0069, +0.0387] | 0.0020 | 0.0180 | 0.0080 | 0.0048 | 0.0460 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | RE-DERIVED |
| 2.3/V10/loo_drop_v3(temporal+state) | V10 | +0.0085 | [+0.0027, +0.0158] | 0.0030 | 0.0210 | 0.0080 | 0.0060 | 0.0570 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | not significant **CHANGED** | RE-DERIVED |
| 2.3/V10/loo_drop_temporal(v3+state) | V10 | +0.0068 | [-0.0008, +0.0186] | 0.0890 | 0.2669 | 0.0890 | 0.1067 | 0.6637 | not significant | not significant | not significant | not significant | RE-DERIVED |
| 2.3/V10/loo_drop_state(v3+temporal) | V10 | -0.0146 | [-0.0237, -0.0059] | 0.0010 | 0.0120 | 0.0060 | 0.0040 | 0.0370 | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | SIGNIFICANT (-) | RE-DERIVED |
| 2.6/H2_analogue_E+V5_minus_E | v9c-train out-of-fold (46 programs) | +0.1048 | [+0.0860, +0.1229] | 0.0010 | 0.0020 | 0.0020 | 0.0010 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |
| 2.6/H4_analogue_EX+V5_minus_EX | v9c-train out-of-fold (46 programs) | +0.0797 | [+0.0602, +0.0972] | 0.0010 | 0.0020 | 0.0020 | 0.0010 | 0.0370 | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | SIGNIFICANT (+) | stored |

## Family summary

| family | m | raw significant | Holm significant | BH significant | changed by Holm (pooled family) | changed by Holm within dataset only |
|---|---|---|---|---|---|---|
| F2.1 baseline comparison | 22 | 17 | 13 | 17 | 2.1/V10/M_X_tuned_logistic, 2.1/V10/RF_EX_tuned, 2.1/V9c-val/M_X_frozen_logistic, 2.1/V9c-val/M_X_tuned_logistic | 2.1/V9c-val/M_X_frozen_logistic, 2.1/V9c-val/M_X_tuned_logistic |
| F2.2 output differential | 1 | 1 | 1 | 1 | none | none |
| F2.3 component ablation | 12 | 8 | 6 | 7 | 2.3/V9c-val/loo_drop_temporal(v3+state), 2.3/V9c-val/loo_drop_state(v3+temporal) | 2.3/V9c-val/loo_drop_temporal(v3+state), 2.3/V9c-val/loo_drop_state(v3+temporal) |
| F2.6 LOPO refit analogues | 2 | 2 | 2 | 2 | none | none |
| GLOBAL | 37 | 28 | 18 | 27 | 2.1/V10/M_X_frozen_logistic, 2.1/V10/M_EX_frozen_logistic, 2.1/V10/M_X_tuned_logistic, 2.1/V10/RF_EX_tuned, 2.1/V9c-val/M_X_frozen_logistic, 2.1/V9c-val/M_X_tuned_logistic, 2.2/V9c-val/out_diff, 2.3/V9c-val/loo_drop_temporal(v3+state), 2.3/V9c-val/loo_drop_state(v3+temporal), 2.3/V10/loo_drop_v3(temporal+state) | none |

## Not corrected

| family | status | comparisons | reason | result |
|---|---|---|---|---|
| F2.5 edit-size bins vs noise floor | UNCORRECTED | 16 | each flag is a 'point AUROC above the 95th percentile of a noise distribution' check; no p-value and no replicates are stored in P2_5, and the null distribution is not stored, so no p-value can be derived without re-running a permutation analysis not specified here | SBG V5 above its noise floor in 4 of 4 reported bins; forward edit size above its noise floor in 2 of 4 |
| F2.8 AUROC vs k, CI excludes 0.5 | UNCORRECTED | 60 | only per-draw 95% CIs are stored (P2_8 auroc_per_config); no p-value and no bootstrap replicates are stored, and the script does not re-derive them; label-flip rates and AUROC-vs-k are descriptive curves, not tests | SBG V5 CI excludes 0.5 in every one of 60 draw-configurations (both label schemes) |
| F2.4 tie / zero sensitivity | DESCRIPTIVE (no tests) | 0 | descriptive recomputations of the headline under pessimistic / optimistic tie rules and zero exclusion; no hypothesis test, no p-value |  |
| F2.9 power / minimum detectable effect | DESCRIPTIVE (no tests) | 0 | no new test: the only p-value in P2_9 is the frozen H4 test (claims A8p, A8h; Holm over H1-H6 already applied in evaluate_v10.py), referenced not recomputed |  |
| F2.10 runtime scaling | DESCRIPTIVE (no tests) | 0 | descriptive timings and log-log fits (R^2); no hypothesis test |  |
| F2.6b LOPO ranges (tau*, weights, H4 refit range, leave-one-cluster-out) | DESCRIPTIVE (no tests) | 0 | ranges of refits; descriptive stability checks, no p-value (the two pooled out-of-fold p-values are in family F2.6) |  |

Excluded as circular: 2.2 V10 output-differential minus SBG V5 (delta +0.1032); labels are defined by the same oracle.
Raw p versus CI-excludes-zero disagreements: none.

