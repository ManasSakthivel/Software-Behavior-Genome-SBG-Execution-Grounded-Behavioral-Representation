# Phase 6 search protocol

Date of search: 2026-12-13. Searcher: one automated agent (single pass, no second screener). This was a **bounded, non-exhaustive, targeted search**. It is not a systematic review. Absence of a paper from the matrix says nothing about whether it exists.

## Tools and how full text was obtained
- WebSearch (standard mode) for discovery. WebSearch result snippets were treated as leads only; no bibliographic field was taken from a snippet (one snippet named the wrong authors for a paper; the PDF and Crossref were used instead).
- WebFetch could not read PDFs (returned compressed streams), so full texts were downloaded with `curl` and converted to text with `pypdf` 6.21.4 (venv in the scratchpad; extraction scripts `tools/ex.py`, `tools/pg.py`, not part of the repo). Each text has `=== PAGE n ===` markers; page pointers in the matrix are PDF page indices of the retrieved file, not journal page numbers.
- Metadata verification: arXiv ids via `https://export.arxiv.org/api/query?id_list=...` (title, authors, date compared with the PDF title page); DOIs via `https://api.crossref.org/works/<doi>`; two items without DOI (Bayer NDSS 2009, Schuler and Dallmeier WSR 2006) verified from the PDF title page plus the publisher/venue page found by search.
- dblp (`dblp.org/search`) returned an anti-bot page; not used.

## Queries (WebSearch, standard mode)
1. Kessel Atkinson "On the Efficacy of Dynamic Behavior Comparison for Judging Functional Equivalence" pdf -> no open copy found.
2. Sumner Zheng Bhansali Zhang "Comparative analysis of software behavioral traces" ... -> no match (Hoffman PLDI 2009 and unrelated patents returned). Follow-up Crossref query (title + 2010-2012 filter) found Sumner, Bao, Zhang "Selecting peers for execution comparison" (ISSTA 2011) as the nearest real record; not read.
3. dynamic birthmark software plagiarism detection API call sequence open access paper.
4. Bayer et al. "Scalable, Behavior-Based Malware Clustering" NDSS 2009 pdf.
5. Forrest et al. "A Sense of Self for Unix Processes" pdf.
6. BugsInPy ... pdf; QuixBugs ... pdf; Defects4J ... pdf; Just et al. "Are mutants a valid substitute..." pdf.
7. Madeyski et al. equivalent mutant SLR pdf; Papadakis et al. Trivial Compiler Equivalence pdf; Schuler and Zeller "Covering and uncovering equivalent mutants" pdf.
8. Cameron, Gelbach, Miller clustered errors pdf; AUC ties Mann-Whitney pdf.
9. McKeeman "Differential Testing for Software" pdf -> only secondary citations found (unread).
10. Direct arXiv ids chosen by the searcher for EquiBench, SeqCoBench, TRACED, CodeExecutor, Wang-Singh-Su, Piech, Blended embeddings, Danglot, Kessel, Krinke, Ojdanic, DeFreez, Geirhos, Kapoor, Allamanis, Arp, Sobreira, Martinez, Xia, Lones, CRUXEval, REval, NExT, benchmark-contamination survey, SemCoder. These were chosen from the searcher's prior knowledge and the repo's own citation list, then verified against arXiv; this is a source of selection bias (known/popular papers favoured).

## Candidates, retrieval and exclusion counts
Counts come from the candidate lists `b1.txt` to `b5.txt` and the extracted-text directory (scratchpad, not in repo).

| Step | Count |
|---|---|
| Unique candidate documents for which a PDF download was attempted | 43 |
| Of these, PDF retrieved and text extracted | 42 |
| Never retrieved (Trivial Compiler Equivalence, ICSE 2015: both hosts returned HTML pages) | 1 |
| Retrieved, then screened out of the matrix | 0 |
| Rows in `RELATED_WORK_MATRIX.md` | 42 |

