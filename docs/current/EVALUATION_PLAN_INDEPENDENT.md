# EVALUATION PLAN INDEPENDENT -- preregistration of the third-party-program evaluation (Phase 4)

Status: written 2026-12-13, BEFORE any SBG score, SBG component score, edit-size score or any other predictor score exists for any program in
`benchmark/independent/`. The SHA-256 of this file is stored in `benchmark/independent/FREEZE_MANIFEST.json` (built and re-verifiable with
`experiments/readiness/p4_freeze_manifest.py`). The scoring run is single-use and is executed by the lead only. Nothing in this plan may be changed after
the manifest is built; a change requires a new manifest and is disclosed as a deviation.

## 1. What this set is, and what it is not

* The BASE programs are written by other people: 60 single-file Python programs from two MIT-licensed repositories (TheAlgorithms/Python, keon/algorithms),
  pinned by commit (`benchmark/independent/PROVENANCE.csv`). Counts are in `benchmark/independent/selection_summary.json`.
* The VARIANTS are synthetic and are produced by our own transformers (frozen SP/SC transformers of `benchmark/transformations/` plus the new NF family
  in `experiments/readiness/p4_build_variants.py`). Hence the set is "independent programs, synthetic edits": it is NOT a set of real bugs and supports no
  real-bug claim. The V10 set (`benchmark/datasets/v10_independent`) remains same-author and synthetic and must be described as such.
* Labels are dynamic-oracle labels on DECLARED INPUTS ONLY (section 5). EQUIVALENT means "no observed difference on the declared inputs", never proved equivalence.
* Output-reading predictors are label-circular here (the labels are defined by output comparison on B1, which includes the inputs the harness traces). An
  output-differential predictor is therefore NOT a comparator in this plan and none is run; any such number would be 1.0 by construction on B1.

## 2. Population and strata

* S1 (primary, confirmatory): matched sets as in V10: EQUIVALENT = SP_t(p); CHANGED = SP_t(SC_k(p)), same SP type t, same seed (0), same program p; both
  members required; SC_k by the score-free rotation starting at index(t) (<= 3 candidates tried, first oracle-validated used). Primary population = matched sets
  in which both members are evaluated by the harness (identical to `evaluate_v10.py`). Cluster = base program.
* S2 (secondary, exploratory): NF family (builtin swap, loop-order flip, memoise recursion, alias elision), unmatched, label from the oracle only.
* The non-SP/SC requirement is met by S2 (NF-1..NF-4 are neither SP-1..12 nor SC-1..14).

## 3. Hypotheses (confirmatory = on S1 only; Holm over H1-H6, alpha = 0.05; identical to `evaluate_v10.py`)

* H1 AUROC(sbg_v5) > 0.5 (program-cluster permutation, one-sided, 2000 permutations, seed 42). PRIMARY METRIC: AUROC of sbg_v5 with the 95 % program-cluster
  bootstrap CI (`sbg.statistics.cluster_bootstrap_ci`, 2000 resamples, seed 42).
* H2 AUROC(M_E+V5) - AUROC(M_E); H3 AUROC(sbg_v5) - AUROC(edit, forward); H4 AUROC(M_EX+V5) - AUROC(M_EX); H5 AUROC(sbg_v6) - AUROC(sbg_v5) (V6 arm is EXPERIMENTAL);
  H6 AUROC(M_EX+V6) - AUROC(M_EX). Paired program-cluster bootstrap (2000, seed 42), two-sided. Models M_* and Youden thresholds are the frozen
  `artifacts/final/V10_MODELS_FROZEN.json` (fitted on v9c train); nothing is refit, retuned or re-thresholded on the new set.
* Claims allowed from the outcome: H1 rejected after Holm means "sbg_v5 ranks CHANGED above EQUIVALENT synthetic variants of third-party programs above chance on the
  declared inputs". "Beyond edit size" requires H2 rejected after Holm AND CI lower bound > 0. No other reading is licensed.

## 4. Program selection rules (fixed before looking at any SBG behaviour; implemented in `experiments/readiness/p4_select_programs.py`)

Candidates: every `*.py` at the pinned commits. Static rules S1-S8 (path, size 15-200 code lines, stdlib-only with a forbidden list, no open/input/exec/eval
outside the main guard, restricted module level, no GPL/CC/all-rights-reserved text, `select_entry_structural` succeeds, if + loop-or-recursion + return);
dynamic rules D1-D4 inside Podman on the frozen B1 battery (loads, no per-call timeout, deterministic under PYTHONHASHSEED 0 and 1, >= 6 of 11 inputs return,
>= 3 distinct results). Selection: first Q = 2 eligible files per stratum (TheAlgorithms top directory; keon `algorithms/<subdir>`) in sorted path order, then the 60
smallest `sha256("p4-v1|<repo>|<path>")`. Every rejected candidate with its rule is in `EXCLUSION_LOG.csv`. Licences: only MIT/BSD/Apache-2.0/PSF/CC0/Unlicense.
Informational novelty vs the existing corpus (not a rule): `artifacts/readiness/P4_NOVELTY_INFO.json`.

