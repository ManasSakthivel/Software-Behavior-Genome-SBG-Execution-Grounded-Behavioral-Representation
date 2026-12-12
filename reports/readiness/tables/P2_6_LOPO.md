# P2.6 leave-one-program-out and frozen-choice table (EXPLORATORY)

Source: `artifacts/readiness/P2_6_LOPO.json`; script `experiments/readiness/p2_6_lopo.py`. Refits use the frozen procedures on development data only; V10 is only scored.

## Every frozen choice and the split that fitted it

| choice | value | fitted on | file / field | evidence | LOPO |
|---|---|---|---|---|---|
| SBG V5 combiner weights 0.50 / 0.25 / 0.25 (v3 / temporal / state) | 0.50, 0.25, 0.25 | NONE (hand-set constants, never fitted) | sbg/v5/distance_v5.py lines 32-34 (V3_WEIGHT, TEMPORAL_WEIGHT, STATE_WEIGHT) | fit_weights.py M0 'V5 with its fixed weights'; WEIGHT_FITTING.json models.M0 (no weights field) | no |
| Learned alternatives M1 (3-feat) / M2 (9-feat) logistic weights | M1 [-0.269543545, -0.288363661, 1.119138078]; M2 (9 weights) in file | v6 TRAIN valid pairs (28 programs, 1033 pairs), protocol output_free_v7 | artifacts/final/WEIGHT_FITTING.json models.M1/M2 (weights_standardised, bias, feature_means, feature_stds); inputs.train_pairs | sha256 6d1e157a1a317845 | yes (section B) |
| Model selection among M0/M1/M2 | chosen_on_dev = M2 (dev AUROC M0 0.667125, M1 0.665632, M2 0.71281) | v6 DEV valid pairs (9 programs, 345 pairs) | artifacts/final/WEIGHT_FITTING.json chosen_on_dev | the `test` key is null in artifacts/final/WEIGHT_FITTING.json and absent in artifacts/paper_evidence/WEIGHT_FITTING.json: the test-stage claim_model (which would record whether M2 beat M0 under Holm) is NOT recorded in either copy; all headline numbers use M0/sbg_v5 | yes (section B) |
| tau* (v7 operating point) for SBG V5 | 0.072905 | v6 DEV valid pairs (9 programs, 345 pairs), Youden J | artifacts/final/THRESHOLD_FROZEN.json tau_star; derive_threshold.py | sha256 9dcd74eb97088bdc; dev J 0.377798 | yes (section C) |
| tau_v8 (v8 operating point) | 0.040511 | v8 DEV valid pairs (13 programs, 550 pairs) | artifacts/final/THRESHOLD_V8_FROZEN.json tau_star; experiments/final/evaluate_v8.py | tau_v8 is an operating point only; it does not affect any AUROC. | not run (operating point only; not used by V10) |
| V10 combiners M_E, M_X, M_ST, M_EX, M_EST, M_E+V5, M_E+V6, M_EX+V5, M_EX+V6, M_EX+V5+V6 (logistic, L2=1) | weights in file | v9c TRAIN matched-complete (46 programs, 1650 pairs) | artifacts/final/V10_MODELS_FROZEN.json models.*; evaluate_v10.py stage_fit | sha256 fe637cbddd023608; pinned in FREEZE_V10.json | yes, E/EX/E+V5/EX+V5 (section A) |
| Per-predictor Youden thresholds used for V10 sensitivity/specificity (e.g. sbg_v5) | sbg_v5 7.955e-05, M_EX+V5 -0.563812035 | v9c TRAIN matched-complete | artifacts/final/V10_MODELS_FROZEN.json thresholds_youden_train | evaluate_v4_dev.youden_threshold (>= rule) | yes (section A, sbg_v5 only) |
| Combiner family and feature sets (E, EX, ES, ESX ...) | pre-declared lists | n/a (design choice, declared in EVALUATION_PLAN_V9 section 5 before val/V10 scoring) | experiments/final/evaluate_v9.py MODELS; evaluate_v4_dev.py MODELS | docs/current/EVALUATION_PLAN_V9.md section 5 | no |
| Legacy tau = 0.08 (hard-negative / regression / external pilots) | 0.08 | UNKNOWN (no derivation artifact) | docs/current/THRESHOLD_PROVENANCE.md | provenance unverified | no |

## A. v9c-train LOPO (46 refits of the V10 combiners) scored on V10

Full-fit H4 point delta 0.006299 (frozen JSON 0.006299). Across 46 leave-one-program-out refits: H4 delta (M_EX+V5 minus M_EX) min -0.003626, mean 0.005399, max 0.010476; positive in 44/46. H2 delta range [0.253781, 0.254999].

| model | full-fit V10 AUROC | LOPO min | LOPO mean | LOPO max |
|---|---|---|---|---|
| M_E | 0.6160 | 0.6160 | 0.6160 | 0.6160 |
| M_EX | 0.7908 | 0.7868 | 0.7922 | 0.7974 |
| M_E+V5 | 0.8705 | 0.8698 | 0.8705 | 0.8710 |
| M_EX+V5 | 0.7971 | 0.7892 | 0.7976 | 0.7996 |