Several first-attempt URLs failed and were retried with another host (Defects4J ISSTA 2014: UMass URL 404, then Ernst page copy OK; Just et al. FSE 2014: UMass URL not a PDF, then Ernst copy OK; Cameron-Gelbach-Miller: NBER URL not a PDF, then the UC Davis working-paper copy OK, so the *working-paper version* was read). Candidate lists were assembled partly from the searcher's prior knowledge and the repo's own citation list, not from a keyword query alone (see query 10), so the 43 are not a systematic sample of any literature.

One DOI guessed by the searcher (10.1002/stvr.1486) resolved to a different paper (Arcuri and Briand) and was discarded; the correct Schuler and Zeller DOI (10.1002/stvr.1473) was found by Crossref title query. Byrne (arXiv 1508.05503) is in the matrix but its tie-related content is incidental; it is flagged "not relied on".

## Inclusion / exclusion
Included: open-access full text retrievable without login; relevant to one of the six topic areas in the task; bibliographic data verifiable. Excluded: paywalled items (listed in `HUMAN_ACTIONS_P6.md`), items whose text did not extract, and all malware work other than two syscall/behaviour-profile papers (topic 6 was limited by the task to work that informs trace representations).

## Depth of reading (read this before trusting any matrix cell)
"Full text retrieved" is not "every page read line by line". For each paper the abstract and the passages located by targeted page-tracked searches (task, data, metric, limitations, threats to validity) were read. Row-level depth is stated in the last matrix column: `partial` means abstract plus the listed pages only. Cells with no page pointer are `NOT READ`. Long documents (Krinke 60 pages, CRUXEval 71 pages, Kapoor 29 pages, Cameron-Miller 53 pages, Ojdanic 39 pages) were read in part only.

## Known limitations of this search
One searcher, no second screener, no snowballing from the matrix papers' reference lists, no Google Scholar/IEEE Xplore/ACM DL access, English only, no date restriction. Topic 3 (output-differential oracles, differential testing) and the multiplicity-correction literature (Holm, Benjamini-Hochberg) are thinly covered or uncovered; see `PHASE_6_REPORT.md`. No claim is made that this literature base shows the absence of related work, and no novelty claim is made anywhere in these files.

## Close-out addendum (2026-12-14)
- Sumner, Bao, Zhang (ISSTA 2011) was retrieved from `https://www.cs.purdue.edu/homes/xyzhang/Comp/issta11.pdf` (found by one WebSearch, standard mode) and added as matrix row 43; matrix rows are now 43, PDFs retrieved and extracted 43 of 44 attempted. The PDFs were re-fetched with curl into the scratchpad and extracted with pypdf; none is stored in the repo.
- Re-fetched for the full reads and metadata checks: Piech (arXiv 1505.05969), Wang, Singh, Su (arXiv 1711.07163, v4 = ICLR 2018 version). Already held: Bayer NDSS 2009, Kessel N-version, DeFreez, Defects4J.
- Crossref lookups made: 10.1145/2001420.2001458, 10.1109/tse.2011.70, 10.1145/2610384.2628055, 10.1007/s11416-006-0012-2 (appeared in a free-text search for TTAnalyze: 'Dynamic Analysis of Malicious Code', J. Comput. Virol. 2006, a different paper that presents TTAnalyze; not used), plus free-text queries for 'Comparative analysis of software behavioral traces', 'Precise execution comparison regression detection' and 'Buch Trivedi SANER 2019'. dblp returned an anti-bot page again.
- WebSearch snippets (Sumner ISSTA 2011 authors/pages, TTAnalyze EICAR 2006) were used as leads only; the stated fields come from the PDF title page or Crossref, except TTAnalyze, whose fields come from reference [14] of the Bayer PDF and stay unverified.
- Depth upgrades this pass (every body page read; reference lists skipped): Bayer (row 17), Piech (row 7), Wang-Singh-Su (row 6; appendix unread), Kessel N-version (row 21), Sumner (row 43). Rows with 'full' depth are now 7.
