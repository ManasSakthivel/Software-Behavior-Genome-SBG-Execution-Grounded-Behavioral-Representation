# Licensing decisions (close-out, 2026-12-14)

Not legal advice. Lowest-risk option chosen each time. This file is the log for licensing choices; `DECISIONS_LOG.md` was not edited (lead may copy rows).

Verification used for this file: `python3 experiments/final/consistency_check.py` -> 11/11; 18/18 frozen hashes in `reports/readiness/hashes_start.json` (sha256 vs `expected`); `scripts/fetch_upstream_licenses.py verify` run into an empty scratch directory -> OK, 14 entries.

## Decisions

| ID | Decision | Why (lowest risk) | Alternative not taken |
|---|---|---|---|
| L1 | Added `THIRD_PARTY_NOTICES.md` (lists exactly which paths are third-party, with licence and licence-text location) and root `NOTICE.md` (short licence note). `LICENSE` text not edited. | Additive; satisfies the rule that the repo licence statement lists third-party paths. | Editing `LICENSE` |
| L2 | Added `external/bugsinpy/NOTICE.md` stating `units/` is a third-party aggregate, not part of the MIT-licensed SBG code, and listing the six GPL-3.0 ansible directories. | Same. | Per-unit `LICENSE` files inside `units/` (the freeze record lists files by path; additive files there were not tested against the scoring stage, so not risked). |
| L3 | Fetched upstream licence texts for all 12 BugsInPy projects (eligible units) plus TheAlgorithms/Python and keon/algorithms into `external/licenses/<key>/`, recorded SHA-256 in `external/licenses/CHECKSUMS.json`. Script: `scripts/fetch_upstream_licenses.py` (fetch / verify; text only, never executed). Verified in a scratch directory: re-fetch reproduces all 14 checksums. | Resolves T1 (licence text and copyright holder lines now travel with the code) and T3 for matplotlib and tqdm (text found; see L4). Texts were read as data, not from memory. | Editing the 55 unit headers (frozen) |
| L4 | matplotlib: upstream text at the fetched commit is the "License agreement for matplotlib versions 1.3.0 and later" (PSF-style, permissive, retains notice). tqdm: the text found at the fetched commit is MIT ("Copyright (c) 2013 noamraph"). Recorded as what the file says; not asserted as a legal classification. Other units of the same projects come from other commits whose texts were not separately fetched. | Moves both from UNKNOWN to "text read, notice kept". | Declaring them SPDX-classified |
| L5 | benchmark/independent (60 base files, 34 TheAlgorithms/Python MIT, 26 keon/algorithms MIT, verified against `PROVENANCE.csv`): notices placed in `THIRD_PARTY_NOTICES.md` section 3 plus the two upstream MIT texts in `external/licenses/`. No file added or changed inside `benchmark/independent/`. | `benchmark/independent/FREEZE_MANIFEST.json` and `experiments/readiness/p4_freeze_manifest.py` rglob the whole tree: any added file would break the freeze verify. | `benchmark/independent/NOTICE.md` |
| L6 | CITATION.cff message no longer names the archived `FINAL_STANFORD_READINESS_REPORT.md`; it now says to cite the corrected evaluation and see `CLAIMS.md` and `reports/readiness/`. Author unchanged; no tool added; no DOI added. | Resolves T9. `CLAIMS.md` is the ledger the lead owns and exists in the repo root. | Naming a report that may be renamed |
| L7 | Third-party paths that ship in the repo are NOT removed or moved (see OPEN items). | AGENT_RULES close-out: do not move anything referenced by a frozen manifest, hash record, Makefile target or test. | |

## OPEN LICENCE RISK (for the lead)

