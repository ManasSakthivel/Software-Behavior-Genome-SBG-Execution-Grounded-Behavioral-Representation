# Human actions for Phase 6 (literature)

Items the lead must obtain or decide. Nothing below was read; any statement about these works elsewhere in the repo remains unsupported until a person reads them.

## Paywalled or unreachable full texts
1. **Kessel and Atkinson, "On the Efficacy of Dynamic Behavior Comparison for Judging Functional Equivalence", SCAM 2019, pp. 193-203, DOI 10.1109/SCAM.2019.00030** (Crossref-verified by Phase 0.4). No open copy found by one web search. Try IBM access, the University of Mannheim repository (MADOC), or the authors. The repo's README/prior-art positioning against this work cannot be written from the abstract. Their related open paper (N-version assessment, arXiv 2409.14071) was read only in part (matrix row 21).
2. **Papadakis, Jia, Harman, Le Traon, "Trivial Compiler Equivalence", ICSE 2015, DOI 10.1109/ICSE.2015.103** (Crossref-verified). Download returned HTML on two hosts (orbilu.uni.lu, UCL discovery). Needed for the equivalent-mutant detection comparison.
3. **McKeeman, "Differential Testing for Software", Digital Technical Journal 10(1):100-107, 1998** (citation details only from secondary sources). Not read. Output-differential oracles are therefore uncovered by primary reading in this phase.
4. **Jin, Orso, Xie, "Automated Behavioral Regression Testing", ICST 2010** (DOI 10.1109/ICST.2010.64 per Phase 0.4 Crossref). Not searched for open full text beyond one attempt; not read.
5. **Holm (1979), "A simple sequentially rejective multiple test procedure", Scand. J. Statist.; Benjamini and Hochberg (1995)** (not attempted; both behind publisher access). The README's Holm correction cites no primary source; Lones (p22) was read only as general multiplicity guidance.
6. **Hanley and McNeil (1982), "The meaning and use of the area under a ROC curve"** (not retrieved). Only a 2025 single-author preprint (Grendar) was read on ties.
7. **Gulzar et al. (ICSE-SEIP 2019), differential testing practice paper** cited in Kessel (p7), DOI printed there as 10.1109/ICSE-SEIP.2019.00016. Not read; a lead for the differential-testing topic.
8. **Tamada et al., dynamic birthmarks based on API calls (NAIST report found by search)** and Wang et al. CCS 2009 behaviour-based theft detection: not retrieved.
9. **Cameron, Gelbach, Miller (2008)**: the 2006 working paper was read, not the published Review of Economics and Statistics article. **TRACED, Wang and Su, Tian et al.**: preprint/arXiv texts read, not the published versions.

## Unresolved citations in the repo
- **Sumner et al., "Comparative analysis of software behavioral traces", ICST 2011.** No match in Crossref by title. Nearest real record found: Sumner, Bao, Zhang, "Selecting peers for execution comparison", ISSTA 2011, DOI 10.1145/2001420.2001458 (Crossref query only, unread). A person must decide what was intended; the prior-art entry [42] describes a work I could not locate.
- **Bayer, "TTAnalyze".** The repo's entry [5] cites the NDSS 2009 clustering paper under the label TTAnalyze. The NDSS 2009 paper is "Scalable, Behavior-Based Malware Clustering" (read, verified, no DOI). TTAnalyze is a different tool paper (cited as ref 14 in that paper); decide which is meant. `references.bib` stub entry `bayer2009ttanalyze` should be repointed or removed.
- **"Buch and Trivedi, SANER 2019".** Does not exist as cited (already known: the title belongs to Siow et al., SANER 2022; see `PHASE0_4_citations.md`). Phase 6 did not locate any "Buch and Trivedi" paper; no action possible without the author's intent.  **[Resolved 2026-12-14: citation removed from the project by the lead's decision; nothing relies on it.]**
- **Piech et al.** Now verified for authors, title and ICML 2015 venue from the PDF title page (p1), arXiv 1505.05969; the Phase 0.4 note "venue and author list not re-checked" can be closed. The prior-art entry [41] still mis-describes the paper (see NOTES B1).
- **PRIOR_ART_MATRIX.md entries [1]-[40] not looked up** (list in `PHASE0_4_citations.md` item 4) remain unverified; Phase 6 covered only a subset of topics.

## Decisions for the lead
- Replace `references.bib` key `just2014defects4j` (currently the mutants paper) or add the Defects4J tool paper 10.1145/2610384.2628055; both are in `references_verified.bib` as `just2014mutants` and `just2014defects4j`.
- Decide whether to run a Monte Carlo coverage check for the percentile cluster bootstrap with 11 and 19 clusters (NOTES B11). Not done here (frozen harness rules).
- Decide whether to rewrite CG-1..CG-7 and the "still novel" paragraphs neutrally (NOTES B10).

## Close-out update (2026-12-14)
Superseded by `reports/readiness/HUMAN_ACTIONS_CLOSEOUT.md` and `reports/readiness/CITATIONS_CLOSEOUT.md` for the Sumner, Bayer/TTAnalyze, Buch-Trivedi, Piech and `just2014defects4j` items. Correction: TTAnalyze is an EICAR 2006 paper (ref [14] of the Bayer NDSS 2009 PDF), not DIMVA 2006. The Kessel and Atkinson SCAM 2019 item remains open.  **[Resolved 2026-12-14: citation removed from the project by the lead's decision; nothing relies on it.]**
