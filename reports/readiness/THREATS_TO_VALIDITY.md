# Threats to validity (Phase 7 draft)

Status: DRAFT for the lead. Each threat gives a description, the evidence path (artifact path and key, or document), and a mitigation or "not mitigated". Numbers are copied from artifacts and carry their path. The 'Exploratory' label applies to every Phase 2 number (`reports/readiness/PHASE_2_REPORT.md`). Claim rules (`reports/readiness/AGENT_RULES.md`, item 6) are respected: no statement here claims novelty, equivalence from a null, real-bug detection, independent-software generalisation, or readiness.

## Summary table

| Id | Threat | Mitigated? |
|---|---|---|
| T-1 | V10 is same-author synthetic code, not independent software | Not mitigated |
| T-2 | Equivalence labels hold only on the 11 declared inputs | Partly measured, not mitigated |
| T-3 | Python (CPython `sys.settrace`) only | Not mitigated |
| T-4 | Extractor cost O(U^2 L^2); state dependence of `ds_hash_table`; protocol scope excludes stateful programs | Measured, not mitigated |
| T-5 | Input-aliasing defect history | Measured impact; frozen artifacts unchanged |
| T-6 | Preregistration chronology and observed test splits | Partly documented; parts cannot be established |
| T-7 | Interpreter and hardware deviations; published-protocol reproduction gap | Disclosed; tolerance chosen after seeing data |
| T-8 | Hand-set weights and thresholds, not fitted | Not mitigated |
| T-9 | Headline depends on exact-zero scores and ties | Measured and reported with the headline |
| T-10 | Tuned random forest beats SBG V5 | Reported, not mitigated |
| T-11 | State component alone beats full V5 | Reported, not mitigated |
| T-12 | H4 is low powered; a null is not equivalence | Reported |
| T-13 | Negative external results (QuixBugs, BugsInPy) | Reported in main tables |
| T-14 | V8 result and edit-size confound | Reported; later design only partly decoupled |
| T-15 | Few program clusters | Not mitigated |
| T-16 | Output-differential comparison is circular on V10 | Reported |
| T-17 | Label construction differs between V9c and V10 | Not mitigated |
| T-18 | Hand-typed and unscripted numbers in earlier reports | Excluded from claims |
| T-19 | Statistical pre-specification and code differ | Disclosed |
| T-20 | Platform coverage of the test suite and reproduction | Partly mitigated |

## T-1 Same-author synthetic V10 (not independent software)

* Description: all 19 V10 programs are single-file Python programs written by the repository author, drawn from the same generator, transformation families (SP-1 to SP-12, SC-1 to SC-13) and input construction as the development data. Token-Jaccard screening only removes near-duplicate code; the programs are "UNSEEN but not unrelated: each is an algorithmic sibling (e.g. gnome sort vs insertion sort) of a program in the development data" (`benchmark/scripts/generate_v10_independent.py` header lines 6-8; `artifacts/paper_evidence/INDEPENDENT_EVALUATION_LIMITATIONS.md` section 1, which calls V10 "a withheld test set, not ... an independently authored or sourced evaluation"). Provenance headers of the fresh programs say `provenance: authored` (121 of 121 files in `benchmark/corpus/fresh_programs/`), a self-declaration.
* Consequence: V10 results cannot be described as independent-software generalisation. Corpus realism is also limited: every program is self-contained, synthetic, with its own self-test (`docs/current/LIMITATIONS.md`, Corpus realism).
* Mitigation: none. Wording must be "withheld, same-author synthetic test set".

## T-2 Equivalence labels hold only on the declared inputs

