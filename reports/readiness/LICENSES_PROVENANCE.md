# Licences and provenance of third-party assets (Phase 7 draft)

Status: DRAFT for the lead; a post-close-out status table (section 4) was added 2026-12-14, see `LICENSING_DECISIONS.md`. Written from files in the repository only. Where the repository does not contain a licence text or a provenance record, the entry is UNKNOWN. UNKNOWN is a finding, not a gap to be filled by memory. No licence below was looked up on the web; entries marked "(per repo README)" repeat a claim made inside the repository and were not independently re-verified by this document.

Repo-level licence: MIT, "Copyright (c) 2025 Manas Sakthivel" (`LICENSE`); `CITATION.cff` declares `license: MIT` (consistent).

## 1. Asset table

| # | Asset (path) | Upstream source | Licence evidence read in repo | Redistribution status in this repo | What the paper may say |
|---|---|---|---|---|---|
| 1 | `external/quixbugs/` (Python buggy and fixed programs, `json_testcases/`) | https://github.com/jkoppel/QuixBugs, commit `4257f44b0ff1181dedaedee6a447e133219fcebf` (`external/quixbugs/README.md`, `manifest.json`) | `external/quixbugs/LICENSE`: MIT, "Copyright 2017-2019 James Koppel" (permission text and warranty disclaimer present) | Vendored byte-for-byte from the pinned commit (README). MIT permits redistribution if the notice is kept; the LICENSE file is kept next to the data. `variants/` are derivatives produced by this repository's transformers from the fixed programs; they carry the same upstream notice obligation. | "QuixBugs (Koppel et al.; MIT licence), pinned to commit 4257f44, vendored subset." Only the input half of `json_testcases` is used (README). Must not call it SBG-authored. |
| 2 | `external/quixbugs_java/` (Java buggy/correct programs, `support/Node.java`, `support/WeightedEdge.java`, `declared_inputs.json`) | https://github.com/jkoppel/QuixBugs.git, same commit (`MANIFEST.json`) | `external/quixbugs_java/LICENSE`: MIT, same holder and years | Vendored verbatim (MANIFEST note); LICENSE kept. | Same wording as row 1. The Java results are negative or exploratory and have no row in the ledger beyond what `claims.yaml` lists; no Java claim without a ledger entry. |
| 3 | `external/quixbugs_java/tracer/SbgJdiTracer.java` | Repository-authored (name and location suggest so) | No licence header in the file (first lines are imports). Covered by the repo `LICENSE` only if the lead confirms it is original work | In repo | UNKNOWN authorship record; add to to-do T4. |
| 4 | `external/bugsinpy/units/` (55 function-level units, each with `buggy.py`, `fixed.py`, `neg_sp-*.py`) | Code fetched from the upstream project repositories at the BugsInPy buggy/fixed commits (`external/bugsinpy/README.md`, `manifest.json`); catalogue https://github.com/soarsmu/BugsInPy commit `11c5f1eea954a42132cfd06bf257766a7963e0fd` | No upstream LICENSE file is stored. Each unit file has a header line `# license: <SPDX> (upstream project); extracted verbatim`. The per-project table in `external/bugsinpy/README.md` says the SPDX ids "were read from the GitHub API" (per repo README, not verified here): ansible GPL-3.0 (6 units), black MIT (3), httpie BSD-3-Clause (1), keras Apache-2.0 (3), luigi Apache-2.0 (4), matplotlib NOASSERTION (2), pandas BSD-3-Clause (3), scrapy BSD-3-Clause (4), spacy MIT (4), thefuck MIT (7), tqdm NOASSERTION (1), youtube-dl Unlicense (17); 55 units in total | Verbatim excerpts of third-party code. Permissive licences (MIT, BSD-3, Apache-2.0) require the copyright notice and licence text to travel with the code; unit headers carry a project URL and an SPDX id but not the copyright holder line or the full licence text, so the attribution obligation is only partly met (T1). **ansible (GPL-3.0, 6 units) is stated in the README to be "distributed under GPL-3.0, separately from the rest of this repository", but the files sit inside the MIT tree and no separate GPL notice or directory exists (T2).** matplotlib (2 units) and tqdm (1 unit): licence UNKNOWN (GitHub returned NOASSERTION, nothing else in repo) (T3). | "Function-level units extracted from 12 open-source Python projects catalogued by BugsInPy (Widyasari et al.), each under its upstream licence." Do not say the corpus is MIT. Do not say real-bug detection (forbidden claim); the ledger status of BP1 is NEGATIVE (AUROC 0.4099, `artifacts/paper_evidence/DIAGNOSTIC_EXTERNAL.json` `bugsinpy.0.auroc`). |
| 5 | BugsInPy catalogue itself (bug ids, commit SHAs recorded in `manifest.json`) | https://github.com/soarsmu/BugsInPy | UNKNOWN: its licence is not in the repo; only identifiers and commit hashes are copied, and no catalogue file is vendored | Not vendored | Cite the BugsInPy paper and URL. Whether bug identifiers need any licence statement: UNKNOWN (T3). |
| 6 | `benchmark/corpus/base_programs/` (64 programs, `programs_manifest.json`) | Described as written for this benchmark ("Every program is a self-contained, single-file, synthetic exercise ... written for this benchmark", `docs/current/LIMITATIONS.md`) | No per-file licence or provenance header in the file read (`ds_hash_table.py` has `program_id`, `category`, `spec_version` only). Repo MIT applies by default if the author confirms originality. | In repo | "64 single-file programs authored for this benchmark by the repository author" only after T5 (author confirmation, including any tool assistance). The repo does not record how each program was written. |
| 7 | `benchmark/corpus/fresh_programs/` (121 `.py` files) | Header of every file: `# provenance: authored`, `# license: original` (121 of 121 by `grep`) | Self-declared | In repo | "Authored by the repository author" is what the headers say; they are self-declarations, not independent evidence. Same-author caveat: see THREATS_TO_VALIDITY.md T-1. |
| 8 | `benchmark/v5/corpus/base_programs/` (25 programs), `benchmark/cross_language/` (10 `.py`), `phase5/cross_language/corpus/java/`, `benchmark/v5/java_programs/` | Not recorded | No licence or provenance header checked for these directories; only `benchmark/regression/programs/*` was seen to carry `# SYNTHETIC — not from real historical repositories` | In repo | UNKNOWN provenance (T5). Do not describe as third-party or as original until confirmed. |
| 9 | `benchmark/regression/programs/` (110 files) | Header seen in one file: "SYNTHETIC — not from real historical repositories" | Self-declared synthetic | In repo | Can be called synthetic. Must not be called real regressions. |
| 10 | Generated variants and pair files (`benchmark/datasets/**`, `external/*/variants`, `neg_sp-*.py`) | Produced by this repository's transformers (SP-*, SC-*) from assets 1, 4, 6, 7 | Derived works: inherit the licence of the source asset | In repo | Describe as generated; for derivatives of rows 1 and 4 the upstream notices apply. |
| 11 | SeqCoBench data (S1 to S3 in `claims.yaml`) | Per an archived report only (`archive/reports/external_validation/SBG_UPDATED_EXTERNAL_VALIDATION_REPORT.md`): `nickil/seqcobench`, Maveli et al., arXiv 2408.11081, derived from MBPP. Not verified in this document. | UNKNOWN: no licence file, no data file (`git ls-files` finds only two archived scripts/counts under `archive/`) | Not redistributed (no data in repo) | Numbers S1 to S3 come from a CSV with hand-typed values (Phase 1 report) and are EXPLORATORY. Do not put in the paper unless regenerated by a script; if cited, cite the dataset by its paper and state the licence as unchecked (T6). |
| 12 | Bugs.jar and Codeflaws material (`reports/external_validation/*BUGSJAR*`, `*CODEFLAWS*`, `evaluate_bugsjar.py`, `evaluate_codeflaws.py`) | Bugs.jar (Saha et al., MSR 2018) and Codeflaws, as named in the reports. The Bugs.jar report says units were "extracted" from six Apache projects and compiled locally. | UNKNOWN: no source tree, licence file or provenance manifest for the extracted units is in the repo. `evaluate_codeflaws.py` embeds C source text inline. | Only result CSVs, logs and scripts are in the repo; the report is titled "Complete / Validated" and quotes AUROC 1.0000, which uses wording the claim rules forbid | Do not cite these reports or their numbers (not in the ledger; provenance of the units unknown; wording conflicts with the forbidden-claim list). T7. |
| 13 | COBOL corpus (`/Users/manassakthivel/Desktop/COBOLSRC`, `artifacts/paper_evidence/COBOL_CORPUS_INVENTORY.json`) | Local directory outside the repo | UNKNOWN | Not redistributed: "records its path and SHA-256 digests only" (`docs/current/REPRODUCTION.md`) | Nothing. COBOL or other-language results are a forbidden claim. |
| 14 | `baselines/` (b01 to b08, v2, v3, v5), `sbg/`, `experiments/`, `scripts/`, `tests/` | Repository-authored; pipeline is standard-library only (`MAC_ENV.md`: `pip freeze` empty) | Repo `LICENSE` (MIT) | In repo | "Implemented from scratch with the Python standard library." The baselines are re-implementations (TF-IDF, AST distance, etc.), not third-party code. Where an algorithm is taken from a paper, cite the paper; no code is copied (not exhaustively checked: T4). |
| 15 | Test runner pins in `requirements-lock.txt`: pytest 9.1.1, pluggy 1.6.0, iniconfig 2.3.0, packaging 26.3, Pygments 2.21.0 | PyPI | UNKNOWN in repo (licence texts not vendored; they would be read from installed package metadata) | Not vendored (installed at image build time) | Say "tests run with pytest (pinned)". No licence statement needed for non-redistributed tooling. |
| 16 | Container base `docker.io/library/python` (digest-pinned in `Containerfile`; arm64 digest in `PHASE0_6_mac_container.md`) plus Debian `make` installed by `apt` | Docker Official Image | UNKNOWN in repo | Not redistributed (images are built locally and not published) | If an image is ever published, licences of all layers must be reviewed first (T8). |
| 17 | Archive copies: `archive/**/external/quixbugs/LICENSE`, `archive/**/external/quixbugs_java/LICENSE` | Same as rows 1 and 2 | MIT (same text) | In repo history | No paper statement. Note that `archive/` holds duplicates of vendored assets. |