## 5. Labels (dynamic oracle, `experiments/readiness/p4_oracle.py`, Podman, `--network none`, read-only root, memory/pid limits, 2 s per call, 90 s per file)

* B1 = the 11 frozen protocol inputs the harness traces; B2 = 12 further fixed inputs per type family not traced by the harness.
* Compared per input: return value, exception type+message, post-call arguments, stdout.
* EQUIVALENT iff identical on all B1 and B2 inputs. CHANGED iff different on >= 1 B1 input. Equal on B1 but different on B2: label ambiguous, pair excluded (logged in
  `BUILD_REJECTIONS.csv`). Timeouts or load failures: excluded. Variant whose structurally selected entry has a different interface from the base: excluded.
* A human audit of 60 sampled pairs (`reports/readiness/P4_label_audit_sample.csv`) is reported when a second person fills it; disagreement rates are reported as label noise, labels are not changed.

## 6. Comparators (all computed by the one frozen harness, same pair set, no selection)

edit (forward and reversed), exception_fraction, call_count, coverage_size, static_ast, static_token, sbg_v3/temporal/state components, the frozen logistic models.
Reported even if they beat SBG; a loss is reported as a loss.

## 7. Multiplicity, confirmatory vs exploratory

* Confirmatory: H1-H6 on S1, Holm (alpha 0.05, six tests). Everything else is EXPLORATORY and labelled so: supplementary deltas (identical list to `evaluate_v10.py`), S2 stratum,
  per-source-repository results, per-program AUROC, per-family zero rates, matched-set concordance, edit-size-stratified AUROC, tie and exact-zero variants, worst-case bound for unevaluated pairs.
* No analysis is added after the run. Subgroup results are never used to re-define the population.

## 8. Ties and exact zeros (reported for sbg_v5, sbg_v6, edit, exception_fraction)

Every headline AUROC is reported with ties counted as 0.5 (frozen `sbg.statistics.auroc`, the primary), and also pessimistic (ties 0), optimistic (ties 1), the number of tied
cross-class pairs, and the AUROC (average/pessimistic/optimistic, with CI) after removing all pairs whose score for that predictor is exactly 0, with the number removed.
The exact-zero rates by class are in the evaluation JSON. The primary result is the average-ties, all-pairs value; if the pessimistic value differs in the sign of the H1 conclusion, both are stated.
Unevaluated S1 pairs: the primary population excludes them (as V10); `extras.sbg_v5_unevaluated_worst_case` re-scores them pessimistically for SBG (unevaluated CHANGED = 0, unevaluated EQUIVALENT = 1).

## 9. Minimum detectable effect (design approximation, `experiments/readiness/p4_mde.py` -> `artifacts/readiness/P4_MDE.json`)

Normal approximation with V10 bootstrap SEs scaled by sqrt(19/K), K = programs with matched sets. It assumes V10-like within-program structure and is probably optimistic (one seed per cell instead of three, more heterogeneous programs).
Values are in the artifact; an effect below the stated MDE that is non-significant is inconclusive, not evidence of absence. No equivalence margin is pre-declared, so "no difference" is never claimed from a non-rejection.

## 10. Exclusion rules fixed in advance

Pair-level: harness `evaluated = false` (tracer failure, timeout, unsupported entry) -> excluded from the primary population and counted; matched set with one unevaluated member -> both members dropped.
No pair, program or family is removed after the run for any reason related to scores, labels or edit size. Programs are never removed because SBG performs badly on them.

## 11. Design checks done before the run (no predictor evaluated)

Edit-size distribution overlap by label class and transformation: `artifacts/readiness/P4_EDIT_SIZE_OVERLAP.json`, `reports/readiness/tables/P4_edit_size_overlap.md`
(histogram overlap coefficient and IQR rule fixed in the script; no AUROC or rank statistic). Edit size is not eliminated as a cue in S1 by construction (CHANGED contains the SP rewrite plus the mutation); H2/H3 are the tests that address it.

## 12. Outcomes reported whatever they are; stop rules

* All of H1-H6 with CIs, the comparators, and the strata results are reported whether SBG wins, ties or loses; negative or null H1-H6 appear in the main table.
* The harness is run ONCE. If it crashes before writing the scored file, the identical command may be re-run after the cause is fixed only if the fix does not touch any hashed file; otherwise a new manifest and an explicit deviation record are required.
  `artifacts/independent/` must be empty before the run; the harness refuses otherwise. A completed run is never repeated, re-split or re-thresholded.
* No dataset file may change after the manifest; the harness refuses on any hash mismatch.

## 13. Known limitations (stated in advance)

Variants synthetic; labels on declared inputs only (oracle noise possible: equivalence not proved, B2 only 12 extra inputs); only two source repositories and mostly algorithm-textbook code;
programs selected by static/dynamic eligibility so exception-heavy and I/O-heavy code is absent; the entry-point policy picks one function per file; execution in the container (CPython 3.13.18) differs from the 3.13.15/3.13.5 builds used earlier (patch drift documented in `docs/current/PYTHON_VERSIONS.md`); SC/SP transformers are the same code family as V10, so transformation-family bias is shared with V10.
