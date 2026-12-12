# Phase 2.7 notes: multiplicity audit and ledger update (EXPLORATORY)

Script: `PYTHONHASHSEED=0 python3.13 experiments/readiness/p2_7_multiplicity.py` (about 7 s). Outputs: `artifacts/readiness/P2_7_multiplicity.json`, `reports/readiness/tables/P2_7_multiplicity.md`. Ledger: `python3 experiments/readiness/build_claims.py` (every value and interval read from the artifact by json_path).

## Inventory of Phase 2 analyses and treatment
- 2.1 baselines: 11 methods x 2 datasets = 22 paired-bootstrap tests, p stored (P2_1; the duplicate `SBG_V5_minus_RF_EX` rows are not counted twice). Family F2.1, Holm (frozen `sbg.statistics.holm_bonferroni`) and BH.
- 2.2 output differential: V9c-val comparison (1 test, p stored); V10 comparison is circular (labels defined by the same oracle), listed, excluded from every family.
- 2.3 ablation: 6 comparisons x 2 datasets = 12. P2_3 stored only CIs (its script dropped `p_two_sided`) and no replicates are stored anywhere, so the p-values are RE-DERIVED by re-running the identical frozen `evaluate_v9.delta` (seed 42, 2000 resamples); the script asserts delta and CI equal the stored P2_3 values before using the p. This goes slightly beyond "derive from stored replicates", and is flagged as RE-DERIVED in every row.
- 2.6: two pooled out-of-fold paired deltas (p stored), family F2.6; LOPO ranges (tau*, weights, H4 refit range, leave-one-cluster-out) are descriptive.
- 2.4, 2.9, 2.10: no tests (descriptive; 2.9 references the frozen H4 p, claims A8p/A8h). 2.5 and 2.8: CIs only. UNCORRECTED with reasons: 2.5 noise-floor flags (16 comparisons, no p or null distribution stored; SBG V5 above floor in 4 of 4 bins, smallest margin 0.194 AUROC); 2.8 CI-versus-0.5 (60 draw-configurations, only CIs stored). For 2.8 an APPROXIMATE normal screen from the stored CI (labelled approximate, not an official verdict) gives minimum z 12.7 against a Bonferroni threshold of 3.34.
- Frozen H1-H6: not recomputed (Holm already applied in evaluate_v10.py; claims A1h, A3h, A4h, A8p, A8h, A11p, A11h).

## Design decisions fixed before results were seen
Family = whole subsection pooled over datasets (F2.1 m=22, F2.3 m=12, F2.2 m=1, F2.6 m=2). Global scope = all 37 p-bearing exploratory tests (sensitivity). Alpha 0.05. Secondary view added after seeing the first results: Holm within (family, dataset); reported separately, never used to pick a verdict. Bootstrap p floor is about 0.001, so the smallest adjusted p is about m x 0.001.

## Results (raw verdict -> corrected verdict)
- F2.1: 17 of 22 raw-significant; 13 after Holm (pooled); 17 after BH. Verdicts changed by Holm: V10 M_X tuned logistic, V10 RF (R2), V9c-val M_X frozen and tuned logistic. V10 RF gap: raw p 0.0060, Holm 0.054 (pooled), 0.018 (within V10), BH 0.0094: borderline, family-dependent. V9c-val RF gap survives (Holm 0.022).
- F2.2: V9c-val output-differential minus SBG V5 raw 0.013, unchanged within family; not significant under global Holm (0.169).
- F2.3: 8 raw-significant; 6 after Holm; 7 after BH. Changed: V9c-val drop-temporal (+0.006, interval just above zero; raw 0.045, Holm 0.22) and V9c-val drop-state (raw 0.027, Holm 0.16). V10 state-alone above full V5 survives (Holm 0.018).
- F2.6: both significant (Holm 0.002).
- Global (m=37): 28 raw, 18 Holm, 27 BH.
- No disagreement between raw p < 0.05 and CI excluding zero for any test.
- UNCORRECTED families: see above. No conclusion was altered silently: every change is listed in the table (**CHANGED** markers) and in CONCLUSION_CHANGES.md.

## Ledger additions (all EXPLORATORY, NOT_REPRODUCED unless noted; source = artifacts/readiness/P2_*.json)
R1/R2 filled from P2_1 (R1 0.9472, R2 -0.0505); R1x holds the hand-typed 0.9552 (status NOT_FOUND, did not reproduce); P21*, P22*, P23.*, P24*, P25*, P26*, P28*, P29*, P210*, P71*; L1 note rewritten (state dependent, FROZEN-CODE-LIMITATION kept); AL1 added (FROZEN-CODE-LIMITATION, PENDING_GATE0).
The P2_3 ablation deltas were re-derived by P2_7 with the same code path (assert), noted in the ledger text.

## Gaps to report
- AL1 counts: the lead supplied "sort_heapsort 45 of 51 evaluated pairs differ in event count by exactly 84; res_object_pool and ds_hash_table also". No file in the repository contains these counts (searched reports/, docs/, artifacts/, experiments/, scratchpad). `docs/current/INPUT_ALIASING_DEFECT.md` states 29 of 82 variants and 8771 versus 8855 events for sort_heapsort, and says other programs were not enumerated. The counts are therefore NOT in the ledger; AL1 is a qualitative entry citing that document. If the artifact that backs the counts is added (a script plus JSON), AL1 can be given values by json_path.
- PAIR112_PROVENANCE.md was not edited (not mine); it should cite P2_10 (cold import) when next revised.
