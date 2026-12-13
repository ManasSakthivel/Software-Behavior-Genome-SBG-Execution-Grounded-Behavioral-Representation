# Phase 6 report: literature base

Date: 2026-12-13. One agent, bounded non-exhaustive search; see `reports/readiness/literature/SEARCH_PROTOCOL.md`.

## What was done
- 43 candidate open-access PDFs attempted; 42 retrieved and text-extracted with `pypdf`; 1 not retrievable (Trivial Compiler Equivalence). Matrix rows: 42 (`literature/RELATED_WORK_MATRIX.md`). Bibliography entries: 42 (`literature/references_verified.bib`), each with a verification URL (arXiv API and/or Crossref; two items without DOI verified from the PDF title page plus the venue page).
- Topic coverage (rows, matrix topic codes): equivalence benchmarks 3; dynamic/trace representations and birthmarks 14; behaviour-change/mutation 6; bug and repair benchmarks 7; evaluation methodology 10; syscall/behaviour profiles 2.
- Depth: 2 rows read in full (two-page papers); 40 rows `partial` (abstract plus the pages named in the row). None of the 42 was read line by line. This is weaker than "full text read" in the task wording; the matrix says so per row.

## Gate
- Mechanical check (script run in this phase): all 42 rows; every task, representation, data, metric and baselines cell is either `NOT READ`, `n/a`, or carries a PDF page pointer; 0 unflagged cells after one fix (Wang and Su metric). Gate: **PASS on the stated criterion (no unsupported cell)**, with the caveat that "supported" means a passage on the cited page was read, and pages were chosen by targeted search, not sequential reading. The "Relation to SBG" column is the agent's own comparison, not a quoted claim.
- Metadata: every bib entry was compared to arXiv and/or Crossref output; five title/venue mismatches (Xia, Wang and Su, Kessel, Lones, DeFreez) are recorded in entry comments.

## Findings relevant to the paper (neutral)
- Six statements in the repo's prior-art matrix/bib are contradicted by pages read (NOTES B1-B6): Piech representation and languages, Wang-Singh-Su language, Bayer representation/metrics/label, Defects4J bug count, DeFreez description, and the `just2014defects4j` bib key pointing to the mutants paper.
- Statements not supportable by this search: Sumner entry, "no prior work" coverage gaps, "still novel" paragraphs, "multi-language" SBG-delta wording versus the Python-only tracer (NOTES B7-B10).
- Methodology: few-cluster inference warnings (Cameron et al., p1) apply to regression tests; coverage of the percentile cluster bootstrap with 11 and 19 programs is not established by the literature read. Tie-corrected AUC convention located (Grendar, p5). Multiplicity guidance located (Lones p22); Holm primary source unread.
- EquiBench p7 reports model accuracy varies with syntactic similarity of pairs; SeqCoBench p1 reports little gap to match-based metrics. Both are reported as findings of those papers about LLM judges, with no inference about SBG.

## Gaps
Output-differential oracles and differential testing (McKeeman, Jin et al., Gulzar et al.) unread; equivalent-mutant detection by compiler (TCE) unread; Kessel and Atkinson SCAM 2019 unread; Holm and Hanley-McNeil primary sources unread; Sumner unresolved; executable-semantics LLM papers (SemCoder, CRUXEval, REval, NExT) abstract-only; no snowballing; no Google Scholar/IEEE/ACM access; target of 25-45 papers met by count (42) but not by depth. Details and owners in `literature/HUMAN_ACTIONS_P6.md`.

## Files written
`reports/readiness/literature/{SEARCH_PROTOCOL,RELATED_WORK_MATRIX,NOTES,HUMAN_ACTIONS_P6}.md`, `reports/readiness/literature/references_verified.bib`, `reports/readiness/PHASE_6_REPORT.md`. No ledger numbers are proposed; no repo file outside these was edited.
