# Phase 8 report: independent review. Gate 8 = PASS WITH DISCLOSED DEVIATION

Three agents that did not do the work reviewed it.

| Reviewer | Output | Result |
|---|---|---|
| Ledger-vs-artifact auditor | `AUDIT_LEDGER.md`, `artifacts/readiness/P8_audit_ledger.json`, `experiments/readiness/p8_audit_ledger.py` | 163 claims (at that time) checked: 0 sha256, value, CI or path mismatches; 70 claims re-run from their scripts to identical values; 27 findings (0 high, 9 medium) |
| Red-team reviewer | `RED_TEAM_REVIEW.md`, `REVIEWER_RESPONSE_MATRIX.md` | recommendation: reject in the present form, invitation to resubmit as a re-framed negative-result paper; 10 major concerns; R6 (confirmatory chronology) and R10 (methodology contribution not demonstrated) UNADDRESSED, others PARTIALLY addressed |
| Verifier | `VERIFIER_REPORT.md` | 9 of 9 checks PASS (18 frozen hashes in live tree and clone; check_claims exit 0; consistency 11/11; `sbg/ tests/` 857 passed, 4 skipped, 0 failed in the arm64 container; forbidden-claims grep clean; no independent-set scores; no VM password in tracked files; Docker not used) |

## What was fixed after review
- Auditor: restored dropped negative results to the ledger and README (N1a to N6); S1 to S3 set to NOT_FOUND; BP1/Q1 notes corrected; `regen_script` caveat added to FROZEN and NEGATIVE entries; reproduction_status legend clarified; CLAIM_DECISION wording tightened (D1 to D8); CONCLUSION_CHANGES extended (C1 to C6). See `CONCLUSION_CHANGES.md`.
- Red-team: the two reviewer-computed numbers (binary indicator 0.790 and mean within-program AUROC 0.893) were put under a script (`p2_16_binary_indicator.py`, ledger P216a to P216d) and a MAY sentence added.
- Verifier: VM hostname redacted from `vm_session_log.md` (it remains in git history on the pushed branch; see HUMAN_ACTIONS); Phase 1 heading updated.

## Open after review
- Not fixed, by design or for lack of means: red-team R6 and R10; the 11 PENDING_GATE0 ledger entries (A6, A6b, A13a to A13e, Q1, Q2, BP1, V8 and similar); F4 (sha256 pins cover runtime fields; 43 claims get new hashes on any honest re-run); F7 (status labels FROZEN on descriptive fields). See `AUDIT_LEDGER.md` and `REVIEWER_RESPONSE_MATRIX.md`.
