# Human actions
- [ ] Citations needing a human (Phase 0.4): Sumner et al. ICST 2011 (no Crossref match); Bayer TTAnalyze (stub); "Buch & Trivedi SANER 2019" does not exist as cited; Piech checked by title/arXiv id only; PRIOR_ART_MATRIX #1-40 author-year entries not looked up. See reports/readiness/PHASE0_4_citations.md.  **[Resolved 2026-12-14: citation removed from the project by the lead's decision; nothing relies on it.]**
- [ ] Obtain full text of Kessel & Atkinson (SCAM 2019, 10.1109/SCAM.2019.00030) via IBM access (Phase 6).
- [ ] Random-forest 0.9552 on V10 is not in any artifact; must be reproduced by a script (Phase 2.1) before it enters the ledger.
- [ ] Frozen results used CPython 3.13.15; VM container has 3.13.18 (s390x). Review any differences in the Phase 0 report.

## Added by the unattended final run (2026-12-13)
- [ ] **Sign off `reports/readiness/CLAIM_DECISION.md`** (framing, MAY sentences, NOT list, candidates; it is marked PENDING HUMAN SIGN-OFF). Nothing in the manuscript should be written from it before then.
- [ ] **Go/no-go for the Phase 4 scoring run.** Preconditions: committed tree, `python3 experiments/readiness/p4_freeze_manifest.py verify` prints MANIFEST VERIFIED, label audit done. Exact command: see `reports/readiness/PHASE_4_REPORT.md` ("Frozen run", marked NOT RUN). The run is irreversible by design; do not execute it before the audit.
- [ ] **Second-person label audit**: fill `human_label` and `notes` in `reports/readiness/P4_label_audit_sample.csv` (60 pairs, seed 42). All rows are empty now.
- [ ] **Obtain full texts** listed in `reports/readiness/literature/HUMAN_ACTIONS_P6.md`, first Kessel and Atkinson (SCAM 2019, 10.1109/SCAM.2019.00030) via IBM access; also Trivial Compiler Equivalence (ICSE 2015), McKeeman 1998, Jin/Orso/Xie 2010, Holm 1979, Hanley and McNeil 1982; resolve Sumner ICST 2011, Bayer TTAnalyze label, "Buch and Trivedi SANER 2019" (does not exist as cited).  **[Resolved 2026-12-14: citation removed from the project by the lead's decision; nothing relies on it.]**
- [ ] **Licences** (LICENSES_PROVENANCE.md): resolve the ansible GPL-3.0 units inside the MIT tree; unknown licences (matplotlib and tqdm units, SeqCoBench, Bugs.jar and Codeflaws material, BugsInPy catalogue); upstream attribution for BugsInPy units; authorship of the 64 base programs. Decide whether SeqCoBench/Bugs.jar/Codeflaws material appears in the paper at all.
- [ ] **Zenodo DOI**: mint after the PR is merged and the commit to be archived is fixed; add to CITATION.cff (which currently points to an archived report).
- [ ] **PR review**: the PR from `ieee-access-readiness` to the default branch is open for review and has NOT been merged.
- [ ] Decide on the unexplained published-protocol deviation (accepted with a tolerance chosen after seeing the data): keep as a disclosed limitation or invest in an x86_64 reproduction (untested `Containerfile.amd64`).
- [ ] Decide whether to run a Monte Carlo coverage check of the percentile cluster bootstrap with 11 and 19 clusters (red-team R7).
- [ ] Review `reports/readiness/RED_TEAM_REVIEW.md` and `REVIEWER_RESPONSE_MATRIX.md`: two concerns are UNADDRESSED (confirmatory chronology, methodology contribution not demonstrated).
- [ ] Update stale `docs/current/REPRODUCTION.md`, `STATISTICAL_PROTOCOL.md` (permutation vs bootstrap p) and `CITATION.cff`.
- [ ] Record the digest of `python:3.13.15-slim` and a multi-arch base digest before merging further Containerfile changes.