| ID | Item | Why it was not fixed | Needed |
|---|---|---|---|
| R1 | Six GPL-3.0 `ansible__*` unit directories sit inside the MIT tree at `external/bugsinpy/units/`. | `artifacts/final/freeze_bugsinpy.json` hashes each file by path (256 files), `experiments/final/external_bugsinpy.py` reads `UNITS_DIR` (scoring refuses to run if a hash differs), Makefile target `bugsinpy` and `tests/test_external_bugsinpy.py` depend on the path. Mitigation applied: NOTICE and THIRD_PARTY_NOTICES, GPL text. | Lead decision: accept as a clearly labelled aggregate for the release, or drop these 6 units from the public release and re-freeze (changes the reported 55-unit set; a result change must be disclosed). A fetch-instead-of-redistribute option exists only if the freeze record is re-based; the units come from the `external_bugsinpy.py fetch` path. |
| R2 | 49 other BugsInPy units (BSD, MIT, Apache-2.0, Unlicense, matplotlib, tqdm texts) are redistributed with headers that name SPDX id and project URL but not the copyright line. | Headers frozen. The licence texts are now supplied in `external/licenses/`, which covers the notice requirement for the commit fetched; Apache-2.0 units modified-file notices are not added (files are stated "extracted verbatim, closure only, no edits"; the `neg_sp-*.py` files are transformed derivatives). | Lead/human to confirm this suffices. |
| R3 | UNKNOWN-provenance corpora: `benchmark/corpus/base_programs/` (64), `benchmark/v5/corpus/base_programs/` (25), `benchmark/cross_language/` (10), `benchmark/v5/java_programs/`, `phase5/cross_language/corpus/`. | Referenced by `benchmark/benchmark_manifest.json`, `artifacts/v5/*`, `artifacts/final/FINAL_BENCHMARK_MANIFEST.json`, pair files and protected-file hash lists; cannot be replaced by a fetch script because there is no upstream source recorded (content looks like spec-style, self-authored exercises, but that is not evidence). | Author (T5) confirms authorship and any tool assistance. Until then treated as repo-authored MIT, flagged in `THIRD_PARTY_NOTICES.md` section 4. |
| R4 | `external/quixbugs_java/tracer/SbgJdiTracer.java` and baselines algorithm provenance (T4). | Needs the author. | Author confirmation. |
| R5 | `benchmark/independent/` has no in-tree attribution file (cannot add one, see L5). The MIT verbatim copies carry no licence header. Attribution lives in the repo-root notices only. | Freeze. | Lead to confirm root notice is adequate, or re-freeze after adding a NOTICE.md (changes the 726-file manifest). |
| R6 | Bugs.jar, Codeflaws reports and SeqCoBench (rows 11, 12 of the provenance table): unit provenance unknown, no data in repo. | Reports/evidence files are not owned here; units are not redistributed. | Exclude from release or establish provenance (T6, T7). |
| R7 | Not mine, noticed: `python3 experiments/readiness/p4_freeze_manifest.py verify` currently reports `benchmark/independent/FOREST_RF.json` as not in the manifest (a file added by another task). | Out of scope. | Lead to re-freeze or relocate that file. |

## Not done

- Container image licences (T8): nothing published, nothing changed.
- No fetch script replaces any redistributed file (nothing could be removed safely), so there is no "fetch instead of redistribute" for the UNKNOWN corpora; the licence-text fetch script is the only new fetch script.

## Status lines (re-read 2026-12-14; this is not legal advice)
| Item | Status | One-line state |
|---|---|---|
| R1 GPL-3.0 ansible units in `external/bugsinpy/units/` | OPEN, accepted as labelled third-party aggregate | Kept in place because frozen manifests, a test and a Makefile target depend on the path; labelled in `external/bugsinpy/NOTICE.md` and `THIRD_PARTY_NOTICES.md`; dropping them means re-freezing a smaller unit set. |
| R2 BugsInPy unit headers lack copyright lines (49 non-GPL units) | OPEN | Headers are frozen; upstream licence texts are supplied separately in `external/licenses/`. |
| R3 Corpora of unknown provenance (`benchmark/corpus/base_programs/`, `benchmark/v5/corpus/base_programs/`, `benchmark/cross_language/`, `benchmark/v5/java_programs/`, `phase5/cross_language/corpus/`) | OPEN | Kept because frozen manifests reference them and no upstream exists to fetch from; treated as repository-authored pending author confirmation. |
| R4 `SbgJdiTracer.java` and baseline implementations | OPEN | Needs author confirmation. |
| R5 `benchmark/independent/` attribution | OPEN, mitigated | Attribution only in root notices (adding a file in-tree would break the freeze manifest). |
| R6 Bugs.jar, Codeflaws, SeqCoBench | OPEN | No data or units redistributed; provenance unknown; exclude from the paper or establish provenance. |
| R7 `FOREST_RF.json` not in the manifest | RESOLVED | The manifest was rebuilt after Amendment 1 and verifies. |
| BugsInPy catalogue licence (T3) and container image licences (T8) | OPEN | Nothing published or changed. |
