# Phase 2.3 / 2.4 notes (EXPLORATORY, post hoc)

Commands (native, stdlib only, single process):
- `PYTHONHASHSEED=0 python3.13 experiments/readiness/p2_3_ablation.py`  (about 12 s)
- `PYTHONHASHSEED=0 python3.13 experiments/readiness/p2_4_metrics.py`   (about 10 s)

Outputs: `artifacts/readiness/P2_3_COMPONENT_ABLATION.json`, `P2_4_METRIC_ROBUSTNESS.json`; tables `reports/readiness/tables/P2_3_COMPONENT_ABLATION.md`, `P2_4_METRIC_ROBUSTNESS.md`.

Reuse: populations, bootstrap (`evaluate_v9.ci` -> `sbg.statistics.cluster_bootstrap_ci`, 2000, seed 42), paired delta (`evaluate_v9.delta`), `evaluate_v4_dev.pr_auc`, `evaluate_v9.matched_concordance`. V10 population is rebuilt with the same rule as `evaluate_v10.stage_run` (needs no edit-size). Tie variants use tuple keys (score, -label) / (score, +label) passed through the same frozen AUROC / concordance code.

Frozen reproduction (asserted before any new number): V10 A1 0.896768 [0.862918, 0.921553], PR-AUC 0.886215, zero rate 0.3464, M2 concordance 0.931034 [0.897213, 0.957295]; V9c-val A2 0.751372 [0.706258, 0.79356], concordance 0.805556, zero fraction 0.3704; component AUROCs (v3, temporal, state) equal V9_VAL / V10 artifacts incl. CIs (A15a 0.9171, A15b 0.7624). All match claims.yaml and artifacts. NO CONTRADICTIONS found.

## 2.3 What was and was not refit
Nothing refit. sbg_v5 is the fixed combiner 0.50 v3 + 0.25 temporal + 0.25 state (WEIGHT_FITTING.json M0, no fitted parameters). Check: recombination equals frozen sbg_v5 within 5e-9 with identical zero pattern. Leave-one-out drops a term, keeps other weights (renormalising is a constant scale, AUROC-invariant). Not the fitted logistic M1/M2 combiners.

## 2.4 Headline = A1 (V10 SBG V5 AUROC 0.8968). Dependence on exact zeros / ties (V10, 638 pairs)
- Exact-zero rate: 5.6% of CHANGED, 63.6% of EQUIVALENT. Cross-label tie fraction 3.6% (all both-zero).
- Ties: average 0.8968; pessimistic 0.8787 [0.842, 0.906]; optimistic 0.9148. Tie handling moves it by only about 0.018.
- Decomposition of 0.8968: 0.6005 comes from CHANGED nonzero vs EQUIVALENT exactly zero (60% of cross-label pairs, all wins); 0.0180 from both-zero ties; 0.2784 from both-nonzero pairs (34% of pairs, category AUROC 0.811); 0.021 of pairs are CHANGED-zero vs EQUIVALENT-nonzero (all losses). So about 67% of the AUROC is the zero-vs-nonzero indicator.
- Excluding exact-zero pairs (n=417: 116 EQ / 301 CH): 0.8113 [0.722, 0.879]; matched sets with both members nonzero (116 sets): 0.8434 [0.763, 0.907]. Conditioning shifts prevalence; descriptive only.
- Matched-set concordance 0.931 (ties 0.5) ranges 0.890 (pess.) to 0.972 (opt.). Zero patterns of 319 sets: EQ0/CH>0 185, both zero 18, both nonzero 116, EQ>0/CH0 0.
- AUPRC 0.886 (chance 0.500).
V9c-val (A2 0.7514): zero rate 37.0% (CH 15.3%, EQ 58.8%); pessimistic 0.706, optimistic 0.797; excluding zero pairs 0.597 [0.533, 0.667]; both-nonzero sets 0.623; concordance 0.806 (pess. 0.662, opt. 0.949); AUPRC 0.716.
sbg_state (A15a/b) is more zero-dependent: V10 0.917 -> 0.756 non-zero only; V9c-val 0.762 -> 0.600.

## 2.3 ablation (AUROC, 95% cluster CI) V9c-val / V10
Full 0.7514 / 0.8968. Single: v3 0.740 / 0.882; temporal 0.619 / 0.807; state 0.762 / 0.917.
LOO: drop v3 0.7505 / 0.9053; drop temporal 0.7571 / 0.9036; drop state 0.7362 / 0.8821.
Reading: state is the strongest single component; dropping it is the only removal that lowers AUROC on both sets (delta -0.015 both, CIs exclude 0). Dropping temporal does not hurt (V9c-val +0.006 CI [+0.0002,+0.013]; V10 +0.007 CI includes 0). The frozen equal-ish weights are not optimal on these sets, but that is observation, not a basis for change (no weights altered). Full tables with deltas in the P2_3 table.

## Contradictions with claims.yaml
None. (Claim ids checked: A1, A2, M2, A15a, A15b; ledger = my values.)
Caveat: new numbers are exploratory, share data with the frozen evaluations, and temporal/state/v3 comparisons are not corrected for multiplicity.