* Description: V10 labels come from a dynamic oracle over the 11 protocol inputs (return value, exception type, in-place mutation, stdout). EQUIVALENT means "equal on those 11 inputs", not equivalent in general; CHANGED means a difference on at least one.
* Evidence (`artifacts/readiness/P2_8_input_sufficiency.json`; script `experiments/readiness/p2_8_input_sufficiency.py`; table `reports/readiness/tables/P2_8_input_sufficiency.md`): 39 of the 319 CHANGED pairs differ on exactly one of the 11 inputs (`changed_pairs_by_number_of_differing_inputs_of_11.1`, `population.n_changed`), the "12%" in `PHASE_2_REPORT.md`. If only k inputs were used the CHANGED label would flip to equivalent for 0.417555 of CHANGED pairs at k = 1, 0.198746 at k = 3, and 0.01442 at k = 9 (`label_flip.<k>.mean`). The EQUIVALENT side could flip only upward as inputs are added; that direction cannot be tested with this design, and V9c-val was not analysed (its labels follow the transformation family, not an oracle).
* Mitigation: none beyond reporting. SBG AUROC degrades smoothly with fewer inputs (full-labels scheme: 0.815892 at k = 1 to 0.89353 at k = 9, `auroc_summary.full_labels.sbg_v5.<k>.auroc.mean`; full 0.896768). Say "equivalence on the declared inputs" in every statement about labels.

## T-3 Python only

* Description: tracing relies on CPython `sys.settrace` and `frame.f_locals`; behaviour differs across interpreter versions (`docs/current/PYTHON_VERSIONS.md`: distance values change between 3.9.6 and 3.13.15, largest observed change 0.41, `artifacts/final/PYTHON_VERSION_SENSITIVITY.json`; sort_heapsort yields 8771 events on 3.13 and 8024 on 3.9).
* There are no results for other languages that may be claimed: the Java material under `external/quixbugs_java` and `reports/external_validation` has no ledger-backed claim, and a COBOL inventory exists but COBOL or other-language results are forbidden claims.
* Mitigation: none. Scope statement: Python 3.13 only.

## T-4 Extractor scalability and state dependence

* Description: the temporal extractor loops are O(U^2 L^2) in pure Python with no cap (`sbg/v5/temporal_genome_v5.py:374-382`; `reports/readiness/PAIR112_PROVENANCE.md`). Measured scaling: log-log exponent 2.068 on L and 2.003 on U on the synthetic grid, 2.020 on L on sampled real programs (`artifacts/readiness/P2_10_fits.json`, `synthetic_extractor_only.A_lnt=a+b*lnL+c*lnU.{exp_L,exp_U}`, `real_programs_extractor_only...exp_L`). Cost is also state dependent: for `ds_hash_table` a cold import of `random` adds importlib frames, so U is 69 cold versus 21 warm and L 3346 versus 3330 (`artifacts/readiness/P2_10_measurements.json` `results.0.{U,L}`; `artifacts/readiness/P2_10_extras.json` `results.3.{U,L}`); the frozen base record (U = 75, L = 3325, `results.0.rec_U`, `rec_L`) matches the cold state. A fresh-process extraction takes minutes; a single such pair does not finish on a 1-CPU VM.
* Discrepancy not closed: the repository's earlier statement of about 25 s per `ds_hash_table` variant cannot be reproduced on the interpreters tested (`PAIR112_PROVENANCE.md`, section 1d; `CONCLUSION_CHANGES.md` item 8). L1 stays a FROZEN-CODE-LIMITATION in the ledger.
* Scope bias: only 41 of 64 corpus programs qualify for the output-free protocol; the 23 excluded are mostly class-based, i.e. the stateful programs where a state genome should matter most, so the evaluation runs on "the easier half" (`docs/current/LIMITATIONS.md`, Protocol coverage).
* Mitigation: none; the extractor is frozen. Reported as a limitation, with the instruction to run heavy extraction on a multi-core host (REPRODUCE_DRAFT.md).

## T-5 Input-aliasing defect history and measured impact

