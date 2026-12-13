# Phase 7 notes: facts that could not be established (documentation half)

Files written: LICENSES_PROVENANCE.md, STATISTICS_APPENDIX.md, THREATS_TO_VALIDITY.md, REPRODUCE_DRAFT.md, this file. Nothing outside these was edited; no git writes.

## Not established from the repository

1. Which interpreter produced which frozen artifact. `requirements-lock.txt`, `docs/current/REPRODUCTION.md` and the BugsInPy manifest say 3.13.15; `artifacts/final/FREEZE_V8.json` and `FREEZE_V10.json` record CPython 3.13.5. The Phase 0 text "frozen CPython 3.13.15" is therefore true for the September published artifacts but not recorded for V8/V10. The V10 numbers reproduce exactly on Mac 3.13.5 (ALIASING_IMPACT.json), consistent with 3.13.5 for V10.
2. Digest of the `python:3.13.15-slim` image used for gap run c2 (not recorded). A multi-arch index digest for `python:3.13-slim` (not recorded).
3. Hardware, hash seed and wall time of the original frozen published run (only `wall_time_s` 1562.6 for 757 programs in `programs_test_published.json`).
4. Wall time of the completed Mac `reproduce-v5` run and of any full `reproduce-all` in a container (not in the files read).
5. Whether freeze commits were pushed to a remote before each run (commit timestamps only); execution order within 2026-09-28; whether any V9/V10 score was seen before its freeze; number of generator runs and design iterations behind V9c/V10.
6. Authorship and tool assistance of the 64 base programs, `benchmark/v5/corpus`, `cross_language`, `java_programs`, and authorship of `SbgJdiTracer.java`. Only the 121 fresh programs carry a self-declared `provenance: authored`.
7. Real licences of matplotlib and tqdm units; BugsInPy catalogue licence; SeqCoBench licence and the data itself (not in repo; source named only in an archived report); provenance and licences of the extracted Bugs.jar and Codeflaws units; licences of image layers and pip packages (not vendored). The per-project SPDX table in `external/bugsinpy/README.md` was not re-verified against upstream LICENSE files.
8. Whether `docs/current/STATISTICAL_PROTOCOL.md` was in fact frozen by hash into FREEZE_V8.json (not checked in this task) and why its permutation-test description differs from the implemented bootstrap p.
9. Root cause of the `ds_hash_table`, `file_config_parser` and two single-pair differences in the published protocol (PUBLISHED_PROTOCOL_GAP.md); the ~25 s per-variant runtime statement in REPRODUCTION.md.
10. Line numbers cited in STATISTICS_APPENDIX.md were read from the working tree on 2026-12-13 and drift if files change.

## Numbers that could become ledger entries (lead owns the ledger)

Only if not already present: V10 H1 to H6 raw and Holm values (A1h, A3h, A4h, A8p, A8h, A11p, A11h already exist); ALIASING_IMPACT V10 0.897048 on the 641-pair evaluated population versus 0.896768 on the 638-pair matched population (population note for the ledger); P2_6 leave-one-cluster-out SBG V5 range [0.892167, 0.906182] (`P2_6_LOPO.json` `D_V10_leave_one_cluster_out_no_refit.sbg_v5_range`).

## Discrepancies found while writing

* STATISTICAL_PROTOCOL.md section 4 (permutation test) versus `sbg/statistics.py:178-234` (bootstrap p); section 12 names `analyse_results.py` for Holm, implemented in `sbg/statistics.py:283`; noise-floor default 500 in code, 2000 in document.
* Matched-set concordance uses `int(.025 n)` / `int(.975 n) - 1` indices (`evaluate_v9.py:163`), `cluster_bootstrap_ci` uses floor/ceil (`sbg/statistics.py:131-133`).
* `external/bugsinpy/README.md` promises ansible (GPL-3.0) is distributed separately; files sit inside the MIT tree.
* `CITATION.cff` message points to an archived report.
* `docs/current/REPRODUCTION.md` says single core is enough; contradicted by PAIR112_PROVENANCE.md and PHASE_0_REPORT.md for heavy extraction.
