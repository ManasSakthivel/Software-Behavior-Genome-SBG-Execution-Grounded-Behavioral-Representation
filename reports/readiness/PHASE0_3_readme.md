# Phase 0.3: README rewrite, number sources

All paths under `artifacts/paper_evidence/` unless noted.

| README number | Source |
|---|---|
| V10 638 pairs, 19 programs; SBG V5 0.897 [0.863, 0.922]; Holm p 0.003 | V10_INDEPENDENT_EVALUATION.json (predictors.sbg_v5; pre_declared_tests.holm) |
| Edit forward 0.616 [0.606, 0.628] | V10_INDEPENDENT_EVALUATION.json predictors.edit |
| Stratified 0.875 / edit 0.500 | V10_INDEPENDENT_EVALUATION.json edit_size_exact_stratified |
| H2 +0.254 [0.218, 0.285]; H3 +0.281 [0.244, 0.308]; H4 +0.006 [-0.069, 0.068], Holm 1.0; H5 +0.0029 [0.0003, 0.0060], Holm 0.090 | V10_INDEPENDENT_EVALUATION.json pre_declared_tests |
| M_EX 0.791 [0.718, 0.851] | V10_INDEPENDENT_EVALUATION.json predictors.M_EX |
| V9c-val 432 pairs, 11 programs, 0.751 [0.706, 0.794]; H4 +0.021 [-0.005, 0.048], p 0.117 | V9_VAL_EVALUATION.json v9c_matched |
| V8 test 956 pairs, 22 programs; SBG 0.694 [0.659, 0.727]; reversed edit 0.876 [0.859, 0.892] | V8_TEST_EVALUATION.json VALID |
| QuixBugs 0.388 [0.285, 0.503], 152 pairs, 40 programs; BugsInPy 0.410 [0.326, 0.494], 147 pairs, 39 bugs | DIAGNOSTIC_REPORT.md (also RESEARCH_STATUS.md, EXTERNAL_RESCORE_V8.json committed_v7 for BugsInPy) |
| Real-bug pairs scoring 0: 26 of 41 (BugsInPy); AUROCs about 0.45-0.51, CIs include 0.5 | EXTERNAL_RESCORE_V8.json; DIAGNOSTIC_REPORT.md line 60; DIAGNOSTIC_EXTERNAL.json |
| SC-6: 17 of 23 | CLAIM_TO_EVIDENCE_MATRIX.md A12 (from V10_INDEPENDENT_EVALUATION.json changed_zero_rate_by_sc_family; not recomputed) |
| 92 % changed-has-larger-edit | CLAIM_TO_EVIDENCE_MATRIX.md A7 (not recomputed) |
| H4 leaves about 0.05-0.07 open | CLAIM_TO_EVIDENCE_MATRIX.md A8/B3 |
| 50 % prevalence | CLAIM_TO_EVIDENCE_MATRIX.md A14, B9 |
| Withdrawn: 0.601, 0.105, 259 pairs, 7 programs, 0.967 reversed edit | docs/CLAIMS_REGISTRY.yaml C016, C021 (and previous README) |
| CPython 3.13 artifacts | docs/current/REPRODUCTION.md |

## Not sourced

- Random forest 0.9552 on V10: not found. Only 0.9552 hit is an SP-2 equivalent zero-rate (sbg_v5) in V4_DEV_EVALUATION.json. Omitted; README says it could not be located.
- User-supplied BugsInPy/QuixBugs 0.410/0.388 are the frozen-v7 values; v8 rescored values (0.416 / 0.384; 0.497 / 0.444 excluding SP-2) are in EXTERNAL_RESCORE_V8.json but not in README.

## Side effects to note

- The old generated results block (`<!-- BEGIN/END GENERATED RESULTS -->`) was removed. `make readme` / `experiments/final/assemble_readme.py` and consistency check C8 (`check_readme_block`) require those markers and will fail until updated or the generated block is dropped from the pipeline.
- Container targets are not in the Makefile yet (another agent); `reproduce-all` exists now.
