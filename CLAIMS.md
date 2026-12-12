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
| R1 | Random-forest baseline AUROC on V10 (no artifact-backed random-forest score exists yet) | null | - | V10 | AUROC (random forest) | NOT_FOUND | `reports/external_validation/SBG_UPDATED_EXTERNAL_RESULTS_MATRIX.csv` | NOT_REPRODUCED |
| R2 | Gap between SBG V5 and the random-forest baseline on V10 | null | - | V10 | AUROC difference | NOT_FOUND | `reports/external_validation/SBG_UPDATED_EXTERNAL_RESULTS_MATRIX.csv` | NOT_REPRODUCED |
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
- **R1**: No computed artifact found. The only random-forest-labelled V10 value is a hand-typed literal in reports/external_validation/generate_updated_manifest_and_matrix.py (auroc_rf_conv_exec_edit, 'Synthetic V10 Headline') copied into the CSV; the repo's RandomForest code (evaluate_bugsjar.py, evaluate_codeflaws.py) never scores V10, and the H4 values in the same CSV row disagree with the frozen V10 JSON (see claims A8, A8p and H4). Numerically identical hits elsewhere in the artifacts are unrelated (V4_DEV zero-rate; an SC-11 concordance in INCREMENTAL main.json). Not reported until reproduced by a script.
- **R2**: Depends on R1, which has no computed source; no difference is computed or reported.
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
- **L1**: No numeric value. Frozen file, not modified. The observation is recorded in reports/readiness/PAIR112_PROVENANCE.md (long per-program runtime on the 14-core Mac; effectively unbounded for the base on s390x, U=75, L=3325). Documented ~25 s per variant in docs/current/REPRODUCTION.md is inconsistent with this.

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
