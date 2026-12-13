# Archive index

All items moved with `git mv`, contents unmodified. Each has a sibling `<name>.superseded` containing `SUPERSEDED_BY: CLAIMS.md`.

| Original path | New path | Why moved |
|---|---|---|
| `paper/empirical_sprint_2026-11-04/agent_1` | `archive/paper/empirical_sprint_2026-11-04/agent_1` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/empirical_sprint_2026-11-04/agent_2` | `archive/paper/empirical_sprint_2026-11-04/agent_2` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/empirical_sprint_2026-11-04/agent_4` | `archive/paper/empirical_sprint_2026-11-04/agent_4` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/empirical_sprint_2026-11-04/agent_5` | `archive/paper/empirical_sprint_2026-11-04/agent_5` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/empirical_sprint_2026-11-04/agent_6` | `archive/paper/empirical_sprint_2026-11-04/agent_6` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/empirical_sprint_2026-11-04/agent_7` | `archive/paper/empirical_sprint_2026-11-04/agent_7` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/final_empirical_readiness_2026-11-05/agent_1` | `archive/paper/final_empirical_readiness_2026-11-05/agent_1` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/final_empirical_readiness_2026-11-05/agent_2` | `archive/paper/final_empirical_readiness_2026-11-05/agent_2` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/final_empirical_readiness_2026-11-05/agent_3` | `archive/paper/final_empirical_readiness_2026-11-05/agent_3` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/final_empirical_readiness_2026-11-05/agent_4` | `archive/paper/final_empirical_readiness_2026-11-05/agent_4` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/final_empirical_readiness_2026-11-05/agent_5` | `archive/paper/final_empirical_readiness_2026-11-05/agent_5` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `paper/final_empirical_readiness_2026-11-05/agent_6` | `archive/paper/final_empirical_readiness_2026-11-05/agent_6` | Agent sprint workspace (Nov 2026 sprint output); superseded by CLAIMS.md and frozen V9/V10 artifacts |
| `FINAL_STANFORD_READINESS_REPORT.md` | `archive/FINAL_STANFORD_READINESS_REPORT.md` | Superseded readiness verdict; claims now governed by CLAIMS.md |
| `artifacts/paper_evidence/RESEARCH_STATUS.md` | `archive/artifacts/paper_evidence/RESEARCH_STATUS.md` | Superseded research status doc (pre-V10 numbers) |
| `artifacts/paper_evidence/RESEARCH_STATUS_V3.md` | `archive/artifacts/paper_evidence/RESEARCH_STATUS_V3.md` | Superseded research status doc (pre-V10 numbers) |
| `artifacts/paper_evidence/RESEARCH_STATUS_V4.md` | `archive/artifacts/paper_evidence/RESEARCH_STATUS_V4.md` | Superseded research status doc (pre-V10 numbers) |
| `reports/external_validation/SBG_UPDATED_EXTERNAL_VALIDATION_REPORT.md` | `archive/reports/external_validation/SBG_UPDATED_EXTERNAL_VALIDATION_REPORT.md` | Nov 16 external validation report with "READY FOR SUBMISSION" verdict; unsupported by later audits |
| `reports/external_validation/SBG_FIVE_DATASET_VALIDATION_REPORT.md` | `archive/reports/external_validation/SBG_FIVE_DATASET_VALIDATION_REPORT.md` | Nov 20 "complete empirical recovery" external report; overclaims |
| `reports/external_validation/SBG_EXTERNAL_RESULTS_MATRIX.csv` | `archive/reports/external_validation/SBG_EXTERNAL_RESULTS_MATRIX.csv` | Matrix backing the Nov 20 five-dataset report; includes historical-artifact rows |

Not moved: per-dataset CSVs in reports/external_validation (kept in place as evidence), docs/archive/superseded/FINAL_SCIENTIFIC_STATUS_V3/V4.md (already archived).
| `paper/final_empirical_readiness_2026-11-05/FINAL_SPRINT_COMPLETION_STATUS.md` | `archive/paper/final_empirical_readiness_2026-11-05/FINAL_SPRINT_COMPLETION_STATUS.md` | Sprint status log with untraceable numbers and a COBOL mention; superseded by CLAIMS.md |

## Clean-up for submission preparation (2026-12-13)

Moved with `git mv` (not committed), contents unmodified; each has a `.superseded` sidecar. Checks after the move: consistency 11/11, `check_claims.py` exit 0, 18 of 18 frozen hashes.

| Original path | New path | Why moved |
|---|---|---|
| `STATUS.md` | `archive/STATUS.md` | Root status file dated October 2026 that opens with "NOT validated" text and Phase 2 blocker text; superseded by `README.md`, `CLAIMS.md` and `reports/readiness/FINAL_READINESS_REPORT.md`. No script, test or manifest referenced it |
| `docs/SBG_BOB_HANDOFF.md` | `archive/docs/SBG_BOB_HANDOFF.md` | October 2026 hand-off specification for an earlier review; superseded; no script, test or manifest referenced it |
| `docs/SBG_BOB_FINAL_HANDOFF_REPORT.md` | `archive/docs/SBG_BOB_FINAL_HANDOFF_REPORT.md` | Companion hand-off report of the same date; superseded |

Everything else considered for archiving is referenced by a script, test, manifest or current document and stays in place; see `docs/REPO_MAP.md` ("Items considered and not moved").