* Description: until commit `d9d6380c` (2026-10-25) `protocol.synthesise_inputs` returned module-level battery lists, so an in-place sorter mutated its own inputs and later extractions in the same process saw sorted data (sort_heapsort: 8771 events cold, 8855 warm). The fix is one line (`copy.deepcopy(inputs)`, `reports/readiness/ALIASING_FIX.diff`; `docs/current/INPUT_ALIASING_DEFECT.md`). Artifacts produced before the fix (published, output_free_v6, QuixBugs and BugsInPy v7) carry the defect; V10 (committed 2026-10-30) and V9c artifacts were produced after it.
* Measured impact (`artifacts/readiness/ALIASING_IMPACT.json`, EXPLORATORY scratch re-runs on the Mac, CPython 3.13.5, `PYTHONHASHSEED=0`; script `experiments/readiness/p2_13_aliasing_impact.py`): V10 test, 641 evaluated pairs: no pair changed between frozen, fixed and fix-reverted code, AUROC 0.897048 in all (`datasets[0].frozen_vs_fixed.pairs_changed.sbg_v5` empty, `.auroc.sbg_v5.{a,b}`); V9c-val: 434 common pairs, none changed, AUROC 0.752952 in all (`datasets[1].frozen_vs_fixed`). The V10 population here (641 evaluated) differs from the 638-pair matched population behind 0.896768. BugsInPy and QuixBugs re-runs show small changes that are not attributable to aliasing for BugsInPy and are mixed with load-dependent timeouts for QuixBugs (`PHASE_0_REPORT.md`, section on aliasing). Output_free_v6 current-code versus frozen: 45 pairs differ (`artifacts/readiness/P2_12_repro_auroc.json`, claims AL1 and AL1b).
* Not established: the effect on the original published and output_free_v6 AUROCs was not turned into an interpretable AUROC difference beyond the P2_12 comparison; other in-place programs in train, dev and val "may be affected the same way and were not enumerated" (`INPUT_ALIASING_DEFECT.md`).
* Mitigation: the headline sets (V10, V9c-val) are shown unchanged by the fix. Pre-fix numbers stay labelled as produced by pre-fix code.

## T-6 Preregistration chronology

Derived from `git log` (commit timestamps, +0530) and `docs/current/TEST_SET_CHRONOLOGY.md`.

| Date | Commit | What happened (from messages and files) |
|---|---|---|
| 2026-08-20 | `35b614c9` | "pre-register hypotheses H7-H12 + Phase 0 gate before any dynamic execution" (message) |
| 2026-08-21 | `44096526` | Old benchmark and test-split result files committed together with dev results: "Test scores existed from the start of the project" (TEST_SET_CHRONOLOGY) |
| 2026-08-30 | `8ab2e4a1`, `e870860f`, `255499fa` | Representation repair and external sprints; "method and constants revised after test scores were visible" (TEST_SET_CHRONOLOGY) |
| 2026-09-28 | `9a9104fd`, `657281b6` | v6 benchmark, protocol corrections and the published/output_free_v6 test results in one commit; within-day order of execution not recorded |
| 2026-10-03 | `ad7b6559`, `dc09fe40` | Gate replaced; handoff; PHASE2 preregistration lists stages as pending |
| 2026-10-25 | `d9d6380c`, `410b3ae5` | Aliasing and entry-point fixes; message of `410b3ae5`: "correct false preregistration chronology" |
| 2026-10-29 10:11 | `ebb8c44e` | `FREEZE_V8.json` (code, weights, tau_v8, dataset hashes, success criterion) committed before any v8 test scoring (message); FREEZE_V8 `written_at` 04:41Z equals 10:11 +0530 |
| 2026-10-29 | `465be1b5`, `c0f6c6d4` | Amendment 1 (score non-stale pairs only after "first attempt stalled", aborted checkpoint "kept unread") and amendment 2 (chunked harness after a "third stall") |
| 2026-10-29 10:38 | `7958a04d` | v8 TEST run, single frozen run: SBG V5 0.693742 versus reversed edit size 0.875922, "NOT DEMONSTRATED" (`artifacts/paper_evidence/V8_TEST_EVALUATION.json` `VALID.predictors.sbg_v5.auroc`, `.edit_size_reversed.auroc`) |
| 2026-10-29 12:18 | `6dd5a0ff`, `8d3d4f03` | `FREEZE_V9.json` committed (message: "BEFORE val scores are opened"; `written_at` 06:48:00Z = 12:18:00 +0530), then v9 VAL result 37 s later; H1 to H3 supported, H4 not |
| 2026-10-30 | `c5bc130e` (18:02) | One commit holds the V10 generator, dataset, `FREEZE_V10.json`, `FREEZE_V10_SCORED.json`, frozen models, scored pairs and `V10_INDEPENDENT_EVALUATION.json`. `FREEZE_V10.json` `written_at` is 2026-10-30T12:15:42Z (17:45 +0530), status "FROZEN BEFORE ANY v10 PAIR WAS SCORED"; `FREEZE_V10_SCORED.json` says it was written after scoring and before any metric was computed |
| 2026-11-16 | `cb7d7d24`, `bff881fb` | Bugs.jar, Codeflaws and QuixBugs external reports committed (see LICENSES_PROVENANCE.md row 12) |
| 2026-12-12 to 13 | readiness commits | Phase 2 analyses, all post hoc after V10 numbers were known |