## 2. Findings that affect release

1. The MIT repository contains GPL-3.0 code (ansible units) without the separation its own README promises. Either move `external/bugsinpy/units/ansible__*` out of the MIT tree with a GPL-3.0 notice, or drop those units from the public release (not done here: not an owned file).
2. Three BugsInPy units (matplotlib 2, tqdm 1) have no established licence.
3. The BugsInPy unit headers lack copyright-holder lines; BSD/MIT/Apache attribution should be completed from the upstream LICENSE files.
4. `CITATION.cff` still tells readers to see `FINAL_STANFORD_READINESS_REPORT.md`, which was archived in Phase 0 (`PHASE_0_REPORT.md`, section Done). Stale pointer; not edited here.
5. The Bugs.jar and Codeflaws reports and the SeqCoBench row cannot back any paper statement as the repository stands.

## 3. To-do list (human actions)

| id | Action | Why |
|---|---|---|
| T1 | Copy copyright-holder lines and licence texts from each upstream BugsInPy project into `external/bugsinpy/` (e.g. a `THIRD_PARTY_NOTICES` file) | Attribution obligations of MIT/BSD/Apache |
| T2 | Resolve ansible GPL-3.0 units: separate directory with GPL notice, or remove from the release | Licence conflict with the MIT tree |
| T3 | Read the real licences of matplotlib and tqdm (and confirm the SPDX table by reading each upstream LICENSE); record the BugsInPy catalogue licence | UNKNOWN in repo |
| T4 | Author to confirm `SbgJdiTracer.java` and baselines/algorithm implementations are original | No header or provenance record |
| T5 | Author to confirm authorship and tool assistance for the 64 base programs, `v5/corpus`, `cross_language`, `java_programs` | No per-file record |
| T6 | Decide whether SeqCoBench appears in the paper; if yes, regenerate S1 to S3 by script and read the dataset licence | Hand-typed numbers; licence UNKNOWN |
| T7 | Decide to exclude Bugs.jar and Codeflaws reports from any release, or establish unit provenance and licences and rewrite the wording | Provenance unknown; forbidden wording |
| T8 | Review image-layer licences before publishing any container image | UNKNOWN in repo |
| T9 | Update the `CITATION.cff` message (stale archived-report pointer) | Lead owns the file decision |

