# Independent verifier report (Phase 8, item 3)

Verifier did not produce the work. Clean snapshot: `git clone --branch ieee-access-readiness` of the live repo into the session scratchpad (clone HEAD 066a88ae). Live tree had no uncommitted changes (`git status --short` empty). Nothing under verification was edited.

| # | Check | Result |
|---|---|---|
| 1a | 18 frozen SHA-256 hashes (hashes_start.json), live tree and clone | PASS (0 mismatches in both; python hashlib recompute) |
| 1b | git diff pre-readiness-audit HEAD on frozen paths | PASS (see below) |
| 2 | scripts/check_claims.py | PASS, exit 0 (live and clone) |
| 3 | consistency_check.py | PASS, 11/11 (live and clone) |
| 4 | pytest sbg/ tests/ in arm64 container | PASS, 857 passed, 4 skipped, 0 failed |
| 5 | forbidden-claims grep | PASS, no prohibited assertion |
| 6 | no independent-set predictor score; freeze manifest | PASS |
| 7 | secrets scan | PASS (password not found; hostname in 1 file) |
| 8 | PHASE_0..7 reports exist and state gates | PASS (see caveat) |
| 9 | No Docker use | PASS |

## 1. Hashes and frozen-file diff
- Command: python3 recompute of every key in `reports/readiness/hashes_start.json` against files under `.` and under the clone. Output: `18` entries, `. mismatches 0`, `<clone> mismatches 0`.
- Command: `git diff pre-readiness-audit HEAD --name-status -- sbg/ benchmark/ experiments/final/extraction.py experiments/final/evaluate_v9.py experiments/final/evaluate_v10.py experiments/final/fit_weights.py 'artifacts/final/*.json'`.
  Result: 728 entries, 727 `A` (added) and 1 `M`. No deleted or modified frozen source file.
  - `M artifacts/final/STANFORD_GATE.json`: allowed (regenerated with lead approval, CONCLUSION_CHANGES.md).
  - 727 `A`: all under `benchmark/independent/` (60 base, 658 variants, 2 oracle, plus labels.jsonl, pairs.jsonl, PROVENANCE.csv, EXCLUSION_LOG.csv, BUILD_REJECTIONS.csv, FREEZE_MANIFEST.json, selection_summary.json): new directory, allowed.
  - Live tree vs tag shows the identical 728-file diff (live == HEAD).
  - Caveat: I did not read CONCLUSION_CHANGES.md to confirm the approval text; I relied on the task statement.

## 2. check_claims
`python3 scripts/check_claims.py`: first line `PASS: every number traces to claims.yaml; no forbidden claim; sources verified`, exit 0, identical in clone. claims.yaml: 160 `NOT_REPRODUCED` and 10 `AUDIT_REDERIVED` reproduction_status entries; 11 claims listed as `PENDING_GATE0` (A6, A6b, A13a-e, Q1, BP1, V8, L1); the script also states 352 number occurrences trace only to NOT_REPRODUCED claims (not a failure). 14 warnings "ci not verifiable".

## 3. consistency_check
`python3 experiments/final/consistency_check.py` tail: `[PASS] C11 every claimed number traces to claims.yaml; no forbidden claim` / `11/11 checks passed`, exit 0, live and clone.

## 4. Test suite
`podman run --rm -v <clone>:/work:Z -w /work -e PYTHONHASHSEED=0 localhost/sbg-repro:local python -m pytest sbg/ tests/ -q -p no:cacheprovider` tail: `857 passed, 4 skipped, 7 warnings in 734.29s (0:12:14)`. Warnings are SyntaxWarnings in benchmark variant files (`is not 0`), as before.
Reconciliation:
- `pytest tests --collect-only` in the same container collects 316 tests = 312 passed + 4 skipped, matching the earlier "tests only" result. So `sbg/` contributes 861 - 316 = 545 tests.
- Earlier 803 passed + 4 skipped = 807 (PHASE_0_REPORT.md, PHASE0_5/0_6 logs; s390x and arm64) was measured in Phase 0. Now 861 collected, i.e. +54. git shows 8 new tests/ files since the pre-readiness tag (test_check_claims, test_forbidden_claims, test_p4_dataset, test_p4_harness and fixtures), added in later phases, consistent with the increase. I did not separately collect at the Phase 0 commit, so the exact 54 split is inferred, not measured.

## 5. Forbidden-claims grep
Regex: first|novel|unique (word), beyond execution, real-bug detection, recovery, ready for submission, validated, COBOL, independent-software.
- README.md: no hits (it only points to the forbidden list in the matrix, line 69).
- CLAIMS.md: line 48 (A16, "COBOL corpus provided no evaluation", a null statement: allowed, not a result). Lines 315-328 are inside the FORBIDDEN-LIST fence (B1, B2, B6, B7, B10, B12, plus the "prohibited wording" line): quoted prohibitions.
- reports/readiness/CLAIM_DECISION.md: line 30 (CS-M16, "No COBOL evaluation exists", allowed); line 9 states an independent-software evaluation "is in preparation ... has not been scored" (not a generalisation claim, acceptable); lines 34-44 (CS-N1, N2, N5, N8, N10, N11) are in the "MAY NOT say" section: quoted prohibitions.
- paper/ excluding archive/: the only hits are COBOL file names inside hash manifests (`_baseline/sha256_before.txt`, `prev.sorted`, `protected_files.txt`). Not assertions. No claim text hits.
Prohibited assertions found: none.

## 6. Independent set unscored
- `ls artifacts/independent`: `No such file or directory`.
- `grep -rniE "sbg_v|auroc" benchmark/independent`: no output.
- `python3 experiments/readiness/p4_freeze_manifest.py verify`: `MANIFEST VERIFIED`, exit 0.

## 7. Secrets
`git ls-files | grep -F` for the vm.txt line-3 string: found in 0 files (live and clone). VM hostname (line 1): found in 1 file, `reports/readiness/vm_session_log.md`. Flag for the lead: a host name is in a tracked file; decide whether that is acceptable for a public release.

## 8. Phase reports
All eight exist, first heading or gate section states the gate: Phase 0 "Gate 0 = PASS WITH DISCLOSED DEVIATION"; Phase 1 "Gate 1 = PASS (with Gate 0 still OPEN)" (heading is stale; Phase 2 says Gate 0 since closed); Phase 2 "Gate 2 = PASS"; Phase 3 gate "PENDING HUMAN SIGN-OFF" (not passed, by design); Phase 4 "PASS for preparation" (scoring NOT RUN); Phase 5 and 6 have a `## Gate` section (Phase 6: PASS on mechanical check); Phase 7 "PASS WITH DISCLOSED DEVIATION".

## 9. Docker
`grep -rniE docker scripts Makefile REPRODUCE.md | grep -vi docker.io`: one line, REPRODUCE.md:3 "All commands use Podman, not Docker" (a prohibition). `docker.io` registry host appears in Makefile (1) and REPRODUCE.md (8) only.

## Failures
None. Observations: Phase 1 report heading still says Gate 0 open; Phase 3 gate awaits human sign-off; hostname tracked in vm_session_log.md.
