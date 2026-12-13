# Phase 0.4 citation verification (2026-12-12)

Method: DOIs checked via `https://api.crossref.org/works/<doi>`; arXiv ids via `https://export.arxiv.org/api/query?id_list=<id>`; title, authors, venue, year compared with what the repo docs state. Only metadata was checked, no full texts. Source of the citation list: grep of DOIs / arXiv ids across `artifacts/paper_evidence`, `docs`, `reports`, `paper`. Output: `/Users/manassakthivel/Desktop/SBGFINAL/sbg/references.bib`.

## Doc corrections (in `artifacts/paper_evidence/`)
- Kessel & Atkinson: `10.1109/SCAM.2019.00019` -> `10.1109/SCAM.2019.00030` in the citation lines of FINAL_PREMANUSCRIPT_RELEASE_CHECK.md, NOVELTY_CLAIM_TO_EVIDENCE.md, RELATED_WORK_NOVELTY_AUDIT.md; dated 2026-12-12 note appended to each. The old DOI remains only inside correction notes (it is Harrand et al.).
- EquiBench: OpenReview / "NeurIPS 2025 Workshop" replaced by arXiv:2502.12466 (title on arXiv: "...Reasoning about Program Semantics..."; 11 authors); note appended.

## VERIFIED (key entries, URL checked)
- Danglot et al.: arXiv:1902.08482 (export.arxiv.org) and DOI 10.1007/s10664-019-09794-7 (Crossref) are the same paper; EMSE 2020, pp. 2379-2415. Match.
- EquiBench: arXiv:2502.12466 (export.arxiv.org), posted 2025-02-18, 11 authors Wei ... Aiken. Venue not confirmed.
- Kessel & Atkinson: Crossref 10.1109/SCAM.2019.00030, SCAM 2019, pp. 193-203. Match. (.00019 = Harrand et al., "Strengths and Behavioral Quirks of Java Bytecode Decompilers".)

## VERIFIED (all other bib entries)
Crossref (https://api.crossref.org/works/DOI): 10.1109/SCAM.2019.00019, 10.1145/3597503.3608140 (TRACED), 10.1145/3502852 (Yu), 10.1145/3530786 (Ojdanic), 10.1145/3183440.3195042 and 10.1145/3236024.3236059 (DeFreez; two distinct papers), 10.1145/1453101.1453131 (Person), 10.1145/143062.143152 (Podgurski), 10.1145/1572272.1572283 (Jiang & Su), 10.1109/ICST.2010.64 (Jin/Orso/Xie), 10.1109/saner.2019.8668039 (Buch & Andrzejak), 10.1109/saner53432.2022.00073 (Siow et al.), 10.1145/3037697.3037754, 10.1145/3314221.3314596 (Churchill), 10.1145/1295014.1295038 (Evans & Savoia), 10.1109/sp.2019.00003 (Asm2Vec), 10.1145/2635868.2635929 (Just), 10.1145/3385412.3385999 (Wang & Su PLDI 2020), plus query matches SYMDIFF 10.1007/978-3-642-31424-7_54, code2vec 10.1145/3290353, Moser 10.1109/sp.2007.17.
arXiv (export.arxiv.org): 1711.07163, 2409.14071, 2406.04710, 2505.04311, 2408.11081, 1802.07779, 2112.14566, 1505.05969 (Piech; title only, ICML venue and authors not checked).
Entries whose Crossref record was only recorded with family names carry family names only in the bib.

## UNVERIFIED / for a human
1. Sumner et al., "Comparative analysis of software behavioral traces", ICST 2011: no match found (nearest: 10.1109/tse.2011.70, 10.1109/icse.2013.6606573). In bib with `note={UNVERIFIED}`.
2. Bayer et al., TTAnalyze (NDSS 2009): not found via Crossref; stub entry.
3. Repo citation "Buch & Trivedi, SANER 2019" does not exist as cited (title belongs to Siow et al. SANER 2022; see docs/research/CITATION_VERIFICATION.md). "Churchill ... Sound Loop Summarization, PLDI 2019" and "DeFreez, FSE 2018 Path-Based Function Embeddings" also conflated; both candidate real papers are in the bib.  **[Resolved 2026-12-14: citation removed from the project by the lead's decision; nothing relies on it.]**
4. Author-year citations with no DOI/arXiv id were NOT looked up and are not in the bib: PRIOR_ART_MATRIX.md entries [1]-[40] other than those above (Luo/BinDiff, Pewny, Eschweiler, Xu, Kinable, Cadar/KLEE, Godefroid, Nethercote, Luk, Gabel & Su, DECKARD, White, Feng, Godlin & Strichman, Partush & Yahav, code2seq, CodeBERT, GraphCodeBERT, Nilsson & Offutt, Kim, Cioroaica, Jia & Harman, Papadakis/Pitest, Ferrante, Reps, Horwitz, Perez, Tufano, Ducasse, Yamaguchi, Cummins), plus Chen et al. 1998/2018, McKeeman 1998, Xie 2010, Sen 2013, Tan 2017, Walenstein 2007, Xuan 2015, Wen 2018, Zhao 2018, Bayer 2009. These are UNVERIFIED (not checked).
5. Full text of Kessel & Atkinson remains unread (closed access); novelty distinction still needs a human check.

## Close-out (2026-12-14)
See `reports/readiness/CITATIONS_CLOSEOUT.md` for details. Summary of changes to the items above:
- Item 1 (Sumner ICST 2011): still not found as cited. Nearest real record Sumner, Bao, Zhang, ISSTA 2011 (10.1145/2001420.2001458) read in full; it does not match the repo's description. Intent remains a human decision. The two 'nearest' records listed in item 1 (10.1109/tse.2011.70 = Sumner, Zheng, Weeratunge, Zhang, TSE 2012; 10.1109/icse.2013.6606573) are different papers.
- Item 2 (Bayer TTAnalyze): the NDSS 2009 paper is `bayer2009cluster` (verified from the PDF, no DOI). TTAnalyze is a separate EICAR 2006 tool paper (ref [14], p17 of the NDSS PDF); its fields are unverified and held in `references_unverified.bib`.
- Item 3 (Buch and Trivedi): UNRESOLVED; two candidates named in `references_unverified.bib`.  **[Resolved 2026-12-14: citation removed from the project by the lead's decision; nothing relies on it.]**
- Piech: authors and ICML 2015 venue now verified from the PDF title page.
- Item 5 (Kessel and Atkinson full text): still unread; no local copy found; see `HUMAN_ACTIONS_CLOSEOUT.md`.
- `references.bib` rebuilt: 61 verified entries; unverified ones moved to `reports/readiness/references_unverified.bib`; `just2014defects4j` now points to the Defects4J tool paper.
