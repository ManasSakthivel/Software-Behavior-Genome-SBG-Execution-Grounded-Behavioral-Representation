# Human actions: citations and prior-art close-out (2026-12-14)

## 1. Kessel and Atkinson, SCAM 2019 (needs a browser)
- Work: M. Kessel and C. Atkinson, "On the Efficacy of Dynamic Behavior Comparison for Judging Functional Equivalence", SCAM 2019, pp. 193-203, DOI 10.1109/SCAM.2019.00030 (Crossref-verified).
- Repository link for the lead to open in a browser: **madoc.bib.uni-mannheim.de/53324** (University of Mannheim repository).
- Status: **NOT READ.** No local copy was found. Search done: `find` over the whole home directory with no depth limit for names matching `*kessel*`, `*00030*`, `*53324*`, `*efficacy*`, `*behavior*comparison*` / `*behaviour*comparison*`, plus a PDF search of the repo including untracked files and of ~/Downloads, ~/Desktop, ~/Documents. The only hits were unrelated (Cobol include files named IP000302, Chrome/Slack caches) and an older note set under `~/.Trash/SBG-FINALREVIEW/IEEE_ACCESS_PRE_SUBMISSION/` (Kessel's 2023 dissertation, two JSS 2024 papers, an FSE 2026 paper, and a follow-up note that itself records the SCAM 2019 paper as abstract-only). None of those is the SCAM 2019 paper, and none was used to fill matrix cells.
- Consequence: every cell for this paper in the related-work matrix stays NOT READ; nothing beyond the abstract may be claimed; no 'differs from' statement against it may be written until a person has read the full text.
- What to do: open the link, and if a PDF is available, place it OUTSIDE the repository (for example ~/Downloads) and tell the agent its path; it must not be committed (paywalled paper).
- Fields to fill from the PDF when available: representation compared; how equivalence labels were obtained; whether edit size or other confounds were controlled; stimulus (test) counts; datasets; results.

## 2. Sumner et al., "ICST 2011" (decision)
- The cited work does not exist as written (no Crossref record; Crossref 10.1109/tse.2011.70 is "Precise Calling Context Encoding", IEEE TSE 2012, by Sumner, Zheng, Weeratunge, Zhang; the repo also mislabels it TOSEM).
- Nearest real record, read in full: Sumner, Bao, Zhang, "Selecting peers for execution comparison", ISSTA 2011, 10.1145/2001420.2001458. It does not match the repo's description (lossless hash-based regression detection, 6 C programs, heap state).
- Decide: (a) ISSTA 2011 is the intended work and the matrix entry stays as corrected, or (b) another Sumner/Zhang paper was meant (candidates not read: "Comparative causality", ICSE 2013, 10.1109/icse.2013.6606573). Say which, with the source of the original claim.

## 3. "Buch and Trivedi, SANER 2019" (decision) - UNRESOLVED  **[Resolved 2026-12-14: citation removed from the project by the lead's decision; nothing relies on it.]**
- Does not exist as cited. Candidate A: Siow et al., SANER 2022, 10.1109/saner53432.2022.00073 (title match). Candidate B: Buch and Andrzejak, SANER 2019, 10.1109/saner.2019.8668039 (author/venue/year match; AST aggregation for clone detection). Supply the author's intent and the claim it was meant to support.

## 4. TTAnalyze (decision, minor)
- The repo cites the NDSS 2009 clustering paper under the label "TTAnalyze". Labels corrected in the matrix. Decide whether the separate tool paper (Bayer, Kruegel, Kirda, "TTAnalyze: A Tool for Analyzing Malware", EICAR 2006) should be cited at all; its fields are unverified (no DOI, no independent record fetched) and kept in `references_unverified.bib`. Older docs (archive/, artifacts/v5, artifacts/research) still carry the 'TTAnalyze = syscall n-gram' claim; see CITATIONS_CLOSEOUT.md.

## 5. Not yet read (unchanged from HUMAN_ACTIONS_P6.md)
Trivial Compiler Equivalence (ICSE 2015), McKeeman 1998, Jin/Orso/Xie ICST 2010, Holm 1979, Benjamini-Hochberg 1995, Hanley-McNeil 1982, Gulzar et al. ICSE-SEIP 2019. PRIOR_ART_MATRIX entries [1]-[40] not in references.bib remain unverified.