Observations that follow from the table (not interpretation of intent):

1. The old 13-program test split and the v6 split are observed and may not be called held out (TEST_SET_CHRONOLOGY; `FREEZE_V8` and later splits are new).
2. The V9 design (size-decoupled composed dataset) was written after the V8 test result was visible and is a reaction to it; the plan itself says "the v8 test split is already burned for this question" (`docs/current/EVALUATION_PLAN_V9.md`, limitations). The V10 hypothesis list H1 to H6 followed the V9 val outcome (H4 not supported there). V6 entered V10 as an experimental arm under a promotion rule evaluated on dev (`FREEZE_V10.json` `v6_promotion_rule_and_outcome`).
3. V10 programs were screened out of V8 by the token-Jaccard novelty rule (0.101 to 0.146 versus a 0.10 threshold, `generate_v10_independent.py` header), so the choice of which programs formed V10 depended on the V8 rules.
4. `PHASE2_PREREGISTRATION.md` "asserts that no Phase 2 result existed when it was written, but the v6 test result is in the repository at that date; the preregistration therefore does not protect the test split" (TEST_SET_CHRONOLOGY).
5. All Phase 2 analyses (baselines, ablation, power, label flip, multiplicity) postdate the V10 numbers and are exploratory.

What cannot be established from the repository: wall-clock execution order of the 2026-09-28 artifacts; whether the freeze commits were pushed before each run (commit timestamps are author-set and no remote log is stored); whether any V10 or V9 score was seen before its freeze (only the files' own statements); how many times each generator was run before the committed dataset; the number of design iterations behind the V9c composed dataset. Mitigation: freeze files with hashes exist for V8, V9, V10; none is a substitute for an independent timestamping service.

## T-7 Interpreter and hardware deviations; published-protocol gap

* Interpreters: the lockfile header and the Python-version note say artifacts were produced on CPython 3.13.15 (`requirements-lock.txt`; `docs/current/REPRODUCTION.md`). The freeze files of V8 and V10 record CPython 3.13.5 (`artifacts/final/FREEZE_V8.json` `python`; `artifacts/final/FREEZE_V10.json` `python`), so the single "frozen interpreter" statement is not uniform across artifacts (see PHASE7_notes.md). Interpreters actually tested in readiness work: 3.13.5 (Mac native), 3.13.15 (arm64 container `python:3.13.15-slim`), 3.13.18 (arm64 and s390x images) (`reports/readiness/MAC_ENV.md`; `PUBLISHED_PROTOCOL_GAP.md`). Hardware: Apple M4 Max arm64 and a 1-CPU s390x VM; x86_64 was never tested (`Containerfile.amd64` untested).
* Published protocol: a re-run of `run_main_evaluation.py --split test --protocol published` does not reproduce `artifacts/final/pairs_test_published.jsonl` on any tested interpreter, seed or host: 130 of 643 pairs differ in SBG V5 score on the Mac run (`artifacts/readiness/P2_15_gap_runs.json` `pairwise.frozen__vs__mac_py3135_seed0_run1.n_differing.sbg_v5`), max abs difference 0.009674 (`.max_abs_diff.sbg_v5`); on 3.13.15 113 pairs still differ (claim AL2). Cause only partly found: `res_object_pool` is explained by the interpreter patch version; `ds_hash_table` (PYTHONHASHSEED dependent), `file_config_parser` (call-level score) and two single pairs are unexplained (`PUBLISHED_PROTOCOL_GAP.md`). Same-machine reruns are byte-identical.
* Tolerance: Gate 0 closed as PASS WITH DISCLOSED DEVIATION using a tolerance of 0.05 per pair and 0.001 pooled AUROC that was **chosen after seeing the data** (observed maxima 0.0432 and 0.00053). Pooled published-protocol SBG V5 AUROC: frozen 0.545743 and re-runs 0.545801 to 0.545985 (`P2_15_gap_runs.json` `runs.<name>.auroc.sbg_v5`), near chance, so the published-protocol headline does not depend on the gap.
* The output_free_v6 half is closed with a documented cause: pre-fix code (`dc09fe40`) reproduces all 378 evaluated pairs; current frozen-hash code differs on 45 (`PHASE_2_REPORT.md`, reproduction status).
* Mitigation: disclosed here; V10 and V9c-val reproduce exactly on the Mac (ALIASING_IMPACT, 0 pairs changed; P2_8 full-input control reproduces 638 of 638 pairs with max abs difference 0.0, `P2_8_input_sufficiency.json` `frozen_reproduction_at_full_inputs`). Not mitigated for the published and output_free_v6 artifacts beyond the tolerance statement.

## T-8 Weights and thresholds are hand-set, not fitted

* Description: `distance_v5 = 0.50 d_v3 + 0.25 d_temporal + 0.25 d_state`; the weights are constants (`sbg/v5/distance_v5.py` lines 32-34) and were never fitted (`artifacts/readiness/P2_6_LOPO.json` `E_frozen_choices`; `docs/current/LIMITATIONS.md`, The distance function). Learned alternatives (M1, M2) were fitted on dev and do not generalise out of fold (claims P26.M0 to P26.M2; fixed-weight M0 out-of-fold AUROC on v6 train 0.665329, `B_v6_train_LOPO_weights_M1_M2.train_out_of_fold_pooled_auroc.M0.auroc`). The legacy threshold tau = 0.08 has no derivation record (`docs/current/THRESHOLD_PROVENANCE.md`); tau* = 0.072905 was derived from dev only (`P2_6_LOPO.json` `C_tau_star_LOPO_v6_dev.recomputed_matches_frozen` = true).
* Mitigation: none; "the representation is weak" is not separable from "these weights are wrong" (LIMITATIONS). Do not describe the weights as tuned or optimal.

## T-9 The headline depends on exact-zero scores and ties

* Description: SBG V5 on V10 is 0.896768 [0.862918, 0.921553] (`V10_INDEPENDENT_EVALUATION.json` `predictors.sbg_v5.auroc`). 34.6% of scores are exactly zero (`P2_4_METRIC_ROBUSTNESS.json` `V10.sbg_v5.exact_zero_rate.all` = 0.346395): 0.636364 of EQUIVALENT but 0.056426 of CHANGED pairs. Pessimistic ties 0.878706, optimistic 0.91483; excluding exact-zero pairs 0.811261 [0.721963, 0.879176] (417 pairs); V9c-val falls from 0.751372 to 0.596764 [0.533166, 0.66672] (`V9c-val.sbg_v5.auroc_excluding_exact_zero_pairs`). About two thirds of the AUROC comes from the indicator "CHANGED with a nonzero score versus EQUIVALENT scoring exactly zero" (`CONCLUSION_CHANGES.md` item 1; decomposition in `cross_label_pair_decomposition.by_zero_status`).
* The exclusion variant conditions on score > 0 and shifts prevalence, so it is a descriptive bound, not a competing estimate (script warning).
* Mitigation: report the headline together with these figures (CONCLUSION_CHANGES item 1). Not otherwise mitigated.

## T-10 A tuned random forest beats SBG V5

* Evidence (`artifacts/readiness/P2_1_baselines.json`; ledger R1, R2, P21a, P21b): random forest on execution statistics plus edit size, V10 0.947249, V9c-val 0.84345 (`datasets.<ds>.methods.RF_EX_tuned.auroc`); SBG V5 minus RF on V10 -0.050481 (`datasets.V10.SBG_V5_minus_RF_EX.delta`), on V9c-val -0.092078. Multiplicity (`P2_7_multiplicity.json`): V10 gap Holm-adjusted 0.053973 (not significant), BH 0.009424 (significant); V9c-val Holm-adjusted 0.022. The earlier hand-typed 0.9552 does not reproduce (R1x NOT_FOUND).
* Mitigation: not mitigated. The paper must say SBG V5 is below a tuned random forest on both sets, and describe the V10 gap as borderline under pooled Holm, significant under BH.

## T-11 Component ablation: the state component alone beats the full score

* Evidence (`artifacts/readiness/P2_3_COMPONENT_ABLATION.json`): V10 state alone 0.9171 [0.893309, 0.937922], delta versus full V5 +0.020332 [0.006861, 0.038667] (`V10.configs.single_state`), survives Holm (adjusted p 0.017991, claim P71o). The temporal component alone is 0.8070 on V10 and 0.6188 on V9c-val (`reports/readiness/tables/P2_3_COMPONENT_ABLATION.md`); dropping the state component is the only removal that lowers AUROC on both sets (`CONCLUSION_CHANGES.md` item 5).
* Mitigation: not mitigated; the combiner is frozen. Do not claim the temporal genome adds value.

## T-12 H4 is low powered, and the null is not equivalence

* Evidence: H4 delta 0.006299 [-0.068992, 0.068029], p 0.808596, Holm-adjusted 1.0 (`V10_INDEPENDENT_EVALUATION.json` `pre_declared_tests.deltas.H4_EX+V5_minus_EX`, `.holm`). 19 clusters; bootstrap SE 0.035724; minimum detectable effect at 80% power 0.1001 (alpha 0.05) and 0.1243 (Holm worst case) (`artifacts/readiness/P2_9_POWER.json` `bootstrap_se_of_delta`, `M1_analytic_normal.*.mde_power80`). The interval excludes true deltas above 0.068 (0.0763 at the Holm level; `observed_interval_exclusions`), but no equivalence margin was pre-declared and V9 dev and val H4 values (0.019, 0.021) lie inside the interval. Out-of-fold analogues on v9c train give H4 +0.079676 [0.060153, 0.097181] (`P2_6_LOPO.json` `A_v9c_train_out_of_fold_pooled`), which is a different, development-data quantity and does not contradict the V10 result.
* Mitigation: reported. Wording: "no statistically established gain; the study could not detect gains below about 0.10 AUROC".

## T-13 Negative external results

* QuixBugs canonical SBG V5 AUROC 0.3877 [0.2847, 0.5034] (claim Q1; `artifacts/paper_evidence/DIAGNOSTIC_EXTERNAL.json` `quixbugs_canonical.0.auroc`); BugsInPy 0.4099 [0.3262, 0.4939] (claim BP1; `bugsinpy.0.auroc`). Below chance in the original harness; the repaired-harness QuixBugs value 0.45625 is EXPLORATORY with a harness-change disclosure (Q2); BugsInPy rescored 0.4159 and 0.497 excluding SP-2 (A13a, A13b). Aliasing re-runs keep QuixBugs below chance under every variant (`ALIASING_IMPACT.json`).
* Required placement: these stay in the main results tables, not an appendix (`docs/current/STATISTICAL_PROTOCOL.md` section 9, item 4).
* Mitigation: none; the external units are few (55 BugsInPy units, QuixBugs 50 programs) and carry the same entry-discovery protocol as the main benchmark (`docs/current/LIMITATIONS.md`, External validation). No real-bug detection claim.

## T-14 V8 result and the edit-size confound

* Evidence: on the V8 test set SBG V5 scored 0.693742 [0.659291, 0.726558] while the reversed edit-size predictor scored 0.875922 [0.858786, 0.891749] (claims V8, A6, A6b), i.e. in that benchmark edit size is strongly (inversely) tied to the labels. V9c was built to decouple size, but "Edit size is not eliminated": forward edit-size AUROC is about 0.61 on train, dev and val (`docs/current/EVALUATION_PLAN_V9.md`); on V10 forward edit size is 0.6160 (`P2_1_baselines.json` `datasets.V10.methods.edit_size_forward.auroc`). V9c CHANGED variants are synthetic compositions, not natural bugs, and SP rewrites on top of a mutation may mask the mutation (plan, limitations).
* Mitigation: partly (matched-set design, edit-size baselines in every comparison, stratified AUROC in P2.5). The V8 negative result is not hidden.

## T-15 Few program clusters

* Evidence: the old test split has 13 programs (7 in scope for the output-free protocol), V9c-val 11, V10 19 (`docs/current/LIMITATIONS.md`; `V10_INDEPENDENT_EVALUATION.json` `n_programs`). The protocol itself calls an interval from k < 15 "highly uncertain" and the result "exploratory regardless of the point AUROC" (`STATISTICAL_PROTOCOL.md` section 3); V10 has 19 but V9c-val 11. Leave-one-cluster-out SBG V5 AUROC on V10 ranges from 0.892167 to 0.906182 (`P2_6_LOPO.json` `D_V10_leave_one_cluster_out_no_refit.sbg_v5_range`).
* Mitigation: none; a larger program-level sample is required.

## T-16 Output-differential comparison is circular on V10

* On V10 the output-differential predictor defines the labels (AUROC 1.0, listed but excluded from multiplicity correction as circular, `P2_7_multiplicity.json` `circular_not_tested`); on V9c-val the output-differential oracle is above SBG V5 (claims P22a, P22b; not significant under the global correction, P71e). "Output-free" is a property of the score, not a demonstrated benefit; no comparison claim is available (B11 stays forbidden).
* Mitigation: none.

## T-17 Label construction differs between V9c and V10

* V9c-val labels follow the transformation family (SP = EQUIVALENT, SC = CHANGED); V10 labels use the dynamic oracle (`PHASE2_8_notes.md`; `docs/current/EVALUATION_PLAN_V9.md`). V9c numbers can therefore inherit transformation-family label noise, and the pre-V10 development data had SP-8/SP-11 EQUIVALENT-label defects found and fixed only for V10 (`artifacts/paper_evidence/INDEPENDENT_EVALUATION_LIMITATIONS.md` section 1; commit `c5bc130e` message). A benchmark label defect in SP-2 is documented in `docs/current/BENCHMARK_LABEL_DEFECT_SP2.md` and 7 of 40 BugsInPy SP-2 negatives were invalid (commit `8386eb5e` message).
* Mitigation: V10 oracle labels; V9c unchanged. Not mitigated for V9c.

## T-18 Hand-typed and unscripted numbers in earlier reports

* The random-forest 0.9552 and the SeqCoBench figures S1 to S3 come only from a CSV with hand-typed values; one column is named `auroc_rf_conv_exec_edit` while its verdict says token bag (`PHASE_1_REPORT.md`). Bugs.jar and Codeflaws reports quote perfect AUROC and are not in the ledger (LICENSES_PROVENANCE.md row 12). Roughly 68 number occurrences trace only to NOT_REPRODUCED claims (`PHASE_1_REPORT.md`, Caveats).
* Mitigation: the claims ledger and `scripts/check_claims.py` exclude NOT_FOUND values; these numbers must not enter the paper unless regenerated by a script.

## T-19 The statistical pre-specification and the code differ

* `docs/current/STATISTICAL_PROTOCOL.md` section 4 specifies a paired cluster bootstrap permutation test and names `analyse_results.py` for Holm; the implemented paired p-value is a bootstrap sign-proportion (`sbg/statistics.py:228-231`) and Holm lives in `sbg/statistics.py:283`. The noise-floor default is 500 shuffles in code (`:245`), 2000 in the document and in P2.5 (see STATISTICS_APPENDIX.md sections 3 and 6).
* Mitigation: disclosed; the paper must describe the implemented procedure.

## T-20 Platform coverage

* `tests/test_tracer_isolation.py` aborts (rc 134) on the Apple system Python 3.9.6 and passes in the arm64 container on 3.13.18 (`reports/readiness/KNOWN_ISSUES.md` KI-1); the full suite passed in the s390x container (803 passed, 4 skipped, `PHASE_0_REPORT.md`) and on arm64 (`PHASE0_6_mac_container.md`). Heavy reproduction (`make reproduce-all`) has not been run to completion in a container; x86_64 is untested. CI runs 3.9 and 3.13, but distance values differ between them (T-3).
* Mitigation: partly (container images, `PYTHONHASHSEED=0`); see REPRODUCE_DRAFT.md for what is expected to match.

## Close-out additions (2026-12-14, all EXPLORATORY; ledger claims in parentheses)
- **T-21 Cluster bootstrap is anticonservative under this score structure.** A parametric simulation (artifacts/readiness/P3_3d_bootstrap_sim.json; claims P3d1, P3d2) gives a Type I rate above the nominal level and coverage below 95 percent at 19 and 11 clusters, worse at 11. Reported intervals and p-values (V10, V9c-val, H1 to H6) should be read as somewhat too narrow. Not mitigated; the frozen helper was not changed. The simulation is one parametric family with assumed heterogeneity.
- **T-22 Output-silent CHANGED pairs in V9c-val** (claim P3b1): labels there come from the transformation family, and roughly three in ten CHANGED pairs show no output difference on the 11 inputs. The pooled V9c-val value is adopted as the less favourable reading (claim P3b2).
- **T-23 Trace-hash baseline** (claims P3a1, P3a2): a simple "did the trace change" indicator reaches a large part of the headline; it differs on about half of EQUIVALENT pairs, so SBG V5 is above it but not by an overwhelming margin on V9c-val.
- **T-24 Dropped pairs** (claim P3c1): three non-terminating V10 CHANGED pairs fall out of the matched headline population; worst and best case bounds move the headline by under 0.01.
- **T-25 V10 re-extraction in the planned independent-run container** (claim P3F) is identical to the frozen file (0 differences), which supports using that container for the one-shot run; the published-protocol gap (AL2) remains.

## Label validity (added 2026-12-14)
- **T-26 Label validity.** Labels are equivalence on a declared set of inputs, produced by an oracle that runs one entry function per program with 11 generic inputs. (a) An AI-assisted blind audit of 60 independent-set pairs (not an independent human audit; the auditor is from the model family that helped build the pipeline, and some variants carry telltale text) reported 10 disagreements with the oracle, 7 of them in the S2 EQUIVALENT stratum, so the independent set is not scored (`reports/readiness/P4_LABEL_AUDIT_REPORT.md`; figures as provided, result files pending). (b) For V10, the question of how many mutations sit in functions the oracle never calls is answered in `reports/readiness/V10_LABEL_COVERAGE.md` (report only; no label changed). Evidence: ledger entry LV1. Not mitigated.
- **Limitations that must accompany any claim:** label validity (this entry); the anticonservative cluster bootstrap (T-21); zero and tie sensitivity of the headline (P24 entries, P216a); the matched-set edit-size result (M1, M2: forward edit size is not beaten on matched sets); licence risks (`LICENSING_DECISIONS.md`).