## 4. Status per asset after the licensing close-out (2026-12-14)

Decisions and open items: `reports/readiness/LICENSING_DECISIONS.md` (L = decision, R = OPEN LICENCE RISK). Notices: `THIRD_PARTY_NOTICES.md`, `NOTICE.md`, `external/bugsinpy/NOTICE.md`. Upstream licence texts and checksums: `external/licenses/`.

| # | Status now | Remaining |
|---|---|---|
| 1 | MIT text kept; listed in THIRD_PARTY_NOTICES section 2. RESOLVED | none |
| 2 | Same. RESOLVED | none |
| 3 | UNCHANGED, listed as repo-authored pending confirmation (THIRD_PARTY_NOTICES section 4) | OPEN R4 (T4) |
| 4 | PARTLY RESOLVED: 49 non-GPL units now have upstream licence texts in `external/licenses/` and a NOTICE; matplotlib and tqdm texts read (L4). 6 ansible units: GPL-3.0 text and NOTICE added, labelled third-party aggregate, but still inside the MIT tree | OPEN R1 (GPL placement), R2 (headers frozen) |
| 5 | UNCHANGED (catalogue not vendored; cite by URL and commit) | T3 catalogue licence unread |
| 6 | UNCHANGED, treated as repo-authored pending author confirmation | OPEN R3 (T5) |
| 7 | UNCHANGED (self-declared headers) | none beyond THREATS T-1 |
| 8 | UNCHANGED, UNKNOWN provenance, cannot be removed (frozen references) | OPEN R3 (T5) |
| 9 | UNCHANGED (self-declared synthetic) | none |
| 10 | Derivatives; notices for QuixBugs and BugsInPy derivatives covered in THIRD_PARTY_NOTICES | none |
| 11 | UNCHANGED (no data in repo) | OPEN R6 (T6) |
| 12 | UNCHANGED (no units in repo) | OPEN R6 (T7) |
| 13 | UNCHANGED (not redistributed) | none |
| 14 | UNCHANGED, repo MIT | OPEN R4 (T4) |
| 15 | UNCHANGED (not vendored) | none |
| 16 | UNCHANGED (not published) | T8 |
| 17 | UNCHANGED | none |
| new | `benchmark/independent/base/` (60 files) from TheAlgorithms/Python (34, MIT) and keon/algorithms (26, MIT), recorded in `benchmark/independent/PROVENANCE.csv`: MIT texts in `external/licenses/independent_*`, notice in THIRD_PARTY_NOTICES section 3 | OPEN R5 (no in-tree notice possible under freeze) |

To-do status: T1 done (texts supplied, headers not edited); T2 partly done (labelled, not moved: R1); T3 matplotlib and tqdm done, catalogue open; T4, T5, T6, T7, T8 open; T9 done (`CITATION.cff` message updated; author unchanged; no DOI).
