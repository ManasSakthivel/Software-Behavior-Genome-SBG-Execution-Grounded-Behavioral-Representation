# P2.5 edit-size robustness on V10 (EXPLORATORY)

Source: `artifacts/readiness/P2_5_EDIT_SIZE.json` (script `experiments/readiness/p2_5_edit_size.py`). 638 pairs, 319 matched sets, 19 programs; program-cluster bootstrap, seed 42, 2000 resamples.

## Exact edit-size-stratified AUROC with 95% cluster CI (the frozen output has the point estimate only)

| predictor | stratified AUROC | 95% CI | comparisons |
|---|---|---|---|
| sbg_v5 | 0.8749 | [0.8242, 0.9107] | 8605 |
| sbg_v6 | 0.8737 | [0.8250, 0.9077] | 8605 |
| sbg_state | 0.8873 | [0.8513, 0.9167] | 8605 |
| exception_fraction | 0.6821 | [0.6077, 0.7591] | 8605 |
| call_count | 0.6884 | [0.5818, 0.7976] | 8605 |
| coverage_size | 0.7359 | [0.6618, 0.8077] | 8605 |
| static_ast | 0.4041 | [0.3607, 0.4572] | 8605 |
| static_token | 0.4536 | [0.4021, 0.5053] | 8605 |
| edit | 0.5000 | [0.5000, 0.5000] | 8605 |

## Pair-level edit-size-balanced resample

Rule: program-cluster resample, then per exact edit value subsample larger class to smaller class size (no replacement); seed 42, 2000. Mean pairs kept per replicate 391.0 (min 282), mean programs 12.2.

| predictor | mean AUROC | 95% interval |
|---|---|---|
| sbg_v5 | 0.8825 | [0.8397, 0.9201] |
| sbg_v6 | 0.8852 | [0.8449, 0.9213] |
| sbg_state | 0.9039 | [0.8701, 0.9374] |
| exception_fraction | 0.7007 | [0.6295, 0.7754] |
| call_count | 0.7013 | [0.5941, 0.8076] |
| coverage_size | 0.7345 | [0.6595, 0.8040] |
| static_ast | 0.4660 | [0.4326, 0.4972] |
| static_token | 0.4897 | [0.4498, 0.5254] |
| edit | 0.5000 | [0.5000, 0.5000] |

## Section-6 edit-size bins (>=10 pairs, both labels)

| bin | range | n (CH/EQ) | programs | SBG V5 AUROC [95% CI] | noise p95 | above floor | edit AUROC |
|---|---|---|---|---|---|---|---|
| 0 | 0-2 | 66 (0/66) | 19 | not reported | | | |
| 1 | 3-5 | 133 (81/52) | 19 | 0.8164 [0.7361, 0.8753] | 0.6081 | True | 0.5494 |
| 2 | 6-10 | 243 (114/129) | 19 | 0.9608 [0.9352, 0.9835] | 0.5711 | True | 0.4998 |
| 3 | 11-20 | 153 (102/51) | 19 | 0.8779 [0.8090, 0.9380] | 0.5977 | True | 0.4124 |
| 4 | 21-40 | 43 (22/21) | 17 | 0.8777 [0.7463, 1.0000] | 0.6840 | True | 0.7175 |
| 5 | 41-inf | 0 (0/0) | 0 | not reported | | | |

## Matched sets with equal edit size

25 sets, 14 programs; SBG V5 pooled AUROC 0.9168 [0.8116, 0.9819]; within-set concordance 0.9600. Small n.

## Larger-variant fact (ledger A7 / M1)

Of 319 matched sets the CHANGED variant has a strictly larger canonical edit in 292 (91.5%, 95% CI [87.9, 94.7]), an equal edit in 25 (7.8%), a smaller edit in 2. Ties-as-half concordance 0.9545 (frozen 0.954545). Mean edit difference 1.928.

The ledger value 91.5% (frozen `fraction_sets_changed_edit_gt_equivalent_edit` = 0.9154) is reproduced; the matrix '92%' is the integer rounding of the same fraction (91.54%).
