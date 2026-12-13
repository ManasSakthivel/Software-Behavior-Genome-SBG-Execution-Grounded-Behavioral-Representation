# Final readiness report (close-out update, 2026-12-14)

Status block. This is a status report, not a statement that the paper will be accepted. The earlier report (2026-12-12/13) follows below unchanged except for the heading.

## Close-out status
| Item | Result | Evidence |
|---|---|---|
| Safety baseline | bundle `../ieee-access-readiness-backup.bundle` (outside the repo, not pushed); 18 of 18 frozen hashes | `hashes_close_start.json` |
| PR base check | PASS: `main` is an ancestor of the branch; all `remediation/*` tips and `research/v6-evaluation-correction` are in `main`; FREEZE_V10 and the V10 scored pairs are on `main` | `DECISIONS_LOG.md` |
| Attribution and VM scrub | DONE on this branch: 20 branch-only commits rewritten with `git filter-branch` (not filter-repo, which would have dropped GitHub's PGP signatures from `main`'s merge commits and so diverged from `main`); `main` untouched; force-push of this branch only; zero hits for VM fragments and attribution strings in tree, history, messages and PR body (VERIFIER_REPORT_CLOSEOUT.md check 5) | `VERIFIER_REPORT_CLOSEOUT.md` |
| Claim text and ledger | DONE: matched-set sentence, output-silent class, tie/zero/binary sensitivity beside the headline; vocabulary REGENERATED_IDENTICAL / REGENERATED_WITH_DEVIATION / NOT_REGENERATED; PENDING_GATE0 retired; S1 to S3 WITHDRAWN; 191 ledger entries (script, artifact, key each) | `claims.yaml`, `CLAIMS.md` |
| Analyses 3a to 3f | DONE, all EXPLORATORY (see below) | `P3_*.json`, `P3F_v10_container.json` |
| Independent plan | Amendment 1 written before any scoring; forests exported (bit-identical to scikit-learn on V10); rehearsal on 5 V10 programs passed on Mac and in the container; manifest rebuilt and verifies; **scoring NOT RUN**, `artifacts/independent` absent | `PHASE_4_REPORT.md`, `REHEARSAL_REPORT.md` |
| Licensing | additive notices, fetch script with 14 recorded checksums; **OPEN LICENCE RISKS remain** (below) | `LICENSING_DECISIONS.md`, `THIRD_PARTY_NOTICES.md` |
| Citations | Bayer label resolved; Sumner and "Buch and Trivedi" UNRESOLVED (human decision); 6 prior-art statements fixed; `references.bib` 61 verified entries; Kessel and Atkinson NOT READ (no PDF found) | `CITATIONS_CLOSEOUT.md` |  **[Resolved 2026-12-14: citation removed from the project by the lead's decision; nothing relies on it.]**
| Repo clean-up and README | README generated from the ledger with 4 Mermaid diagrams and 3 stdlib SVG figures; only 3 files were safe to move to `archive/`; the rest is described in `docs/REPO_MAP.md` | `CLEANUP_REPORT.md` |
| Verification | 10 of 10 checks PASS on commit f326e505: container `sbg/ tests/` 875 passed, 4 skipped, 0 failed; CI run on that commit succeeded (all 7 jobs) | `VERIFIER_REPORT_CLOSEOUT.md` |
| CI | had failed because third-party programs under `benchmark/independent/` use syntax newer than the 3.9 and 3.11 runners; fixed by treating them as data in `test_integrity.py` and skipping the parsing tests below 3.13 | commit history |

## Analyses added in the close-out (EXPLORATORY; ledger IDs in brackets)
- Trace-hash inequality baseline: 0.741 on V10 and 0.697 on V9c-val, below SBG V5 and below the binary nonzero indicator (P3a1, P3a2).
- V9c-val: 67 of 216 CHANGED pairs are output-silent (P3b1); without them SBG V5 is 0.844, pooled 0.751 adopted as the less favourable reading (P3b2).
- Three dropped non-terminating V10 pairs move the headline by under 0.01 either way (worst case 0.889) (P3c1).
- **Cluster bootstrap is anticonservative** with this score structure: simulated null Type I error 0.075 at 19 clusters and 0.093 at 11 (nominal 0.05), coverage 0.926 and 0.907 (P3d1, P3d2). Reported intervals and p-values are somewhat too narrow; added to the threats.
- QuixBugs reported under one rule: canonical 0.388 primary, declared-input 0.702 (99 of 152 evaluated) alongside (P3e1, P3e2).
- V10 re-extracted in the 3.13.18 container: 0 differences in any score field; pooled AUROC identical (P3F).

## STOP conditions and remaining open items
- No frozen hash changed; V10 and the container re-extraction did not move; the PR base holds the frozen evidence; `sbg/` was not edited.
- The published-protocol deviation (AL2) is unchanged and disclosed (Gate 0: PASS WITH DISCLOSED DEVIATION).
- **OPEN LICENCE RISKS** (details in `LICENSING_DECISIONS.md`): six GPL-3.0 `ansible__*` units inside `external/bugsinpy/units/` (frozen manifests and tests depend on the path; kept as a labelled third-party aggregate); BugsInPy unit headers lack copyright lines; several corpora of unknown provenance referenced by frozen manifests (`benchmark/corpus/base_programs/`, `benchmark/v5/corpus/base_programs/`, `benchmark/cross_language/`, `benchmark/v5/java_programs/`, `phase5/cross_language/corpus/`) kept pending author confirmation; `benchmark/independent/` has attribution only in the root notices; Bugs.jar, Codeflaws, SeqCoBench items open; BugsInPy catalogue and container image licences open.
- **Attribution (updated):** `main`'s 3 old trailer commits were scrubbed at the lead's instruction (see `DECISIONS_LOG.md`, `COMMIT_MAP_MAIN_SCRUB.csv`). Older remote branches (for example `research/v8-linux-validation`, `research/v8-mac-hardening`, `research/v8-implementation`, `research/v7b-final-validation`) contain many more; the VM domain appears in 2 commits on `research/v8-linux-validation`. These were reported, not changed (rewriting `main` or other branches was not authorised). GitHub may keep serving the pre-rewrite commits of this branch by hash for a while (the old PR head was bc7d5864); only GitHub support can purge cached views.
- GitHub attribution check: collaborators and contributors lists show only the lead's account; installed GitHub Apps could not be listed with this token, so check Settings, Integrations, GitHub Apps and Collaborators by hand; the contributor graph updates after the history rewrite.
- The red-team review's concerns R6 (confirmatory chronology) and R10 (methodology contribution not demonstrated) remain UNADDRESSED.

## Human actions left
1. Blind label audit by a second person: fill `human_label` and `notes` in `reports/readiness/P4_label_audit_sample.csv` (60 pairs, seed 42; all rows empty).
2. Kessel and Atkinson PDF: open madoc.bib.uni-mannheim.de/53324 in a browser, place the PDF outside the repository, and say where it is (never commit it).
3. Zenodo DOI and a timestamped preregistration (the plan is timestamped only by git commits and the annotated tag `independent-freeze-v2`; an external registry would add independent ordering evidence).
4. Sign-off of `reports/readiness/CLAIM_DECISION.md` (marked PENDING HUMAN SIGN-OFF).
5. Go/no-go for the one-shot independent scoring run (irreversible by design; do the label audit first; verify with `python3 experiments/readiness/p4_freeze_manifest.py verify`). Exact command, from `reports/readiness/PHASE_4_REPORT.md` (NOT RUN; the `--score` path has only been exercised by the rehearsal on 5 V10 programs):
   `cd <repo> && mkdir -p artifacts/independent && podman run --rm --network none --memory 6g --cpus 4 -v $PWD:/repo:ro -v $PWD/artifacts/independent:/repo/artifacts/independent:rw --userns keep-id -e PYTHONHASHSEED=0 -w /repo localhost/sbg-repro:local python -B experiments/readiness/p4_score_independent.py --score --confirm-frozen-run`
6. Decide on unresolved citations (Sumner "ICST 2011", "Buch and Trivedi SANER 2019") and the licence risks above.  **[Resolved 2026-12-14: citation removed from the project by the lead's decision; nothing relies on it.]**
7. Decide whether the older remote branches (`research/v8-*` etc.), the tags `v6-holdout-complete` and `v7-design-package-original`, and the PR refs should also be scrubbed (`main` and this branch are done).
8. Check GitHub Apps and collaborators in the repository settings (item above); the lead may also want to ask GitHub support to purge cached views of the old PR head.

---

# Earlier report (2026-12-12/13)

Branch `ieee-access-readiness`. This is a status report, not a statement that the paper will be accepted.

## 1. STOP conditions that fired and what they block
| Condition | Fired? | Handling and what it blocks |
|---|---|---|
| A frozen hash changed | No. 18 of 18 match (live tree and clean clone, VERIFIER_REPORT.md). | - |
| V10 or V9c-val moved under the aliasing fix | No. 0 pairs changed, maximum per-pair difference 0.0 (ALIASING_IMPACT.json, ledger AL3a, AL3b). | - |
| Mac results differ from frozen for an unexplained reason | **Yes, for the published protocol.** 113 to 130 of 643 pairs differ in SBG V5 score on every tested interpreter (3.13.5, 3.13.15, 3.13.18), seed (0, 1, 7) and host (native, container), all arm64. Cause only partly found (PUBLISHED_PROTOCOL_GAP.md). | Handled by pre-made decision D1: Gate 0 closed as PASS WITH DISCLOSED DEVIATION with a tolerance chosen after seeing the data. Blocks any claim that the published-protocol artifact reproduces exactly. |
| A Phase 2 result contradicts a ledger claim | Partly. The earlier hand-typed random-forest value 0.9552 does not reproduce (script value 0.9472); Phase 2 also shows the random forest above SBG V5, the headline sensitive to exact zeros and ties, and a single component above the combiner. | Logged in CONCLUSION_CHANGES.md; R1x stays NOT_FOUND. Blocks any claim of added value over execution statistics. |
| A step needed edits to frozen code, thresholds, exclusions or benchmarks | No. | - |
| An edit to `sbg/` or a forbidden claim | No (verifier grep found no prohibited assertion). | - |
| Own error found by the auditor | Yes: negative results (hard negatives 5/12, regression 7/15, silent bugs 3/9, published and output-free AUROCs, leak audit) had been dropped from the README rewrite. Restored with ledger entries N1a to N6. | Fixed. |
| Planned work not completed | Phase 4 scoring run is NOT RUN by design (D5). Phase 5 Java: smoke test only, no result; C: not run. Literature: 40 of 42 papers read only in part. | Blocks any statement about independent-software performance, Java or C results. |

## 2. Gate results
| Phase | Gate | Evidence |
|---|---|---|
| 0 | PASS WITH DISCLOSED DEVIATION | `PHASE_0_REPORT.md`, `PUBLISHED_PROTOCOL_GAP.md`, `ALIASING_IMPACT.json`, `KNOWN_ISSUES.md` |
| 1 | PASS | `PHASE_1_REPORT.md`; ledger 181 claims, `check_claims.py` exit 0, consistency 11/11 |
| 2 | PASS | `PHASE_2_REPORT.md`, tables `reports/readiness/tables/P2_*.md` |
| 3 | PASS as a draft; **PENDING HUMAN SIGN-OFF** | `CLAIM_DECISION.md`, `PHASE_3_REPORT.md` |
| 4 | PASS for preparation; scoring run **NOT RUN** | `PHASE_4_REPORT.md`, `docs/current/EVALUATION_PLAN_INDEPENDENT.md`, `benchmark/independent/FREEZE_MANIFEST.json` (verifies) |
| 5 | PASS WITH DISCLOSED DEVIATION (Java smoke only, C not run) | `PHASE_5_REPORT.md`, `P5_*.json` |
| 6 | PASS WITH DISCLOSED DEVIATION (partial reads) | `PHASE_6_REPORT.md`, `literature/` |
| 7 | PASS WITH DISCLOSED DEVIATION | `PHASE_7_REPORT.md`, `fresh_clone_container_test.log` |
| 8 | PASS WITH DISCLOSED DEVIATION | `PHASE_8_REPORT.md`, `VERIFIER_REPORT.md` (9 of 9), `AUDIT_LEDGER.md`, `RED_TEAM_REVIEW.md` |

## 3. Numbers and statements that changed versus the earlier record
No frozen headline number changed (V10 0.8968, V9c-val 0.7514, H4 null, V8 0.694 vs 0.876, QuixBugs 0.388, BugsInPy 0.410; `STANFORD_GATE.json` was regenerated with the lead's approval, verdict unchanged at 8 of 20). What changed is how results are stated (all in `CONCLUSION_CHANGES.md`):
- Random forest on V10: hand-typed 0.9552 (no artifact) replaced by script-produced 0.9472 [0.921, 0.968] (R1); gap to SBG V5 -0.0505, borderline after pooled Holm (adjusted p 0.054), significant under BH.
- "Execution beats structure" (0.601 vs 0.105): withdrawn.
- Real-bug headline: the old README's update cited 0.497/0.444 (after excluding SP-2); the original 0.410/0.388 are the main-table values; QuixBugs interval includes 0.5, BugsInPy interval lies below 0.5.
- V10 headline 0.897 is now shown with its sensitivity: ties 0.879 to 0.915, 0.811 without exact zeros (V9c-val 0.597); binary indicator "score > 0" 0.790.
- Interpreter statement: frozen runs used CPython 3.13.15 per the lockfile for September artifacts and 3.13.5 per FREEZE_V8/V10; the published protocol does not reproduce on either.
- SeqCoBench (S1, S2) and BugsInPy shortcut (S3) values: now NOT_FOUND (hand-typed, no script).
- Restored negatives: N1a to N6.
- Published-protocol pooled AUROC 0.546 (frozen) and output_free_v6 0.502 are ledger entries N5, N6 without the older intervals (not reproduced from an artifact).

## 4. Human actions
See `reports/readiness/HUMAN_ACTIONS.md`. Summary: Kessel and Atkinson full text; second-person label audit (`P4_label_audit_sample.csv`, 60 empty rows); sign-off on `CLAIM_DECISION.md`; go/no-go for the Phase 4 scoring run; Zenodo DOI; PR review.
Exact Phase 4 command (NOT RUN; copied from `PHASE_4_REPORT.md`, verify the manifest first):
`cd <repo> && python3 experiments/readiness/p4_freeze_manifest.py verify && mkdir -p artifacts/independent && podman run --rm --network none --memory 6g --cpus 4 -v $PWD:/repo:ro -v $PWD/artifacts/independent:/repo/artifacts/independent:rw --userns keep-id -e PYTHONHASHSEED=0 -w /repo localhost/sbg-repro:local python -B experiments/readiness/p4_score_independent.py --score --confirm-frozen-run`
(If the report's command differs, the report is authoritative.) The `--score` path has never been executed.
Also: the VM hostname was in `vm_session_log.md` in earlier commits on the pushed branch (now redacted in the tree, still in history); decide whether to rewrite history (not done; no force-push).

## 5. Residual risks
- Acceptance cannot be guaranteed. The red-team review recommends rejection of the paper as it stands; two concerns are UNADDRESSED (the confirmatory chronology cannot be established from the repository, and the methodology contribution is not itself demonstrated).
- The independent evaluation has not been scored; every positive result is on same-author synthetic data, with labels equal to equivalence on 11 declared inputs.
- A tuned random forest beats SBG V5; a binary "score > 0" carries much of the headline; a single component beats the combiner; H4 is null and under-powered.
- Real-bug results are below 0.5 point estimates; the exposed-subset result (8 and 2 positive pairs) is exploratory and not evidence of detection.
- The published-protocol artifact does not reproduce on any tested setup; x86_64 not tested; tolerance chosen post hoc.
- Literature coverage is shallow (2 of 42 papers read in full); several prior-art statements in the repository are contradicted or unsupported; three citations unresolved.
- Licence gaps (GPL-3.0 units in an MIT tree, unknown licences).
- A fresh-clone container run passed `tests/` (312) and the verifier passed `sbg/ tests/` (857), but no full `make reproduce-all` has completed inside a container.

## 6. Provenance
- Commit: see the PR head; HEAD before this report was `8fb4ec39e15d8e0cdc0a6777c86b9844be6aa2c2`. Branch `ieee-access-readiness`, remote origin.
- Images: s390x `sbg-repro:latest` digest sha256:570575793a97e281589b4a03fcc7ee1d01b589fb43afa852981cc1f4c7d53ddf; arm64 `sbg-repro:local` digest sha256:0810388095f40e58c3d5a04012d7aa660e0be263e1b7fcfdb43fb26504535cfc (image id 9c453e006918...), base `python:3.13-slim` arm64 digest sha256:23b1477718ab33f0a4ce93553ba085a09ac7ea65171c7f4af028a9aca223ab5d; `python:3.13.15-slim` digest not recorded.
- Interpreters: Mac pyenv 3.13.5 (Clang 17.0.0, build 2026-07-28); containers 3.13.18 and 3.13.15 (GCC 14.2.0); macOS system Python 3.9.6 not used for results.
- Wall-clock: first readiness commit 2026-12-12 20:03 (+0530); last commit before this report 2026-12-13 19:25. About 23 hours elapsed, mostly background runs; compute time was not tracked.