sbg_v5 Youden threshold (v9c train): frozen 7.955e-05 (recomputed match: True); LOPO range [8e-05, 0.034271]; V10 sensitivity [0.8777, 0.9436], specificity [0.6364, 0.8746].

Out-of-fold pooled on v9c train (1650 pairs, 46 programs): M_E 0.6082 [0.6019, 0.6158]; M_EX 0.6586 [0.6333, 0.6845]; M_E+V5 0.7129 [0.6954, 0.7318]; M_EX+V5 0.7383 [0.7068, 0.7663]. H4 analogue +0.0797 [+0.0602, +0.0972]; H2 analogue +0.1048 [+0.0860, +0.1229].

## B. v6-train LOPO of M1/M2 weights (28 folds), selection on v6 dev

Frozen: chosen_on_dev = M2; dev AUROC {'M0': 0.667125, 'M1': 0.665632, 'M2': 0.71281}. LOPO chosen_on_dev counts: {'M2': 28}. Dev AUROC ranges: M0 [0.667125, 0.667125]; M1 [0.663495, 0.681132]; M2 [0.6851, 0.725461].

| model | feature | full-fit weight | LOPO min | LOPO max | sign flips |
|---|---|---|---|---|---|
| M1 | sbg_v3 | -0.2695 | -0.4425 | -0.0908 | False |
| M1 | sbg_temporal | -0.2884 | -0.4543 | 0.0255 | True |
| M1 | sbg_state | 1.1191 | 0.9984 | 1.2385 | False |
| M2 | sbg_v3 | -0.3664 | -0.6154 | -0.1470 | False |
| M2 | sbg_temporal | -0.4691 | -0.6102 | -0.3051 | False |
| M2 | sbg_state | 0.8357 | 0.6129 | 0.9466 | False |
| M2 | exception_fraction | 0.0995 | -0.0605 | 0.1941 | True |
| M2 | exception_component_v3 | 0.0852 | -0.0257 | 0.3148 | True |
| M2 | exception_type_jaccard | 0.1255 | -0.0636 | 0.2308 | True |
| M2 | call_count | 0.6838 | 0.5875 | 0.7835 | False |
| M2 | n_functions | -0.2614 | -0.3763 | -0.0695 | False |
| M2 | coverage_size | 0.0242 | -0.0186 | 0.0875 | True |

Out-of-fold pooled train AUROC: M0 0.6653 [0.5987, 0.7305]; M1 0.6140 [0.5494, 0.6777]; M2 0.6124 [0.5457, 0.6806].

## C. tau* LOPO on v6 dev (9 folds)

Frozen tau* 0.072905 (recomputed 0.072905, match True). LOPO tau range [0.065198, 0.082132], mean 0.073074. Frozen bootstrap diagnostic 2.5-97.5%: [0.031258, 0.089592].
Pooled held-out TPR 0.5385 / FPR 0.1958 versus in-sample [0.557692, 0.179894]. On V10 (context only): TPR range [0.8182, 0.8495], FPR range [0.1003, 0.1034]; at the frozen tau* TPR/FPR [0.8307, 0.1003].

| held-out program | tau | held-out TPR | held-out FPR | V10 TPR | V10 FPR |
|---|---|---|---|---|---|
| api_event_bus | 0.072905 | 0.25 | 0.2174 | 0.8307 | 0.1003 |
| ds_stack_queue | 0.082132 | 0.2917 | 0.2105 | 0.8182 | 0.1003 |
| err_circuit_breaker | 0.072905 | None | 0.1579 | 0.8307 | 0.1003 |
| file_csv_aggregator | 0.072905 | 0.0 | 0.0476 | 0.8307 | 0.1003 |
| fsm_parser_state | 0.072905 | 0.5417 | 0.2778 | 0.8307 | 0.1003 |
| graph_connected_components | 0.065198 | 0.6667 | 0.24 | 0.8495 | 0.1034 |
| res_cache_ttl | 0.072905 | 0.6296 | 0.1765 | 0.8307 | 0.1003 |
| sort_quicksort | 0.072905 | 1.0 | 0.2727 | 0.8307 | 0.1003 |
| str_run_length_encode | 0.072905 | 0.5714 | 0.16 | 0.8307 | 0.1003 |

## D. V10 leave-one-cluster-out, no refit (protocol section 3 sensitivity)

| quantity | min | mean | max |
|---|---|---|---|
| sbg_v5 | 0.892167 | 0.896758 | 0.906182 |
| edit | 0.613311 | 0.616105 | 0.619282 |
| M_EX | 0.781228 | 0.790811 | 0.814567 |
| M_EX+V5 | 0.787422 | 0.797112 | 0.842783 |
| H4_point_delta | -0.001372 | 0.006302 | 0.034283 |
