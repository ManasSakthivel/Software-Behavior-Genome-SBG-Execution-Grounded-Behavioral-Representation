# Phase 4 report: independent evaluation set, preparation only

Gate: PASS for preparation (Amendment 1 below supersedes the manifest and harness described here; the manifest must be rebuilt) (all deliverables exist; no SBG, component or baseline score exists on the new programs). The frozen scoring run is NOT RUN: waits for the lead.

## Built
* Preregistration: `docs/current/EVALUATION_PLAN_INDEPENDENT.md` (hypotheses H1-H6 as in evaluate_v10, AUROC + program-cluster bootstrap seed 42 / 2000, Holm, ties/zeros, MDE, exclusions, stop rules).
* Programs: 60 third-party single-file programs (34 TheAlgorithms/Python, 26 keon/algorithms, both MIT; commits 9059f70e..., bd1d152f...), `benchmark/independent/base/`, `PROVENANCE.csv`, `EXCLUSION_LOG.csv` (1981 rows), `selection_summary.json` (script `experiments/readiness/p4_select_programs.py`). 2041 candidates, 648 statically eligible, 409 dynamically eligible, 60 selected. Rejections by rule are in `selection_summary.json`.
* Variants: `experiments/readiness/p4_build_variants.py` (seed 0), `benchmark/independent/variants/`, `pairs.jsonl` (V10 schema plus `stratum`), `BUILD_REJECTIONS.csv`. S1 matched SP/SC sets: 280 sets (560 pairs), 56 programs. S2 new NF family (builtin swap, loop-order flip, memoise recursion, alias elision): 98 pairs (46 CHANGED, 52 EQUIVALENT), unmatched. Total 658 pairs, 58 programs. One base program became unusable in the oracle rerun (timeout/load; `oracle/oracle_run_log.json`).
* Oracle: `experiments/readiness/p4_oracle.py`, run in Podman (`localhost/sbg-repro:local`, image id 9c453e006918..., CPython 3.13.18, `--network none`, read-only root, caps dropped, memory 3g, pids 512, 2 s per call, 90 s per file). Labels `labels.jsonl`, records `oracle/oracle_records.jsonl`, log `oracle/oracle_run_log.json` (its `elapsed_s` is wall clock inflated by host sleep; ignore it). Label counts: S1 280 CHANGED / 280 EQUIVALENT; S2 46 / 52. Equivalence holds on the declared inputs (B1 = 11 harness inputs, B2 = 12 extra) only.
* Label sensitivity from oracle outputs alone (`labels.jsonl`, field `n_b1_inputs_differing`): 26 of 326 CHANGED pairs (8.0 %) differ on exactly one of the 11 B1 inputs (V10: 39 of 319, `artifacts/readiness/P2_8_input_sufficiency.json`). Distribution of differing inputs per CHANGED pair is in `labels.jsonl`.
* Edit-size overlap (design only, no AUROC): `artifacts/readiness/P4_EDIT_SIZE_OVERLAP.json`, `reports/readiness/tables/P4_edit_size_overlap.md`. Normalised-size histogram overlap coefficient: S1 0.8607, S2 0.7074, all 0.8294; IQRs overlap; no stratum is flagged size-separable (rule in the script, fixed beforehand). Note edit size is not removed as a cue (CHANGED contains the SP rewrite plus the mutation), as in V9.
* Novelty (informational): `artifacts/readiness/P4_NOVELTY_INFO.json`, 10 of 58 programs have max token-Jaccard > 0.10 vs the existing corpus; not a selection rule.
* MDE: `artifacts/readiness/P4_MDE.json` (script `p4_mde.py`), K = 56 programs, 280 sets; approximate and probably optimistic (see plan section 9).
* Audit sample: `reports/readiness/P4_label_audit_sample.csv`, 60 pairs (15 per stratum x label), seed 42, `human_label` and `notes` empty.
* Harness: `experiments/readiness/p4_score_independent.py`. Dry run on V10 only (`--dry-run-v10`, no tracer): sbg_v5 AUROC 0.896768 (0.897 at 3 dp; 0.8968 at 4 dp, so the brief's "0.8970" is the 3-dp value), every predictor/CI/delta equal to `artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json`, 0 mismatches (`artifacts/readiness/P4_harness_dryrun_v10.json`).
* Tests: `tests/test_p4_harness.py`, `tests/test_p4_dataset.py`: 11 passed in the container (`podman run ... localhost/sbg-repro:local python -B -m pytest -p no:cacheprovider tests/test_p4_harness.py tests/test_p4_dataset.py`). Covers refusal without `--confirm-frozen-run`, refusal outside a container, refusal on manifest mismatch, worker mode internal, V10 dry-run reproduction, dataset invariants and absence of predictor scores.

## Hash manifest
`benchmark/independent/FREEZE_MANIFEST.json` (726 dataset files, plan, 3 label files, 18 frozen files all matching `hashes_start.json`, harness, build scripts and tests, 91 frozen-dependency files, generation date 2026-12-13). Verification: `python3 experiments/readiness/p4_freeze_manifest.py verify` returned MANIFEST VERIFIED on the Mac (3.13.5) and in the container. Any later edit to a hashed file (including the plan, harness or tests) invalidates it; if the lead edits anything, rerun `build` (refused once `artifacts/independent` is non-empty).

## Single frozen scoring run
NOT RUN: waits for the lead.
```
cd /Users/manassakthivel/Desktop/SBGFINAL/sbg && mkdir -p artifacts/independent && podman run --rm --network none --memory 6g --cpus 4 -v $PWD:/repo:ro -v $PWD/artifacts/independent:/repo/artifacts/independent:rw --userns keep-id -e PYTHONHASHSEED=0 -w /repo localhost/sbg-repro:local python -B experiments/readiness/p4_score_independent.py --score --confirm-frozen-run
```
It verifies the manifest, refuses if `artifacts/independent` is non-empty, scores with the frozen extraction (V5 and experimental V6 on the same traces), writes `pairs_independent_v6exp.jsonl`, `INDEPENDENT_EVALUATION.json`, `RUN_RECORD.json`. The `--score` path itself was never executed.

## Risks
* Oracle label noise: equivalence only on 23 declared inputs; EQUIVALENT pairs may hide differences, and CHANGED labels with a single differing input (8.0 %) may be fragile under the harness's own trace.
* Selection effects: only two repositories; eligibility drops exception-heavy, I/O-heavy and non-stdlib code; the entry policy picked private helpers in some files (e.g. a kd-tree file whose selected entry is `_sq_dist`); 10 programs have Jaccard > 0.10 to the old corpus.
* Variants are synthetic, SP/SC code is shared with V10; a CHANGED pair is SP(SC(p)); NF pairs are only an exploratory stratum.
* Execution environment: oracle and the frozen run use CPython 3.13.18 in the container, earlier artifacts used 3.13.5/3.13.15.
* The V10 frozen AUROC is 0.896768; any document quoting "0.8970" should say 0.897.
* An output-differential comparator is label-circular here and deliberately omitted.

## No-score check
No file under `benchmark/independent` or `artifacts/independent` contains a predictor score: `artifacts/independent` does not exist; `tests/test_p4_dataset.py::test_no_predictor_score_in_new_data` passes; a grep for `"sbg_v5"`/`"auroc"` keys over `benchmark/independent` found nothing. Edit-size per-pair values were never written (only aggregate overlap).

## Amendment 1 (2026-12-13, before any scoring; disclosed deviation following red-team review R1-R10)
Nothing was scored on `benchmark/independent`; `artifacts/independent` is absent. Plan text: `docs/current/EVALUATION_PLAN_INDEPENDENT.md`, section "Amendment 1" (new comparators, outcome table, crash rule; "confirmatory" wording replaced).
* New pre-stated comparators in the one-shot run: (a) matched-set concordance, co-primary with pooled AUROC (claims M1/M2/M3 are the V10 analogue); (b) trace-hash inequality (raw and function-name-canonicalised), computed by wrapping the frozen `extract_temporal` in the worker (no p3 script exists; no frozen file edited); (c) tuned execution-statistics random forests RF_X and RF_EX fitted on v9c train+dev only (`p4_export_forest.py`, hyperparameters equal to P2.1's choice, max_depth None / min_samples_leaf 5), exported to `benchmark/independent/FOREST_RF.json` (2.1 MB, stdlib-only), predictions bit-for-bit identical to scikit-learn 1.7.2 on 638 V10 pairs (`artifacts/readiness/P4_FOREST_EXPORT.json`), evaluated by `p4_forest_predict.py`.
* Harness: `--rehearsal`, `--write-fixture`, single pipeline function shared by rehearsal and frozen run, write guards, crash handling, interpreter-version check against the manifest. Rehearsal results: `reports/readiness/REHEARSAL_REPORT.md`; tests: `tests/test_p4_rehearsal.py` (29 passed in the container together with the two older P4 test files).
* Manifest script ready for the lead: extra files (Containerfile, REPRODUCE.md, FOREST_RF.json, REHEARSAL_FIXTURE.json), `environment` record (image digest `sha256:<64 hex>`, interpreter version) from `--image-digest/--interpreter-version` or `--env-file`; `verify` fails when missing. State now: `verify` FAILS (expected: the manifest was not rebuilt; plan, harness, scripts and tests changed and new files are not in it). The lead must run `p4_freeze_manifest.py build --image-digest ... --interpreter-version ...` after Containerfile and REPRODUCE.md settle, then create the annotated tag.
* Run command (unchanged):
```
cd /Users/manassakthivel/Desktop/SBGFINAL/sbg && mkdir -p artifacts/independent && podman run --rm --network none --memory 6g --cpus 4 -v $PWD:/repo:ro -v $PWD/artifacts/independent:/repo/artifacts/independent:rw --userns keep-id -e PYTHONHASHSEED=0 -w /repo localhost/sbg-repro:local python -B experiments/readiness/p4_score_independent.py --score --confirm-frozen-run
```
* Crash rule: if `--score` fails before any file is written into `artifacts/independent`, fix and rerun is allowed and must be logged here (failure, fix, new manifest if a hashed file changed); if any file was written, no rerun is allowed and the partial output (with `RUN_ERROR.json`) is reported as is.

