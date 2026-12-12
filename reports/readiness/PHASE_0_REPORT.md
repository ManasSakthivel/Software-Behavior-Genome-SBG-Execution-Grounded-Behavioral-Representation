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
| reproduce-v5 and reproduce-output-free | Mac 14 cores, CPython 3.13.5, scratch copy | IN PROGRESS at time of writing |

## Open criterion (why Gate 0 is OPEN)
The published-protocol reproduction has not completed and been compared with the frozen artifacts. Pair test__ds_hash_table__sp-1_s0 is outcome (B) in PAIR112_PROVENANCE.md: the frozen run scored it with no timeout or skip, yet re-extraction takes minutes per program on a 14-core Mac (pairs 101-125 took about 743 s) against about 25 s per variant implied by docs/current/REPRODUCTION.md. The cause of the gap is UNEXPLAINED. sbg/v5/temporal_genome_v5.py lines 374-382 are O(U^2 * L^2) and unchanged since the frozen commit.

## What closes Gate 0
Under (B): the Mac reproduction of reproduce-v5 and reproduce-output-free finishes and matches the frozen artifacts (per-pair score diffs, max absolute difference reported), and the discrepancy is disclosed in the threats section. If any Mac score differs from frozen, stop and ask the lead.
Also pending: the container-based reproduction on the Mac (REPRODUCE.md).

## Findings that need a human
- The s390x VM (1 CPU) cannot do heavy extraction; use it for container build and light tests only.
- Interpreter patch versions differ: frozen 3.13.15, Mac 3.13.5, VM image 3.13.18.
