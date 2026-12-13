# Phase 0 report: Gate 0 = OPEN

Date: 2026-12-12. Branch ieee-access-readiness (tag pre-readiness-audit at start).

## Done
- 0.1 Hash baseline: 18/18 frozen hashes match (reports/readiness/hashes_start.json); re-verified after Phase 0 and Phase 1 (0 mismatches).
- 0.2 Archive: 19+1 items moved to archive/ with .superseded sidecars and archive/INDEX.md (PHASE0_2_archive.md). Three non-frozen scripts repointed to archive paths (stanford_gate.py, verify_trace_v3/v4.py).
- 0.3 README rewritten (PHASE0_3_readme.md). Random-forest 0.9552 omitted: no artifact backs it.
- 0.4 Citations: Kessel & Atkinson DOI corrected to 10.1109/SCAM.2019.00030; EquiBench cited as arXiv:2502.12466; references.bib has 32 entries, several UNVERIFIED (HUMAN_ACTIONS.md).
- 0.5 Containerfile (Podman) built on the s390x VM; see PHASE0_5_container.md and the Mac container report PHASE0_6_mac_container.md.
- C8 and STANFORD_GATE.json aligned with the README rewrite, approved by the lead (CONCLUSION_CHANGES.md). Gate verdict unchanged at 8/20.

## 0.6 Reproduction results
| Step | Where | Result |
|---|---|---|
| pytest sbg/ tests/ | s390x container, CPython 3.13.18 | 803 passed, 4 skipped |
| verify_trace_v4.py | s390x container | 35/35 |
| consistency_check.py | s390x container (before C8 fix) | 8/10, C8 and C10 failed; both fixed, now 11/11 locally |
| make reproduce-fast | s390x container | ran (hard-negative and regression outputs written) |
| reproduce-v5 (published protocol) | s390x VM | NOT COMPLETED: pair 112 does not finish on 1 CPU |
| reproduce-output-free | Mac, scratch copy | Pre-fix code (dc09fe40) matches the frozen file on all 378 evaluated pairs; post-fix code differs on 45 pairs (input-aliasing defect). Output-free half CLOSED. |
| reproduce-v5 (published protocol) | Mac, scratch copy | COMPLETED, does NOT match: 130 of 643 evaluated pairs differ in SBG V5 score (max abs diff 0.0097 post-fix, 0.0095 pre-fix). Same pairs differ under pre-fix and post-fix code. |
| pytest tests/ | Mac, CPython 3.13.5 | aborts (rc 134) in test_tracer_isolation recursion-error test; identical with all readiness changes stashed, so pre-existing and Mac-specific. The 40 claims tests pass. |

## Open criterion (why Gate 0 is OPEN)
The published-protocol re-run finished and does not match the frozen artifact. Differences are confined to ds_hash_table (11 pairs) and res_object_pool (48 pairs) by event count (59 pairs); sort_heapsort matches. Pre-fix and post-fix code give the same differing pairs, so the input-aliasing defect does not explain this half. The cause is UNEXPLAINED. A state-dependent cause (cold import of random changes the call stack) is a suspicion only and has not been tested.
Effect size (experiments/readiness/p2_12_repro_auroc.py, artifacts/readiness/P2_12_repro_auroc.json): pooled AUROC on the 643 pairs moves by at most 0.0006 for any of the four scores (SBG V5: frozen 0.5457, pre-fix re-run 0.5458). This is a diagnostic; it does not close the gate. Ledger entries AL1, AL1b, AL2.
Pair 112 (PAIR112_PROVENANCE.md) completed on the Mac and the frozen run's no-timeout record stands.

## What closes Gate 0
Under (B): the published re-run must match the frozen artifacts, or the lead accepts the documented, measured gap (AL2) and its disclosure in the threats section. Mac scores differ from frozen, so this is a lead decision.
Also pending: the container-based reproduction on the Mac (REPRODUCE.md).

## Findings that need a human
- The s390x VM (1 CPU) cannot do heavy extraction; use it for container build and light tests only.
- Interpreter patch versions differ: frozen 3.13.15, Mac 3.13.5, VM image 3.13.18.
