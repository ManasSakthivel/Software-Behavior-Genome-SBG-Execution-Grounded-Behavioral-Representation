# Rehearsal report (Phase 4, Amendment 1)

Purpose: execute the FULL `--score` code path (tracing workers, scoring, evaluation, extras, run record) once, on data that is not the independent set, so that crashes happen before the single frozen run. Rehearsal numbers are NOT results: the fixture is V10 (same-author, already analysed). No score was computed on `benchmark/independent` programs; `artifacts/independent` does not exist after every run below.

## Fixture
Rule (stated in `benchmark/independent/REHEARSAL_FIXTURE.json`, regenerated and compared by the harness): from V10 `pairs_test.jsonl`, matched-complete evaluated population, base programs sorted by id, the first 5 whose matched pairs contain both classes; the fixture is all their pairs. Programs: ds_min_heap_array, ds_ranked_set, ds_union_find, graph_alien_dict, graph_cycle_detection_dfs; 148 pairs, 74 matched sets.

## Command and isolation
`p4_score_independent.py --rehearsal --rehearsal-dir <dir>` (default `artifacts/readiness/rehearsal/run`). Every write goes through `guarded_write`/`check_writable`: in rehearsal mode a path equal to or inside `artifacts/independent` (after symlink resolution) raises SystemExit; in frozen mode any path outside it is refused. The rehearsal directory must be empty. Tests: `tests/test_p4_rehearsal.py` (dir, subdir, symlink, patched `FROZEN_OUTDIR`, both guard directions, `--rehearsal --score` refused, `artifacts/independent` absent afterwards).

## Runs
| Environment | Interpreter | Result | Output directory |
|---|---|---|---|
| Mac, pyenv | CPython 3.13.5, PYTHONHASHSEED=0 | completed; 148/148 evaluated | `artifacts/readiness/rehearsal/mac_3.13.5/` |
| Container `localhost/sbg-repro:local` (image id 9c453e006918, digest sha256:0810388095f40e58c3d5a04012d7aa660e0be263e1b7fcfdb43fb26504535cfc as shown by `podman images --digests`), `--network none --read-only`, repo mounted read-only, only the rehearsal dir read-write | CPython 3.13.18 | completed; 148/148 evaluated | `artifacts/readiness/rehearsal/container_3.13.18/` |

Source: `REHEARSAL_RECORD.json` in each directory.
* Traced scores equal the frozen V10 scored file exactly for sbg_v5, sbg_v6, exception_fraction, call_count and coverage_size on all 148 pairs, on both interpreters (max abs diff 0.0); evaluated flags: 0 mismatches.
* Trace hashes: none missing on evaluated rows; the raw and alpha hashes are identical on Mac 3.13.5 and the container 3.13.18 for all 148 pairs (the hash is stable across the two builds, under PYTHONHASHSEED=0).
* The evaluation JSON contains RF_X, RF_EX, trace_hash_differs, trace_hash_alpha_differs, the `amendment1_pre_stated` block (co-primary concordance, paired concordance deltas, AUROC deltas) and the extras.
* Dry-run on full V10 (`--dry-run-v10`): 0 mismatches, now also checking RF_X/RF_EX AUROC against `P2_1_baselines.json` (0.909209 / 0.947249), the frozen matched-set concordance (M1/M2) and the post-hoc concordance delta edit minus SBG (M3: +0.023511 [-0.010526, +0.062139]), all reproduced exactly (`artifacts/readiness/P4_harness_dryrun_v10.json`).
* `manifest_verify_mismatches` is non-zero in the records: the manifest predates the amendment; expected until the lead rebuilds it.

## Bugs found and fixed
1. First Mac rehearsal: the pipeline completed but the record step crashed because `p4_freeze_manifest.collect()` raised on a hashed file that did not exist yet (`tests/test_p4_rehearsal.py`). `sha()` now returns "MISSING" for absent files, so `verify` reports a mismatch instead of crashing. That partial output was moved out of the repository (scratch), not reused.
2. The worker re-read `pairs.jsonl` from a module global, which a subprocess cannot redirect; the worker now takes `--pairs`.
3. `_MODE` (rehearsal flag) leaking between in-process calls was set explicitly at the start of `frozen_run`.
No result-affecting change was made after seeing any independent-set score (none exists).

## Tests
`podman run --rm --network none --read-only --tmpfs /tmp -v $PWD:/repo:ro -e PYTHONHASHSEED=0 -w /repo localhost/sbg-repro:local python -B -m pytest -p no:cacheprovider tests/test_p4_harness.py tests/test_p4_dataset.py tests/test_p4_rehearsal.py` : 29 passed (CPython 3.13.18). The full suite was not run on macOS system Python 3.9. Tests that parse independent programs skip below Python 3.13.

## Not rehearsed
The frozen path itself (`--score --confirm-frozen-run`) is not executable until the manifest is rebuilt with the environment record; its guards (manifest, interpreter version, non-empty directory, crash rule) are tested with a stubbed pipeline. The S2 (NF) stratum, unevaluated pairs and the harness-timeout fallback are not exercised by the V10 fixture (no S2 pairs; 0 unevaluated).
