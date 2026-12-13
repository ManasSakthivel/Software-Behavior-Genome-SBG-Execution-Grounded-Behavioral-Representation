# CLAIMS ledger

Generated from `claims.yaml` by `experiments/readiness/build_claims.py`. Do not edit by hand.
Every number is read from the cited artifact; NOT_FOUND means no computed artifact contains it.
Negative results stay in this main table. `reproduction_status`: PENDING_GATE0 = depends on the published protocol / v6-v8 reproduction;
AUDIT_REDERIVED = point value among the numbers re-derived (claim AUD1) in `INCREMENTAL_CONTRIBUTION_ANALYSIS_main.json` (S1_verification); NOT_REPRODUCED = otherwise.

| ID | Claim | Value | CI | Dataset | Metric | Status | Source | Reproduction |
|---|---|---|---|---|---|---|---|---|
| A1 | SBG V5 separates behaviour-changing from behaviour-preserving transformations above chance (H1) | 0.8968 | [0.8629, 0.9216] | V10 (638 pairs, 19 programs) | AUROC (cluster bootstrap 95% CI) | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | AUDIT_REDERIVED |
| A2 | SBG V5 above chance on the validation split | 0.7514 | [0.7063, 0.7936] | V9c-val (432 pairs, 11 programs) | AUROC | FROZEN | `artifacts/paper_evidence/V9_VAL_EVALUATION.json` | AUDIT_REDERIVED |
| A3 | Adding SBG V5 to edit size changes AUROC (H2: E+V5 minus E) | 0.2545 | [0.2178, 0.2851] | V10 | paired AUROC delta | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | AUDIT_REDERIVED |
| A4 | SBG V5 versus forward edit size alone (H3: V5 minus edit) | 0.2807 | [0.2435, 0.3081] | V10 | paired AUROC delta | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | AUDIT_REDERIVED |
| A5 | Discrimination persists with edit size exactly matched (stratified AUROC) | 0.8749 | - | V10 | edit-size-exact stratified AUROC (SBG V5) | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A5b | Forward edit-size AUROC within the edit-size-exact stratification (chance by construction) | 0.5000 | - | V10 | AUROC (edit size, exact stratification) | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A6 | Edit-size/label confound in V8 benchmark: reversed edit-size AUROC exceeds SBG V5 | 0.8759 | [0.8588, 0.8917] | V8 test (956 pairs, 22 programs) | AUROC of reversed edit size | NEGATIVE | `artifacts/paper_evidence/V8_TEST_EVALUATION.json` | PENDING_GATE0 |
| A6b | SBG V5 on V8 test (compare with reversed edit size, A6) | 0.6937 | [0.6593, 0.7266] | V8 test | AUROC | NEGATIVE | `artifacts/paper_evidence/V8_TEST_EVALUATION.json` | PENDING_GATE0 |
| A7 | Forward edit-size AUROC on V10 (confound reduced, not removed) | 0.6160 | [0.6063, 0.6275] | V10 | AUROC (forward edit size) | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | AUDIT_REDERIVED |
| A8 | H4 null: no statistically established gain from adding SBG V5 to edit size + execution statistics (V10) | 0.0063 | [-0.0690, 0.0680] | V10 | paired AUROC delta (EX+V5 minus EX) | NEGATIVE | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | AUDIT_REDERIVED |
| A8b | H4 null on the validation split | 0.0210 | [-0.0054, 0.0481] | V9c-val | paired AUROC delta (ESX minus EX) | NEGATIVE | `artifacts/paper_evidence/V9_VAL_EVALUATION.json` | AUDIT_REDERIVED |
| A9 | Execution statistics (M_EX) from the same traces: frozen-model AUROC | 0.7908 | [0.7176, 0.8506] | V10 | AUROC (M_EX) | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | AUDIT_REDERIVED |
| A9b | Execution statistics with leave-one-program-out refit (LOPO M_EX) | 0.8850 | [0.8497, 0.9169] | V10 | AUROC (LOPO M_EX) | EXPLORATORY | `artifacts/paper_evidence/INCREMENTAL_CONTRIBUTION_ANALYSIS_lopo.json` | NOT_REPRODUCED |
| A10 | SBG V5 alone minus frozen M_EX (nominally better) | 0.1060 | [0.0327, 0.1859] | V10 | paired AUROC delta | EXPLORATORY | `artifacts/paper_evidence/V10_POSTHOC_SUPPLEMENT.json` | NOT_REPRODUCED |
| A10b | SBG V5 alone minus LOPO M_EX (V10): interval includes zero | 0.0118 | [-0.0129, 0.0327] | V10 | paired AUROC delta | EXPLORATORY | `artifacts/paper_evidence/INCREMENTAL_CONTRIBUTION_ANALYSIS_lopo.json` | NOT_REPRODUCED |
| A10c | SBG V5 alone minus LOPO M_EX (V9c-val) | 0.0936 | [0.0507, 0.1314] | V9c-val | paired AUROC delta | EXPLORATORY | `artifacts/paper_evidence/INCREMENTAL_CONTRIBUTION_ANALYSIS_lopo.json` | NOT_REPRODUCED |
| A11 | V6 is not shown to improve on V5 (H5: V6 minus V5) | 0.0029 | [0.0003, 0.0060] | V10 | paired AUROC delta | NEGATIVE | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | AUDIT_REDERIVED |
| A12 | Value-only mutations (SC-6): SBG V5 scores exactly 0 on this share of CHANGED pairs | 0.7391 | - | V10 SC-6 CHANGED pairs (n=23) | exact-zero rate of SBG V5 | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A13a | BugsInPy rescored, all pairs (real bugs) | 0.4159 | [0.3223, 0.5144] | BugsInPy | AUROC (SBG V5) | NEGATIVE | `artifacts/paper_evidence/EXTERNAL_RESCORE_V8.json` | PENDING_GATE0 |
| A13b | BugsInPy rescored, excluding SP-2 | 0.4970 | [0.4023, 0.5956] | BugsInPy | AUROC (SBG V5) | NEGATIVE | `artifacts/paper_evidence/EXTERNAL_RESCORE_V8.json` | PENDING_GATE0 |
| A13c | QuixBugs (canonical inputs) rescored, all pairs | 0.3842 | [0.2847, 0.4899] | QuixBugs canonical | AUROC (SBG V5) | NEGATIVE | `artifacts/paper_evidence/EXTERNAL_RESCORE_V8.json` | PENDING_GATE0 |
| A13d | QuixBugs (canonical inputs) rescored, excluding SP-2 | 0.4444 | [0.3553, 0.5385] | QuixBugs canonical | AUROC (SBG V5) | NEGATIVE | `artifacts/paper_evidence/EXTERNAL_RESCORE_V8.json` | PENDING_GATE0 |
| A13e | BugsInPy: real-bug pairs (41 evaluated) on which SBG V5 scores exactly 0 | 26 | - | BugsInPy (41 real-bug pairs, 147 pairs, 39 bugs) | count of real-bug pairs with SBG V5 exactly 0 | NEGATIVE | `artifacts/paper_evidence/EXTERNAL_RESCORE_V8.json` | PENDING_GATE0 |
| A1h | Holm-adjusted p-value, H1 (V10) | 0.0030 | - | V10 | Holm-adjusted p | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A3h | Holm-adjusted p-value, H2 (V10) | 0.0050 | - | V10 | Holm-adjusted p | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A4h | Holm-adjusted p-value, H3 (V10) | 0.0050 | - | V10 | Holm-adjusted p | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A8p | Raw p-value, H4 (V10): not rejected | 0.8086 | - | V10 | raw p | NEGATIVE | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A8h | Holm-adjusted p-value, H4 (V10): not rejected | 1.0000 | - | V10 | Holm-adjusted p | NEGATIVE | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A8bp | Raw p-value, H4 on the validation split: not rejected | 0.1169 | - | V9c-val | raw p | NEGATIVE | `artifacts/paper_evidence/V9_VAL_EVALUATION.json` | NOT_REPRODUCED |
| A11p | Raw p-value, H5 (V6 minus V5, V10): not rejected after correction | 0.0300 | - | V10 | raw p | NEGATIVE | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A11h | Holm-adjusted p-value, H5 (V6 minus V5, V10): not rejected | 0.0900 | - | V10 | Holm-adjusted p | NEGATIVE | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A14a | Review-effort fraction needed for 80% recall, SBG V5 order (V10) | 0.4470 | - | V10 | fraction of list reviewed for 80% recall | EXPLORATORY | `artifacts/paper_evidence/PRACTICAL_SIGNIFICANCE_ANALYSIS.json` | NOT_REPRODUCED |
| A14b | Review-effort fraction for 80% recall, edit-size order (V10) | 0.7253 | - | V10 | fraction of list reviewed for 80% recall | EXPLORATORY | `artifacts/paper_evidence/PRACTICAL_SIGNIFICANCE_ANALYSIS.json` | NOT_REPRODUCED |
| A14c | Paired difference in effort for 80% recall, SBG V5 minus edit (V10) | -0.2783 | [-0.3091, -0.2436] | V10 | paired delta in review fraction | EXPLORATORY | `artifacts/paper_evidence/PRACTICAL_SIGNIFICANCE_ANALYSIS.json` | NOT_REPRODUCED |
| A14d | Review-effort fraction for 80% recall, SBG V5 order (V9c-val) | 0.6060 | - | V9c-val | fraction of list reviewed for 80% recall | EXPLORATORY | `artifacts/paper_evidence/PRACTICAL_SIGNIFICANCE_ANALYSIS.json` | NOT_REPRODUCED |
| A14e | Review-effort fraction for 80% recall, edit-size order (V9c-val) | 0.7165 | - | V9c-val | fraction of list reviewed for 80% recall | EXPLORATORY | `artifacts/paper_evidence/PRACTICAL_SIGNIFICANCE_ANALYSIS.json` | NOT_REPRODUCED |
| A15a | State-transition component alone (V10) | 0.9171 | [0.8933, 0.9379] | V10 | AUROC (sbg_state) | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| A15b | State-transition component alone (V9c-val) | 0.7624 | [0.6977, 0.8079] | V9c-val | AUROC (sbg_state) | FROZEN | `artifacts/paper_evidence/V9_VAL_EVALUATION.json` | NOT_REPRODUCED |
| A16 | The COBOL corpus provided no evaluation (no COBOL AUROC exists) | null | - | COBOLSRC (95 files) | none | QUALITATIVE | `artifacts/paper_evidence/COBOL_EVALUATION_REPORT.md` | NOT_REPRODUCED |
| AUD1 | Audit of frozen numbers: number of checks in S1_verification (42 checks) | 42 | - | S1_verification (42 checks) | count of checks | FROZEN | `artifacts/paper_evidence/INCREMENTAL_CONTRIBUTION_ANALYSIS_main.json` | NOT_REPRODUCED |
| AUD2 | Audit of frozen numbers: mismatches in S1_verification | 0 | - | S1_verification (42 checks) | count of mismatches | FROZEN | `artifacts/paper_evidence/INCREMENTAL_CONTRIBUTION_ANALYSIS_main.json` | NOT_REPRODUCED |
| R1 | Random-forest baseline (tuned on development programs, execution statistics plus edit size) AUROC on V10 | 0.9472 | [0.9210, 0.9678] | V10 (638 pairs, 19 programs) | AUROC (random forest, cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_1_baselines.json` | NOT_REPRODUCED |
| R1x | Hand-typed random-forest V10 value in the external-matrix generator: not computed by any script and not reproduced by R1 | 0.9552 | - | V10 | AUROC (hand-typed, source unknown) | NOT_FOUND | `reports/external_validation/SBG_UPDATED_EXTERNAL_RESULTS_MATRIX.csv` | NOT_REPRODUCED |
| R2 | Gap between SBG V5 and the tuned random-forest baseline on V10 (SBG V5 minus random forest) | -0.0505 | [-0.0836, -0.0170] | V10 | paired AUROC delta (SBG V5 minus RF) | EXPLORATORY | `artifacts/readiness/P2_1_baselines.json` | NOT_REPRODUCED |
| M1 | Matched-set concordance on V10: forward edit size beats SBG V5 (edit value) | 0.9545 | [0.9340, 0.9722] | V10 (319 matched sets) | matched-set concordance (edit size) | NEGATIVE | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| M2 | Matched-set concordance on V10: SBG V5 | 0.9310 | [0.8972, 0.9573] | V10 (319 matched sets) | matched-set concordance (SBG V5) | EXPLORATORY | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| M3 | Matched-set concordance difference, edit minus SBG V5 (V10); interval includes zero | 0.0235 | [-0.0105, 0.0621] | V10 | paired concordance delta | EXPLORATORY | `artifacts/paper_evidence/V10_POSTHOC_SUPPLEMENT.json` | NOT_REPRODUCED |
| Z1 | Exact-zero rate of SBG V5, all V10 pairs | 0.3464 | - | V10 (638 pairs) | exact-zero rate | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| Z2 | Exact-zero rate of SBG V5 on EQUIVALENT pairs | 0.6364 | - | V10 EQUIVALENT (319) | exact-zero rate | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| Z3 | Exact-zero rate of SBG V5 on CHANGED pairs | 0.0564 | - | V10 CHANGED (319) | exact-zero rate | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| Z4 | Exact-zero rate of SBG V5 on SC-6 CHANGED pairs (73.9%) | 0.7391 | - | V10 SC-6 CHANGED (n=23) | exact-zero rate | FROZEN | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | NOT_REPRODUCED |
| S1 | SeqCoBench (e<=2 stratum) SBG V5 AUROC | 0.6120 | - | SeqCoBench e<=2 (1364 pairs, 486 clusters) | AUROC (SBG V5 raw) | EXPLORATORY | `reports/external_validation/SBG_UPDATED_EXTERNAL_RESULTS_MATRIX.csv` | NOT_REPRODUCED |
| S2 | SeqCoBench (e<=2 stratum): static token-bag baseline AUROC | 0.8240 | - | SeqCoBench e<=2 | AUROC (token bag, per matrix verdict) | EXPLORATORY | `reports/external_validation/SBG_UPDATED_EXTERNAL_RESULTS_MATRIX.csv` | NOT_REPRODUCED |
| S3 | BugsInPy formatting/format shortcut AUROC (RF on conventional+exec+edit features per matrix column) | 0.9150 | - | BugsInPy (147 pairs, 39 clusters) | AUROC (baseline column) | EXPLORATORY | `reports/external_validation/SBG_UPDATED_EXTERNAL_RESULTS_MATRIX.csv` | NOT_REPRODUCED |
| Q1 | QuixBugs original (published, canonical inputs) SBG V5 AUROC | 0.3877 | [0.2847, 0.5034] | QuixBugs canonical (152 pairs, 40 programs) | AUROC (SBG V5) | NEGATIVE | `artifacts/paper_evidence/DIAGNOSTIC_EXTERNAL.json` | PENDING_GATE0 |
| Q2 | QuixBugs repaired-harness SBG V5 AUROC | 0.4563 | [0.3342, 0.5721] | QuixBugs repaired native, all (152 pairs, 40 programs) | AUROC (SBG V5 raw) | EXPLORATORY | `reports/external_validation/quixbugs_full_recomputation_summary.json` | NOT_REPRODUCED |
| BP1 | BugsInPy (published headline) SBG V5 AUROC | 0.4099 | [0.3262, 0.4939] | BugsInPy (147 pairs, 39 bugs) | AUROC (SBG V5) | NEGATIVE | `artifacts/paper_evidence/DIAGNOSTIC_EXTERNAL.json` | PENDING_GATE0 |
| V8 | V8 test: SBG V5 AUROC (0.694) is below reversed edit size (0.876), see A6 | 0.6937 | [0.6593, 0.7266] | V8 test (956 pairs) | AUROC (SBG V5) | NEGATIVE | `artifacts/paper_evidence/V8_TEST_EVALUATION.json` | PENDING_GATE0 |
| H4 | H4 null (V10, V9c-val): see A8 and A8b | 0.0063 | [-0.0690, 0.0680] | V10 | paired AUROC delta (EX+V5 minus EX) | NEGATIVE | `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json` | AUDIT_REDERIVED |
| L1 | Frozen-code limitation: temporal_genome_v5.py lines 374-382 compute pairwise ordering counts in pure Python with cost O(U^2 * L^2); pair test__ds_hash_table__sp-1_s0 (call_count 3325, 75 functions) exceeded the runtime budget on a 14-core Mac (measurement recorded in reports/readiness/PAIR112_PROVENANCE.md) and did not finish on the s390x VM | null | - | published protocol, test split, pair test__ds_hash_table__sp-1_s0 | runtime (not a numeric result) | FROZEN-CODE-LIMITATION | `sbg/v5/temporal_genome_v5.py` | PENDING_GATE0 |
| P21a | Tuned random forest on execution statistics plus edit size, V9c-val | 0.8435 | [0.7927, 0.8892] | V9c-val (432 pairs, 11 programs) | AUROC (random forest) | EXPLORATORY | `artifacts/readiness/P2_1_baselines.json` | NOT_REPRODUCED |
| P21b | SBG V5 minus tuned random forest, V9c-val | -0.0921 | [-0.1358, -0.0504] | V9c-val | paired AUROC delta (SBG V5 minus RF) | EXPLORATORY | `artifacts/readiness/P2_1_baselines.json` | NOT_REPRODUCED |
| P21c | Tuned logistic regression on execution statistics plus edit size, V10 | 0.8051 | [0.7479, 0.8507] | V10 (638 pairs, 19 programs) | AUROC (tuned logistic M_EX) | EXPLORATORY | `artifacts/readiness/P2_1_baselines.json` | NOT_REPRODUCED |
| P22a | Output-differential oracle (fraction of the 11 protocol inputs on which base and variant outputs differ), V9c-val | 0.7966 | [0.7304, 0.8560] | V9c-val (432 pairs, 11 programs) | AUROC (output differential) | EXPLORATORY | `artifacts/readiness/P2_2_output_diff.json` | NOT_REPRODUCED |
| P22b | Output-differential oracle minus SBG V5, V9c-val | 0.0452 | [0.0111, 0.0806] | V9c-val | paired AUROC delta (oracle minus SBG V5) | EXPLORATORY | `artifacts/readiness/P2_2_output_diff.json` | NOT_REPRODUCED |
| P22c | Output-differential AUROC on V10 is circular: V10 labels are defined by the same oracle, so this value is the ceiling of the construction, not a measured advantage | 1.0000 | - | V10 (638 pairs, 19 programs) | AUROC (output differential, circular) | QUALITATIVE | `artifacts/readiness/P2_2_output_diff.json` | NOT_REPRODUCED |
| P23.V9c.full | Full SBG V5 recombined from its three components (check against A1 and A2), V9c-val | 0.7514 | [0.7063, 0.7936] | V9c-val (432 pairs, 11 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V9c.single_v3 | Call-level component alone, V9c-val | 0.7399 | [0.6984, 0.7793] | V9c-val (432 pairs, 11 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V9c.single_temporal | Temporal component alone, V9c-val | 0.6188 | [0.5551, 0.6972] | V9c-val (432 pairs, 11 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V9c.single_state | State-transition component alone, V9c-val | 0.7624 | [0.6977, 0.8079] | V9c-val (432 pairs, 11 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V9c.loo_no_v3 | Leave-one-out: drop the call-level component, V9c-val | 0.7505 | [0.6893, 0.7979] | V9c-val (432 pairs, 11 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V9c.loo_no_temporal | Leave-one-out: drop the temporal component, V9c-val | 0.7571 | [0.7133, 0.7962] | V9c-val (432 pairs, 11 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V9c.loo_no_state | Leave-one-out: drop the state-transition component, V9c-val | 0.7362 | [0.6939, 0.7776] | V9c-val (432 pairs, 11 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V10.full | Full SBG V5 recombined from its three components (check against A1 and A2), V10 | 0.8968 | [0.8629, 0.9216] | V10 (638 pairs, 19 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V10.single_v3 | Call-level component alone, V10 | 0.8817 | [0.8433, 0.9112] | V10 (638 pairs, 19 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V10.single_temporal | Temporal component alone, V10 | 0.8070 | [0.7246, 0.8805] | V10 (638 pairs, 19 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V10.single_state | State-transition component alone, V10 | 0.9171 | [0.8933, 0.9379] | V10 (638 pairs, 19 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V10.loo_no_v3 | Leave-one-out: drop the call-level component, V10 | 0.9053 | [0.8691, 0.9331] | V10 (638 pairs, 19 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V10.loo_no_temporal | Leave-one-out: drop the temporal component, V10 | 0.9036 | [0.8774, 0.9241] | V10 (638 pairs, 19 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P23.V10.loo_no_state | Leave-one-out: drop the state-transition component, V10 | 0.8821 | [0.8401, 0.9129] | V10 (638 pairs, 19 programs) | AUROC (cluster bootstrap 95% CI) | EXPLORATORY | `artifacts/readiness/P2_3_COMPONENT_ABLATION.json` | NOT_REPRODUCED |
| P24a | V10 SBG V5 AUROC with ties counted pessimistically (tied cross-label pairs score zero) | 0.8787 | [0.8424, 0.9057] | V10 (638 pairs, 19 programs) | AUROC (pessimistic ties) | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P24b | V10 SBG V5 AUROC with ties counted optimistically (tied cross-label pairs score one) | 0.9148 | [0.8808, 0.9394] | V10 (638 pairs, 19 programs) | AUROC (optimistic ties) | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P24c | Zero-dependence of the V10 headline: share of AUROC from CHANGED pairs with a nonzero score against EQUIVALENT pairs scoring exactly zero | 0.6005 | - | V10 (638 pairs, 19 programs) | AUROC contribution | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P24d | Zero-dependence: AUROC contribution of tied both-zero cross-label pairs | 0.0180 | - | V10 (638 pairs, 19 programs) | AUROC contribution | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P24e | Zero-dependence: AUROC contribution of cross-label pairs where both scores are nonzero | 0.2784 | - | V10 (638 pairs, 19 programs) | AUROC contribution | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P24f | V10 SBG V5 AUROC excluding every pair with an exact-zero score | 0.8113 | [0.7220, 0.8792] | V10 nonzero pairs only (417 pairs, 19 programs) | AUROC (zeros excluded) | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P24g | V10 SBG V5 AUROC on matched sets whose two members are both nonzero | 0.8434 | [0.7625, 0.9068] | V10 matched sets with both members nonzero (116 sets, 19 programs) | AUROC | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P24h | V9c-val SBG V5 AUROC with ties counted pessimistically | 0.7059 | [0.6257, 0.7641] | V9c-val (432 pairs, 11 programs) | AUROC (pessimistic ties) | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P24i | V9c-val SBG V5 AUROC with ties counted optimistically | 0.7968 | [0.7737, 0.8256] | V9c-val (432 pairs, 11 programs) | AUROC (optimistic ties) | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P24j | V9c-val SBG V5 AUROC excluding every pair with an exact-zero score | 0.5968 | [0.5332, 0.6667] | V9c-val nonzero pairs only | AUROC (zeros excluded) | EXPLORATORY | `artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json` | NOT_REPRODUCED |
| P25a | V10 SBG V5 AUROC within exact edit-size strata, with a cluster-bootstrap interval (A5 has none) | 0.8749 | [0.8242, 0.9107] | V10 (638 pairs, 19 programs) | stratified AUROC | EXPLORATORY | `artifacts/readiness/P2_5_EDIT_SIZE.json` | NOT_REPRODUCED |
| P25b | V10 SBG V5 AUROC under the edit-balanced resample (larger class subsampled to the smaller within each exact edit value) | 0.8825 | [0.8397, 0.9201] | V10 (638 pairs, 19 programs) | mean AUROC | EXPLORATORY | `artifacts/readiness/P2_5_EDIT_SIZE.json` | NOT_REPRODUCED |
| P25c | Fraction of V10 matched sets in which the changed variant has a strictly larger edit than its equivalent partner | 0.9154 | [0.8786, 0.9472] | V10 (319 matched sets) | fraction | EXPLORATORY | `artifacts/readiness/P2_5_EDIT_SIZE.json` | NOT_REPRODUCED |
| P26a | Leave-one-program-out refit of the V5-plus-execution combiners: smallest H4 point delta over folds (V10) | -0.0036 | - | V10, 46 refits on v9c-train programs | H4 point delta (minimum) | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26b | Leave-one-program-out refit: largest H4 point delta over folds (V10) | 0.0105 | - | V10, 46 refits on v9c-train programs | H4 point delta (maximum) | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26c | tau* (v6 development threshold) under leave-one-program-out: smallest value | 0.0652 | - | v6 development, 9 folds | threshold (minimum) | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26d | tau* under leave-one-program-out: largest value | 0.0821 | - | v6 development, 9 folds | threshold (maximum) | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26e | SBG V5 Youden threshold under leave-one-program-out (v9c-train): smallest value | 0.0001 | - | v9c-train, 46 folds | threshold (minimum) | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26f | SBG V5 Youden threshold under leave-one-program-out (v9c-train): largest value | 0.0343 | - | v9c-train, 46 folds | threshold (maximum) | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26g | V10 leave-one-cluster-out SBG V5 AUROC: smallest value (no refit) | 0.8922 | - | V10, 19 leave-one-program-out folds | AUROC (minimum) | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26h | V10 leave-one-cluster-out SBG V5 AUROC: largest value (no refit) | 0.9062 | - | V10, 19 leave-one-program-out folds | AUROC (maximum) | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26.M0 | Out-of-fold AUROC on v6 train, leave-one-program-out: SBG V5 fixed weights | 0.6653 | [0.5987, 0.7305] | v6 train (1033 pairs, 28 programs) | pooled out-of-fold AUROC | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26.M1 | Out-of-fold AUROC on v6 train, leave-one-program-out: learned three-feature weights | 0.6140 | [0.5494, 0.6777] | v6 train (1033 pairs, 28 programs) | pooled out-of-fold AUROC | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P26.M2 | Out-of-fold AUROC on v6 train, leave-one-program-out: learned nine-feature weights | 0.6124 | [0.5457, 0.6806] | v6 train (1033 pairs, 28 programs) | pooled out-of-fold AUROC | EXPLORATORY | `artifacts/readiness/P2_6_LOPO.json` | NOT_REPRODUCED |
| P28.flip.1 | Share of CHANGED V10 pairs whose label would be lost (no oracle difference) if only 1 protocol inputs were used (mean over draws) | 0.4176 | - | V10 CHANGED pairs (319 pairs, 19 programs), k=1 of 11 inputs | label flip rate | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.flip.2 | Share of CHANGED V10 pairs whose label would be lost (no oracle difference) if only 2 protocol inputs were used (mean over draws) | 0.2984 | - | V10 CHANGED pairs (319 pairs, 19 programs), k=2 of 11 inputs | label flip rate | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.flip.3 | Share of CHANGED V10 pairs whose label would be lost (no oracle difference) if only 3 protocol inputs were used (mean over draws) | 0.1987 | - | V10 CHANGED pairs (319 pairs, 19 programs), k=3 of 11 inputs | label flip rate | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.flip.5 | Share of CHANGED V10 pairs whose label would be lost (no oracle difference) if only 5 protocol inputs were used (mean over draws) | 0.1304 | - | V10 CHANGED pairs (319 pairs, 19 programs), k=5 of 11 inputs | label flip rate | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.flip.7 | Share of CHANGED V10 pairs whose label would be lost (no oracle difference) if only 7 protocol inputs were used (mean over draws) | 0.0483 | - | V10 CHANGED pairs (319 pairs, 19 programs), k=7 of 11 inputs | label flip rate | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.flip.9 | Share of CHANGED V10 pairs whose label would be lost (no oracle difference) if only 9 protocol inputs were used (mean over draws) | 0.0144 | - | V10 CHANGED pairs (319 pairs, 19 programs), k=9 of 11 inputs | label flip rate | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.A.1 | SBG V5 AUROC with scores from 1 of the 11 inputs and full-input labels (mean over draws) | 0.8159 | - | V10 (638 pairs, 19 programs), k=1 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.A.2 | SBG V5 AUROC with scores from 2 of the 11 inputs and full-input labels (mean over draws) | 0.8459 | - | V10 (638 pairs, 19 programs), k=2 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.A.3 | SBG V5 AUROC with scores from 3 of the 11 inputs and full-input labels (mean over draws) | 0.8570 | - | V10 (638 pairs, 19 programs), k=3 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.A.5 | SBG V5 AUROC with scores from 5 of the 11 inputs and full-input labels (mean over draws) | 0.8726 | - | V10 (638 pairs, 19 programs), k=5 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.A.7 | SBG V5 AUROC with scores from 7 of the 11 inputs and full-input labels (mean over draws) | 0.8846 | - | V10 (638 pairs, 19 programs), k=7 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.A.9 | SBG V5 AUROC with scores from 9 of the 11 inputs and full-input labels (mean over draws) | 0.8935 | - | V10 (638 pairs, 19 programs), k=9 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.B.1 | SBG V5 AUROC with scores and labels both re-derived from 1 of the 11 inputs (mean over draws) | 0.8708 | - | V10 (638 pairs, 19 programs), k=1 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.B.2 | SBG V5 AUROC with scores and labels both re-derived from 2 of the 11 inputs (mean over draws) | 0.8593 | - | V10 (638 pairs, 19 programs), k=2 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.B.3 | SBG V5 AUROC with scores and labels both re-derived from 3 of the 11 inputs (mean over draws) | 0.8904 | - | V10 (638 pairs, 19 programs), k=3 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.B.5 | SBG V5 AUROC with scores and labels both re-derived from 5 of the 11 inputs (mean over draws) | 0.8891 | - | V10 (638 pairs, 19 programs), k=5 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.B.7 | SBG V5 AUROC with scores and labels both re-derived from 7 of the 11 inputs (mean over draws) | 0.9016 | - | V10 (638 pairs, 19 programs), k=7 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.B.9 | SBG V5 AUROC with scores and labels both re-derived from 9 of the 11 inputs (mean over draws) | 0.8954 | - | V10 (638 pairs, 19 programs), k=9 of 11 inputs | AUROC (mean over draws) | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P28.single | V10 CHANGED pairs detected by exactly one of the 11 protocol inputs | 39 | - | V10 CHANGED pairs (319 pairs) | count of pairs | EXPLORATORY | `artifacts/readiness/P2_8_input_sufficiency.json` | NOT_REPRODUCED |
| P29a | Minimum detectable H4 effect at 80% power, analytic normal approximation from the observed bootstrap SE (conventional level) | 0.1001 | - | V10 H4 (319 matched sets, 19 programs) | minimum detectable paired AUROC delta | EXPLORATORY | `artifacts/readiness/P2_9_POWER.json` | NOT_REPRODUCED |
| P29b | Minimum detectable H4 effect at 80% power at the Holm worst-case level (six hypotheses) | 0.1243 | - | V10 H4 | minimum detectable paired AUROC delta | EXPLORATORY | `artifacts/readiness/P2_9_POWER.json` | NOT_REPRODUCED |
| P29c | Bootstrap standard error of the observed H4 delta | 0.0357 | - | V10 H4 | standard error | EXPLORATORY | `artifacts/readiness/P2_9_POWER.json` | NOT_REPRODUCED |
| P29d | Effect size excluded by the observed H4 95% interval (upper side) | 0.0680 | - | V10 H4 | paired AUROC delta | EXPLORATORY | `artifacts/readiness/P2_9_POWER.json` | NOT_REPRODUCED |
| P29e | Effect size excluded by the observed H4 interval at the Holm worst-case level (upper side) | 0.0763 | - | V10 H4 | paired AUROC delta | EXPLORATORY | `artifacts/readiness/P2_9_POWER.json` | NOT_REPRODUCED |
| P210a | Runtime scaling of the temporal extractor in call count L: log-log exponent (synthetic grid) | 2.0682 | - | synthetic grid (19 cells above 0.05 s) | fitted exponent on L | EXPLORATORY | `artifacts/readiness/P2_10_fits.json` | NOT_REPRODUCED |
| P210b | Runtime scaling of the temporal extractor in function count U: log-log exponent (synthetic grid) | 2.0030 | - | synthetic grid (19 cells above 0.05 s) | fitted exponent on U | EXPLORATORY | `artifacts/readiness/P2_10_fits.json` | NOT_REPRODUCED |
| P210k | Runtime scaling of the temporal extractor in call count L: exponent on real sampled programs | 2.0201 | - | real sampled programs (8 points) | fitted exponent on L | EXPLORATORY | `artifacts/readiness/P2_10_fits.json` | NOT_REPRODUCED |
| P210c | ds_hash_table cold-import state: distinct traced functions U (standalone process, `random` not yet imported) | 69 | - | published/test ds_hash_table, cold | function count U | EXPLORATORY | `artifacts/readiness/P2_10_measurements.json` | NOT_REPRODUCED |
| P210d | ds_hash_table cold-import state: call count L | 3346 | - | published/test ds_hash_table, cold | call count L | EXPLORATORY | `artifacts/readiness/P2_10_measurements.json` | NOT_REPRODUCED |
| P210e | ds_hash_table warm-import state: distinct traced functions U (`random` already imported) | 21 | - | published/test ds_hash_table, warm | function count U | EXPLORATORY | `artifacts/readiness/P2_10_extras.json` | NOT_REPRODUCED |
| P210f | ds_hash_table warm-import state: call count L | 3330 | - | published/test ds_hash_table, warm | call count L | EXPLORATORY | `artifacts/readiness/P2_10_extras.json` | NOT_REPRODUCED |
| P210g | Recorded frozen statistics for the ds_hash_table base program: function count U (consistent with a cold trace) | 75 | - | published/test ds_hash_table base, frozen record | function count U | EXPLORATORY | `artifacts/readiness/P2_10_measurements.json` | NOT_REPRODUCED |
| P210h | Recorded frozen statistics for the ds_hash_table base program: call count L | 3325 | - | published/test ds_hash_table base, frozen record | call count L | EXPLORATORY | `artifacts/readiness/P2_10_measurements.json` | NOT_REPRODUCED |
| P210i | Warm ds_hash_table variant, temporal extraction only: seconds on CPython `3.11` | 26.6097 | - | ds_hash_table sp-1_s0 variant, warm, loaded machine | seconds (load-inflated) | EXPLORATORY | `artifacts/readiness/P2_10_extras.json` | NOT_REPRODUCED |
| P210j | Warm ds_hash_table variant, temporal extraction only: seconds on CPython `3.13` | 36.5125 | - | ds_hash_table sp-1_s0 variant, warm, loaded machine | seconds (load-inflated) | EXPLORATORY | `artifacts/readiness/P2_10_extras.json` | NOT_REPRODUCED |
| AL1 | Frozen-code limitation: current frozen-hash code does not reproduce the output_free_v6 pair file because the artifact predates the October 2026 input-aliasing fix; the pre-fix code (commit dc09fe40) reproduces all 378 evaluated pairs | 0.0000 | - | output_free_v6 test, pre-fix code re-run on Mac (378 evaluated pairs) | AUROC difference, re-run minus frozen (SBG V5) | FROZEN-CODE-LIMITATION | `artifacts/readiness/P2_12_repro_auroc.json` | NOT_REPRODUCED |
| AL1b | Same comparison with the current frozen-hash (post-fix) code on output_free_v6: SBG V5 AUROC differs from the frozen value; 45 pairs differ in event count and in SBG V5 score | -0.0049 | - | output_free_v6 test, post-fix code re-run on Mac | AUROC difference, re-run minus frozen (SBG V5) | FROZEN-CODE-LIMITATION | `artifacts/readiness/P2_12_repro_auroc.json` | NOT_REPRODUCED |
| AL3a | Input-aliasing fix (commit d9d6380c): maximum per-pair SBG V5 score difference on V10 between the frozen file and a re-run with the fix reverted (zero: no V10 score changed) | 0.0000 | - | V10 test (641 evaluated pairs), scratch re-run on Mac | max abs per-pair difference, SBG V5 | EXPLORATORY | `artifacts/readiness/ALIASING_IMPACT.json` | NOT_REPRODUCED |
| AL3b | Input-aliasing fix: maximum per-pair SBG V5 score difference on V9c-val between the frozen file and a re-run with the fix reverted (zero) | 0.0000 | - | V9c-val (434 evaluated pairs), scratch re-run on Mac | max abs per-pair difference, SBG V5 | EXPLORATORY | `artifacts/readiness/ALIASING_IMPACT.json` | NOT_REPRODUCED |
| AL3c | Input-aliasing fix: QuixBugs canonical (v7) SBG V5 AUROC on the common evaluated pairs, frozen vs re-run with the fix reverted; the evaluated sets differ because of load-dependent 1 s trace timeouts | 0.3803 | - | QuixBugs canonical v7 (151 common pairs), scratch re-run on Mac | SBG V5 AUROC, re-run with fix reverted | EXPLORATORY | `artifacts/readiness/ALIASING_IMPACT.json` | NOT_REPRODUCED |
| AL3d | Input-aliasing fix: BugsInPy v7 SBG V5 AUROC, re-run with the fix reverted (equal to the post-fix re-run); the frozen-vs-re-run differences are not caused by aliasing | 0.4099 | - | BugsInPy v7 (147 pairs), scratch re-run on Mac | SBG V5 AUROC, re-run with fix reverted | EXPLORATORY | `artifacts/readiness/ALIASING_IMPACT.json` | NOT_REPRODUCED |
| AL2 | Published-protocol reproduction does NOT match the frozen pair file on any tested interpreter, seed or host: 113 of 643 evaluated pairs differ in SBG V5 score even on CPython 3.13.15 (the frozen run's interpreter); cause only partly found. Gate 0 closed as PASS WITH DISCLOSED DEVIATION (tolerance chosen after seeing the data) | 0.5458 | - | published test, 643 evaluated pairs, container re-run CPython 3.13.15 | SBG V5 pooled AUROC, re-run (frozen value is in the supporting values) | FROZEN-CODE-LIMITATION | `artifacts/readiness/P2_15_gap_runs.json` | NOT_REPRODUCED |
| P71a | Raw bootstrap p-value of the V10 SBG V5 minus random-forest gap (R2) | 0.0060 | - | V10 | raw p | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71b | Holm-adjusted p-value of the V10 SBG V5 minus random-forest gap over the baseline-comparison family: not significant | 0.0540 | - | V10 | Holm-adjusted p (family) | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71q | Holm-adjusted p-value of the same V10 gap when Holm is applied within the V10 baselines only (secondary view): significant | 0.0180 | - | V10 | Holm-adjusted p (within dataset) | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71c | Benjamini-Hochberg-adjusted p-value of the same gap: significant | 0.0094 | - | V10 | BH-adjusted p (family) | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71d | Holm-adjusted p-value of the V9c-val SBG V5 minus random-forest gap: significant | 0.0220 | - | V9c-val | Holm-adjusted p (family) | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71e | Globally Holm-adjusted p-value of the V9c-val output-differential minus SBG V5 comparison: not significant under the all-exploratory correction | 0.1689 | - | V9c-val | Holm-adjusted p (global) | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71f | Number of exploratory tests with a p-value corrected together in the global family | 37 | - | Phase 2 exploratory tests | count of tests | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71g | Baseline-comparison family: number of tests | 22 | - | P2_1 baselines (11 baselines, 2 datasets) | count of tests | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71h | Baseline-comparison family: tests significant on the raw p-value | 17 | - | P2_1 baselines | count of tests | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71i | Baseline-comparison family: tests significant after Holm | 13 | - | P2_1 baselines | count of tests | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71j | Ablation family: tests significant on the raw p-value | 8 | - | P2_3 ablation (6 configurations, 2 datasets) | count of tests | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71k | Ablation family: tests significant after Holm | 6 | - | P2_3 ablation | count of tests | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71l | Ablation V9c-val, drop temporal minus full SBG V5: raw p-value (interval just above zero) | 0.0450 | - | V9c-val | raw p | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71m | Ablation V9c-val, drop temporal minus full SBG V5: Holm-adjusted p-value (not significant) | 0.2249 | - | V9c-val | Holm-adjusted p (family) | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71n | Ablation V10, state component alone minus full SBG V5 (survives Holm) | 0.0203 | [0.0069, 0.0387] | V10 | paired AUROC delta | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71o | Ablation V10, state component alone minus full SBG V5: Holm-adjusted p-value | 0.0180 | - | V10 | Holm-adjusted p (family) | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |
| P71p | Edit-size AUROC stratification noise-floor flags and AUROC-versus-inputs confidence-interval screens: number of CI-versus-chance comparisons left UNCORRECTED (no p-value stored) | 60 | - | P2_8 draw-configurations | count of comparisons | EXPLORATORY | `artifacts/readiness/P2_7_multiplicity.json` | NOT_REPRODUCED |

## Notes per entry

- **A1**: Holm-adjusted p-value is claim A1h. Synthetic; same author/procedure as development; labels = equivalence on protocol inputs. Audit (S1_verification, claims AUD1 and AUD2) covers the point value; the CI is not among the audited checks.
- **A2**: Audit (S1_verification, claims AUD1 and AUD2) covers the point value; the CI is not among the audited checks.
- **A3**: Holm-adjusted p-value is claim A3h.
- **A4**: Holm-adjusted p-value is claim A4h. Edit-size AUROC itself is entry A7.
- **A5**: No CI in the frozen output; edit size is at chance in this stratification (claim A5b). Not among the audited numbers (claim AUD1).
- **A5b**: Companion to A5.
- **A6**: Pre-declared verdict: NOT DEMONSTRATED (VALID.pre_declared_success_criterion.verdict). Design artefact, not a code defect. SBG V5 value is entry A6b.
- **A7**: Changed variant has the larger edit in 91.5% of V10 matched sets (V10_POSTHOC_SUPPLEMENT fraction_sets_changed_edit_gt_equivalent_edit); the matrix text quotes 92%. Audit (S1_verification, claims AUD1 and AUD2) covers the point value; the CI is not among the audited checks.
- **A8**: Raw and Holm-adjusted p-values are claims A8p and A8h. Does not show equivalence: the CI leaves roughly 0.05-0.07 AUROC open.
- **A8b**: Raw p-value is claim A8bp (not rejected). Does not show equivalence.
- **A9**: Audit (S1_verification, claims AUD1 and AUD2) covers the point value; the CI is not among the audited checks.
- **A9b**: LOPO fits use same-set programs, never the scored one.
- **A10**: Post hoc, uncorrected p. Narrower after in-distribution refit (A10b).
- **A10b**: Not significant.
- **A11**: Raw and Holm-adjusted p-values are claims A11p and A11h (not rejected). Effect about 0.003 AUROC. Depends on V6 definition, which is in the published-protocol lineage; point value matched by audit.
- **A12**: Rate over the SC-6 CHANGED pairs (n from changed_zero_rate_by_sc_family.SC-6.n). Single mutation family; mechanism verified for one case in REPRESENTATION_CASE_STUDIES.md.
- **A13a**: CI includes 0.5. The count of real-bug pairs scoring exactly 0 is claim A13e (see also REAL_BUG_GENERALISATION_AUDIT.md).
- **A13b**: CI includes 0.5.
- **A13c**: CI includes 0.5.
- **A13d**: CI includes 0.5.
- **A14a**: 50% prevalence by construction; precision not interpretable. Compare A14b (edit order).
- **A15a**: Descriptive; no leave-one-component-out ablation; V5 weights unchanged.
- **A16**: Qualitative/negative; tracer is Python-only. No numeric value by design.
- **AUD1**: Recomputed values match the frozen values in every check (claim AUD2).
- **R1**: Script-backed (P2_1_baselines.json; scikit-learn random forest, hyperparameters chosen by program-grouped cross-validation on development programs only; scored sets never used for tuning). Replaces the earlier NOT_FOUND status. The earlier hand-typed random-forest value in the matrix generator did not reproduce (claim R1x). Exploratory and uncorrected; see P71a to P71c for the multiplicity-corrected verdict of the gap R2.
- **R1x**: Kept only so the discrepancy is visible. Its feature set and training data are undocumented, and the H4 values in the same CSV row disagree with the frozen V10 JSON. Do not use.
- **R2**: Raw verdict: the interval excludes zero, random forest above SBG V5. Corrected verdict: borderline and dependent on how the family is drawn. NOT significant after Holm over the pooled baseline-comparison family (claim P71b, fixed before results were seen); significant if Holm is applied within the V10 baselines alone (claim P71q) and under Benjamini-Hochberg (claim P71c). Treat as suggestive; the validation-split gap (P21b) is significant after correction. Does not change a frozen conclusion; see CONCLUSION_CHANGES.md.
- **M1**: Edit size 0.9545 vs SBG V5 0.931 (M2); the changed variant has the larger edit in 91.5% of sets, so this is the residual confound. Not a pre-declared test.
- **Z1**: 221/638 per reports/sprint2/05_DUPLICATE_EXACTZERO_MATCHEDPAIR_INTEGRITY.md. Many ties; AUROC uses expected value under random tie order.
- **Z3**: Almost all CHANGED pairs scoring 0 are SC-6 (claim A12; PRACTICAL_SIGNIFICANCE_ASSESSMENT.md).
- **Z4**: Same cell as A12; listed separately because the task asks for it explicitly.
- **S1**: CSV is generated by reports/external_validation/generate_updated_manifest_and_matrix.py from hand-typed literals; no per-pair score file or recomputation found in the repo. Its CI appears only in the same CSV (ci_sbg_95 column). Provenance unverified; independent replication of the generation procedure only.
- **S2**: Column header is auroc_rf_conv_exec_edit but the verdict text says 'static token bag reaches 0.824'; ambiguous labelling in the source. Same provenance caveat as S1. The baseline exceeds SBG V5 (S1).
- **S3**: The matrix verdict text quotes counts of bases raising on all inputs. Hand-typed in generator script; no recomputation found. Exploratory task mismatch.
- **Q1**: Negative result; stays in the main table. Value 0.3877 (0.388).
- **Q2**: The harness was changed after the negative result Q1 was observed; this is exploratory and must not replace Q1. CI includes 0.5.
- **BP1**: Negative; CI includes 0.5.
- **V8**: Duplicate of A6b kept for the explicit request; reversed edit size value in A6.
- **H4**: Duplicate of A8 kept for the explicit request.
- **L1**: No numeric value. Frozen file, not modified. The observation is recorded in reports/readiness/PAIR112_PROVENANCE.md. Phase 2 item 10 (P2_10) found the slowness is STATE DEPENDENT: the traced entry function does a lazy import of `random`; if `random` is not yet loaded (cold process) importlib frames enter the call trace, giving many more distinct functions (claims P210c and P210d) than in a warm process (claims P210e and P210f). The frozen records match a serial run in which the base was traced cold (claims P210g and P210h) and every variant warm. A warm variant extraction takes tens of seconds (claims P210i and P210j), so the documented figure of roughly 25 s per variant is plausible for a warm older interpreter; the cold base is far more expensive (timeouts in the same run) and the interpreter used by the frozen run is unrecorded. Cost model: extraction scales with the square of call count and the square of function count (claims P210a and P210b). Documented per-variant time in docs/current/REPRODUCTION.md is therefore narrowed, not closed.
- **P21a**: Same recipe as R1; hyperparameters from development programs only.
- **P21b**: Random forest above SBG V5 on the validation split; remains significant after Holm correction over the baseline-comparison family (claims P71d).
- **P21c**: Compare the frozen M_EX (A9) and the leave-one-program-out refit (A9b).
- **P22a**: Non-circular: V9c-val labels come from the transformation family, not from this oracle. Limited by CHANGED pairs invisible on the protocol inputs; depends on those inputs. Not a claim of general superiority.
- **P22b**: Single comparison in its own family, so the within-family corrected verdict equals the raw verdict; under the global exploratory correction it is not significant (claim P71e).
- **P22c**: Excluded from every multiplicity family and from any comparison with SBG V5.
- **P23.V9c.full**: No refit; frozen weights unchanged. Matches the frozen headline (A1 or A2).
- **P23.V9c.single_v3**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V9c.single_temporal**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V9c.single_state**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V9c.loo_no_v3**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V9c.loo_no_temporal**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V9c.loo_no_state**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V10.full**: No refit; frozen weights unchanged. Matches the frozen headline (A1 or A2).
- **P23.V10.single_v3**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V10.single_temporal**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V10.single_state**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V10.loo_no_v3**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V10.loo_no_temporal**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P23.V10.loo_no_state**: No refit; frozen weights unchanged. Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family).
- **P24a**: Headline A1 uses average ranks for ties.
- **P24b**: Ties move the headline by under two points of AUROC either way.
- **P24c**: Contributions P24c, P24d, P24e and the loss category sum to the pooled AUROC; about two thirds of the headline is the zero versus nonzero indicator.
- **P24f**: Conditioning on score above zero removes most EQUIVALENT pairs and few CHANGED pairs, so prevalence shifts; descriptive only.
- **P24i**: On the validation split ties matter more than on V10.
- **P24j**: Descriptive; prevalence shifts under this conditioning.
- **P25a**: Edit size is at chance by construction in this stratification (claim A5b).
- **P25c**: Reproduces the 91.5% of A7; the matrix text rounds it to an integer percentage.
- **P26a**: Frozen H4 delta is claim A8.
- **P26b**: The refit range stays near zero.
- **P26c**: Frozen threshold value recorded in the same artifact.
- **P26e**: Unstable across folds: this threshold is not a stable operating point.
- **P26.M0**: Learned weights do not generalise out of fold; the V5 weights themselves are hand-set constants, never fitted (E_frozen_choices in the artifact).
- **P28.flip.1**: EQUIVALENT labels cannot flip by construction. Inputs-only labels are exact relative to the battery only.
- **P28.single**: Such pairs are labelled CHANGED only because of that single input; equivalence labels hold on the protocol inputs only.
- **P29c**: Frozen H4 delta and raw / Holm p-values: claims A8, A8p, A8h. Not an equivalence test.
- **P29d**: Descriptive percentile interval, no pre-declared margin. The dev and validation H4 values are inside the interval.
- **P29e**: At the Holm level only large effects are excluded, which is weaker than the statement in A8 and the README that the interval leaves a band of effects open.
- **P210a**: Real sampled programs give a similar exponent (claim P210k). Timings are load-sensitive; ratios are the robust part.
- **P210c**: importlib frames from the lazy import of `random` enter the call trace.
- **P210i**: Order of magnitude of the documented per-variant figure.
- **P210j**: Slower than the older interpreter on the same program.
- **AL1**: Value 0.0 for the pre-fix re-run. The post-fix re-run differs by the amount in claim AL1b. Event-count and score differences per pair come from experiments/readiness/p2_11_repro_compare.py (artifacts/readiness/P2_11_repro_compare.json). No frozen artifact was changed.
- **AL1b**: Caused by the input-aliasing defect: 45 of 378 evaluated pairs differ in event count and in SBG V5 score; the maximum absolute SBG V5 difference is 0.0020. Counts and maximum are cited as supporting values.
- **AL3a**: V10 artifacts were produced after the fix (2026-10-29/30), so this is a consistency check, not a correction.
- **AL3c**: The original headline (claim Q1) stays in the main tables; below chance in every variant.
- **AL2**: Explained: res_object_pool (interpreter patch version; 3.13.5 differs, 3.13.15 and 3.13.18 reproduce frozen). Not explained: ds_hash_table (depends on PYTHONHASHSEED and patch version; no tested combination matches frozen), file_config_parser (call-level score only) and two single pairs. Two seed-0 runs on the same machine are byte-identical. The largest per-pair score difference against frozen over six re-runs is 0.0432 (sbg_state, seed 1) and pooled AUROC differs by at most 0.0005. The closing tolerance (0.05 per pair, 0.001 pooled AUROC; all cited as supporting values) was set after seeing these numbers. See reports/readiness/PUBLISHED_PROTOCOL_GAP.md.
- **P71a**: Bootstrap p has a floor near one in a thousand.
- **P71b**: Corrected verdict differs from the raw verdict (raw: interval excludes zero).
- **P71q**: Secondary view declared after the pooled family; shows the verdict depends on the family definition.
- **P71i**: Four verdicts change from significant to not significant under Holm (listed in the P2_7 table); none changes under Benjamini-Hochberg.
- **P71j**: p-values re-derived by re-running the frozen paired bootstrap; deltas and intervals asserted equal to the stored P2_3 values.
- **P71k**: On V9c-val the temporal-component removal and state-component removal lose significance after Holm.
- **P71n**: State alone is nominally above the full score on V10 and remains significant after Holm over the ablation family; not significant on V9c-val. Weights are unchanged and no refit is implied.
- **P71p**: UNCORRECTED: only per-draw confidence intervals are stored. An approximate normal screen from the stored intervals (labelled approximate in the P2_7 artifact) clears a Bonferroni threshold for every configuration.

## Forbidden claims (must not appear in the manuscript)

<!-- FORBIDDEN-LIST-BEGIN -->

The following statements are quoted only to prohibit them; see `artifacts/paper_evidence/CLAIM_TO_EVIDENCE_MATRIX.md` section B for reasons.

| ID | Forbidden statement |
|---|---|
| B1 | SBG is the first / a novel / a unique dynamic approach to behaviour comparison or equivalence |
| B2 | SBG adds predictive value beyond edit size + execution statistics (gain beyond execution statistics) |
| B3 | The H4 null proves SBG and execution statistics are redundant / equivalent (null = equivalence) |
| B4 | SBG alone is better than execution statistics (unqualified) |
| B5 | V6 is better than V5 (V6 superiority) |
| B6 | SBG detects real bugs / regressions (real-bug detection) |
| B7 | V10 demonstrates generalisation to independently authored software (independent-software generalisation) |
| B8 | Equivalence labels are semantic equivalence (they are equivalence on protocol inputs only) |
| B9 | SBG improves developer productivity, saves cost, or has realistic precision (developer productivity) |
| B10 | SBG works on COBOL / any other language (COBOL/other-language results) |
| B11 | SBG is better than output-based differential testing (output-differential superiority) |
| B12 | Any COBOL AUROC, or comparing COBOL with V10 |

Also prohibited wording: "first / novel / unique"; "recovery"; "ready for submission"; "validated".

<!-- FORBIDDEN-LIST-END -->
