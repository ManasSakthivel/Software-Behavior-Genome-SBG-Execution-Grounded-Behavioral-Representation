# Final close-out report (2026-12-14)

PR: https://github.com/ManasSakthivel/Software-Behavior-Genome-SBG-Execution-Grounded-Behavioral-Representation/pull/5 (branch `ieee-access-final`, open, not merged, nothing pushed to `main`).

This report does not say the project is ready. It lists which checks were run and which were skipped.

| Task | Status | Evidence |
|---|---|---|
| 1 Commit the label audit | PARTLY BLOCKED | Blind cases (60 base programs and 60 diffs) committed in `reports/readiness/label_audit/blind_cases/`; report written in `reports/readiness/P4_LABEL_AUDIT_REPORT.md`. The auditor result CSV, key and labels were not available (`~/sbg_audit_inputs/` does not exist), so the figures (50 of 60 agree; 10 disagreements, 7 in S2 EQUIVALENT) are stated as provided by the owner and are NOT verified here. The 19 CHECK rows are PENDING HUMAN REVIEW |
| 2 V10 label check (report only) | DONE | `reports/readiness/V10_LABEL_COVERAGE.md`, `artifacts/readiness/P5B_V10_LABEL_COVERAGE.json`, ledger VC1, VC2. Every V10 program defines one function, which is the oracle entry; 0 of 644 pairs have the whole change outside it; 3 CHANGED and 1 EQUIVALENT pair also differ in a helper the traced run never calls; statement coverage of base programs is partial. No label changed |
| 3 Preregistration note | DONE | `docs/current/EVALUATION_PLAN_INDEPENDENT_STATUS.md` (companion file; the plan is hash-frozen and was not edited); linked from `docs/INDEX.md` and the README |
| 4 Citations | DONE (Kessel UNREAD) | Buch and Trivedi removed from `references.bib`, `references_unverified.bib`, the prior-art matrix, citation docs and readiness reports (frozen JSON artifacts and `archive/` keep old text); Sumner cited as Sumner, Bao and Zhang, ISSTA 2011 only; Kessel and Atkinson stays UNREAD (no PDF found); `.gitignore` blocks Kessel PDFs |
| 5 CLAIM_DECISION edits a to e | DONE | `reports/readiness/CLAIM_DECISION.md` (still PENDING HUMAN SIGN-OFF): reframed as empirical evaluation study and reproducibility record; anticonservative-bootstrap caveat linked to every interval or p-value sentence; output-silent note cross-referenced into CS-M18; forbidden sentence "reported intervals are well calibrated" added; section 4 not adopted; limitations list (section 4b) added |
| 6 Threats and ledger | DONE | `THREATS_TO_VALIDITY.md` T-26 (label validity) and limitations line; ledger LV1 |
| 7 Chronology note | DONE | `docs/current/TEST_SET_CHRONOLOGY.md` (points to `COMMIT_MAP_MAIN_SCRUB.csv`) |
| 8 Licence status lines | DONE | `LICENSING_DECISIONS.md` section "Status lines" (not legal advice): R1 GPL ansible units, R2 header copyright lines, R3 unknown-provenance corpora, R4 to R6 (Bugs.jar, Codeflaws, SeqCoBench) each OPEN with a status line; R7 resolved |
| 9 README | DONE | Leads with the IEEE Access target and status line; keeps every negative result; label-audit section; independent set not scored |
| 10 Verification | SKIPPED at the owner's instruction | Only the claims checker (`check_claims.py`, exit 0) and the README/CLAIM_DECISION regeneration were run after the edits. NOT run in this close-out: the 18-hash check, `consistency_check.py`, the full container test suite (a started run was stopped), the hostname-fragment and trailer greps, the `artifacts/independent` check. The previous close-out verifier (10 of 10, commit `f326e505`) predates the history rewrite and these edits |

## Open items for the owner
- 19 label-audit CHECK rows (human review); place the auditor result CSV, key and labels in `reports/readiness/label_audit/` so the counts can be recomputed by a script.
- Sign-off of `CLAIM_DECISION.md` (still pending).
- Kessel and Atkinson PDF (place outside the repository; open madoc.bib.uni-mannheim.de/53324).
- Zenodo DOI and a timestamped preregistration, deferred until submission.
- Run the skipped verification (frozen hashes, consistency check, container tests, greps) before relying on this branch; CI on the PR will run the repository's own jobs.
- Older remote branches and two tags still carry old trailers (see the main-scrub entry in `DECISIONS_LOG.md`).
