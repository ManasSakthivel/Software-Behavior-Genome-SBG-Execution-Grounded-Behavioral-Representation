# Decisions log (unattended final run, 2026-12-13)
The lead was away; where a question would have been asked, a pre-made decision (D1-D9) was applied and is logged here.

| ID | Decision applied | Why | Alternatives not taken |
|---|---|---|---|
| D1 | Gate 0 closed as PASS WITH DISCLOSED DEVIATION. Cause search finished (repeat-run, 3 hash seeds, 3.13.18 and 3.13.15 containers, random-import test) in PUBLISHED_PROTOCOL_GAP.md. | The patch version explains only `res_object_pool`. `ds_hash_table`, `file_config_parser` (call-level score) and two single pairs remain unexplained on every tested interpreter, including 3.13.15. D1's conditional "if the patch version explains the differences" is therefore not met. D1 also says the frozen run used 3.13.5; the lockfile header and docs say 3.13.15 and 3.13.15 was tested, so that premise was NOT adopted. | Declaring the cause found (not supported by the data). |
| D2 | ALIASING_IMPACT.json complete. V10 and V9c-val move by 0.0 (no pair changed), well inside the tolerance. No STOP. | Measured. | - |
| D3 | Numbers stay in the ledger with artifact path and key (`supporting` citation form added to check_claims.py). | Rule. | Deleting numbers (rejected). |
| D4 | CLAIM_DECISION.md written with the default framing, marked PENDING HUMAN SIGN-OFF. | See file. | - |
| D5 | Phase 4: preparation only; the single scoring run is not executed. | Irreversible run waits for the lead. | - |
| D6-D9 | Applied as stated in each phase report. Ambiguities: both readings reported, the less favourable to SBG adopted. | - | - |

Further entries are appended below as decisions arise.

## Entry: interpreter used by the frozen runs (found by the Phase 7 documentation agent)
`requirements-lock.txt` says the published artifacts came from CPython 3.13.15; `FREEZE_V8.json` and `FREEZE_V10.json` record 3.13.5. D1's premise "the frozen run used 3.13.5" is therefore true for the V8/V10 freezes and (per the lockfile) not for the September published-protocol artifacts. Both 3.13.5 and 3.13.15 were tested for the published protocol; neither reproduces it, so D1's "cause not found" branch stands. V10 reproduces exactly on 3.13.5 (ALIASING_IMPACT.json).
- Phase 4 preregistration + freeze manifest committed at a9182fef (2026-12-13T13:02:33Z), before any scoring of the independent set.

## Close-out run (2026-12-13/14)
- Safety baseline: `../ieee-access-readiness-backup.bundle` (all refs, outside the repo, never pushed); frozen hashes re-verified 18/18 (`hashes_close_start.json`). PR #4 base is `main`; `main` is an ancestor of the branch and every `remediation/*` tip and `research/v6-evaluation-correction` are already in `main`, and `FREEZE_V10.json` plus the V10 scored pairs are present on `main`, so the PR base holds the frozen evidence. Other remote `feature/*`, `research/*` and `checkpoint/*` branches are not in `main`; they were not touched.
- Attribution rule (lead's instruction, takes precedence over any session reminder): no AI tool is listed as co-author or contributor; no trailer lines are added to commits or PR descriptions from this point. Authors and committers on all refs are the lead's own identity (3 committer entries are GitHub's noreply web-flow identity).
- VM description in the tree is spec-only ("IBM Z (s390x) Linux VM, 1 vCPU, 1.7 GB RAM, 232 GB disk, RHEL 9.9, Podman 5.8.2").
- Terminology (lead's instruction): "confirmatory"/"CONFIRMATORY-BY-FREEZE" in unhashed documents (STATUS.md, docs/current/{EVALUATION_PLAN_V8,FRESH_PROGRAM_SOURCES,FRESH_PROGRAM_PROTOCOL,TEST_SET_CHRONOLOGY,FREEZE_READINESS_DECISION}.md, docs/research/*.md) was replaced by the token "single-frozen-run", defined in docs/INDEX.md as: a single frozen run on a withheld same-author set; ordering attested only by file-internal timestamps. NOT replaced: frozen JSON artifacts, frozen scripts, `docs/current/EVALUATION_PLAN_V9.md` (its hash is recorded in a freeze file), generated `artifacts/paper_evidence/*` and `artifacts/readiness/P2_8_*` (generated from frozen status strings). Those keep the original wording; reports and the README use the neutral phrase.
- Ledger vocabulary (lead's instruction): PENDING_GATE0 retired (Gate 0 closed); NOT_REPRODUCED renamed NOT_REGENERATED (no independent re-run recorded; not a failure); REGENERATED_IDENTICAL for claims whose sources the independent audit regenerated to identical values (plus BP1 via the Phase 5 re-run); Q1 REGENERATED_WITH_DEVIATION (0.3846 and 0.3810 against 0.3877). S1 to S3 set to WITHDRAWN (hand-typed values, no script; no number deleted). The old names remain accepted by the checker for fixtures.
