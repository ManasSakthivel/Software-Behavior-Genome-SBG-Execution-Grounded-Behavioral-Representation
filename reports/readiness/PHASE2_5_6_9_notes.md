# Phase 2.5 / 2.6 / 2.9 notes (all EXPLORATORY)

Environment: `PYTHONHASHSEED=0 python3.13 -B` (stdlib only), seed 42, 2000 program-cluster resamples, frozen implementations imported read-only
(`evaluate_v9/v10/v4_dev`, `fit_weights`, `derive_threshold`, `audit_recompute.EDIT_BINS`, `sbg.statistics`). No frozen file written.
Every script first reproduces the frozen numbers (asserts) before computing anything new.

## Commands and runtimes
- 2.5: `python3.13 -B experiments/readiness/p2_5_edit_size.py` (23 s) -> `artifacts/readiness/P2_5_EDIT_SIZE.json`, `reports/readiness/tables/P2_5_EDIT_SIZE.md`
- 2.6: `p2_6_lopo.py fits 0` and `fits 1` in parallel (2 processes, ~16 min each; 246 fits incl. 6 full-data reproductions, checkpointed in `artifacts/readiness/P2_6_fits_shard{0,1}.json`), then `p2_6_lopo.py report` (14 s) -> `P2_6_LOPO.json`, `P2_6_LOPO.md`
- 2.9: `p2_9_power.py` (~2 min) -> `P2_9_POWER.json`, `P2_9_POWER.md`

## Key results
2.5 (V10, 638 pairs, 319 sets, 19 programs): exact-edit-stratified SBG V5 AUROC 0.8749 [0.8242, 0.9107] (frozen point 0.874898 reproduced; edit 0.5);
balanced resample 0.8825 [0.8397, 0.9201]; section-6 bins 1-4 (bins 0 has no CHANGED, bin 5 empty): SBG above noise p95 in all four (bin1 0.816, bin2 0.961, bin3 0.878, bin4 0.878).
Larger-variant fact: 292/319 strictly larger = 91.5% [87.9, 94.7], 25 equal, 2 smaller; ties-half concordance 0.9545.
The matrix "92%" is integer rounding of 91.54%; ledger A7/M1 value 91.5% reproduced. Not a contradiction.

2.6: all full-data refits reproduce `V10_MODELS_FROZEN.json` and `WEIGHT_FITTING.json` exactly; tau* 0.072905 reproduced.
- V10 combiners, 46 LOPO refits on v9c train: H4 point delta -0.0036 to +0.0105 (full 0.0063), positive in 44/46; M_EX AUROC 0.787-0.797.
- sbg_v5 Youden threshold (v9c train) 7.955e-05 is unstable under LOPO (range 8e-05 to 0.034); V10 sensitivity 0.878-0.944, specificity 0.636-0.875.
- v6 M1/M2: dev selection picks M2 in 28/28 folds (as frozen), but out-of-fold train AUROC is M0 0.665, M1 0.614, M2 0.612 (learned weights do not generalise); several M1/M2 weights change sign.
- tau* LOPO (9 dev programs): 0.0652-0.0821; pooled held-out TPR/FPR 0.539/0.196 vs in-sample 0.558/0.180.
- V10 leave-one-cluster-out (no refit): SBG V5 0.892-0.906; H4 point delta -0.001 to +0.034.
- Provenance findings: V5 weights 0.50/0.25/0.25 are hand-set (`sbg/v5/distance_v5.py` 32-34), never fitted; `WEIGHT_FITTING.json` has `test: null` (artifacts/final) and no `test` key (paper_evidence copy), so the Holm-based claim_model decision is not recorded. The existing `INCREMENTAL_CONTRIBUTION_ANALYSIS_lopo.json` does LOPO refits *within V10 itself* (out-of-fold on V10), which differs from my development-data-only refits.

2.9: H4 (V10) = AUROC(M_EX+V5) - AUROC(M_EX), two-sided paired cluster bootstrap, Holm over H1-H6 (`evaluate_v10.py` docstring, pinned by `FREEZE_V10.json`; the preregistration document has no H4; V9's H4 is a different test on 11 programs). Bootstrap SE 0.0357. Analytic MDE (80% power): 0.100 at alpha 0.05, 0.124 at alpha 0.05/6. Observed 95% CI [-0.069, 0.068] excludes |delta| >= ~0.07 (Holm-level interval [-0.101, 0.076] excludes >= 0.10 only); it does NOT exclude the dev/val H4 values 0.019/0.021. The simulation (injected homogeneous signal) is optimistic (estimator sd 0.007-0.015 vs observed SE 0.036) and is reported only as a lower bound.

## Contradictions with claims.yaml
None. Recomputed values match the ledger at its precision: A7 0.616046 / 91.5%, A8 0.006299 [-0.068992, 0.068029], 0.875 stratified, M_EX 0.791, M2 concordance 0.9310/edit 0.9545.
