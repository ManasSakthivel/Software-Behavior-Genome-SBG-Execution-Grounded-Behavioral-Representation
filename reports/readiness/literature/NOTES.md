# Phase 6 notes

Page pointers are PDF page indices of the retrieved file (see `SEARCH_PROTOCOL.md`). Quotation marks are used only where the text was copied from the extracted PDF; everything else is paraphrase. Depth is stated per paper; "partial" means the abstract and the named pages only. No novelty or priority claim is made anywhere here.

## A. Per-paper notes

### Topic 1: equivalence benchmarks
- **EquiBench (Wei et al. 2025, arXiv 2502.12466v3).** 2400 pairs, six categories of 400 each, four languages (p1, p6 Table 1). Labels from a compiler DCE pass, CUDA scheduling, the STOKE superoptimiser with test-based inequivalence, and online-judge submissions (p2, p5-6). p7 "Difficulty by Syntactic Similarity": using Moss, models predict "inequivalent" for low-similarity pairs and "equivalent" for high-similarity pairs; accuracy on equivalent pairs rises and on inequivalent pairs falls with similarity (alpha 0.05). p9 Limitations: automated pipelines and mislabelled online-judge verdicts can leave label noise. p2 describes SeqCoBench as relying on statement-level syntactic changes (the authors' characterisation).
- **SeqCoBench (Maveli, Vergari, Cohen 2024, arXiv 2408.11081v2).** Over 20 semantic-preserving and semantic-altering transformations on MBPP Python functions (p1, p5). Finds a minimal performance gap between LLMs and classical match-based metrics (p1). Uses average precision, noting AUC-ROC can look high on imbalanced data (p6). Limitation p9: Python only; closed-source models not evaluated. Table 1 sizes not read.
- **Krinke and Ragkhitwetsagul (2025, arXiv 2505.04311v2).** Estimates 93.9% of tagged-tagged WT3/T4 BigCloneBench pairs are not functionally similar under their operational definition (CI 91.5%-96.2%); 128 of 179 reviewed papers estimated affected (p1). Only the abstract was read. The abstract states the study does not assess BigCloneBench for syntactic clone types.

### Topic 2: dynamic and trace-based representations
- **TRACED (Ding et al., ICSE 2024; arXiv 2306.07487).** Pre-trains on source, inputs and traces of quantised variable values (p1, p4); traces are not model input at fine-tuning time (p5). C only (p10 threats). Internal-validity threat p10: only valid inputs traced, so error-throwing behaviour may be under-represented.
- **CodeExecutor (Liu et al. 2023, arXiv 2305.05383).** Predicts line order and intermediate states of Python traces (p1); compared with Codex on output and trace accuracy (p6 Table 3); zero-shot code-to-code search MAP (p8 Table 5). Limitations p9 not examined in detail.
- **Wang, Singh, Su (arXiv 1711.07163).** Program embeddings from sequences of live-variable value tuples; error-type classification on student submissions from a C# edX course and CodeHunt (p3, p7 Table 2); syntax-based baselines reach under 27% in one setting versus over 92% (p8). Language is C#, not Python.
- **Piech et al. (ICML 2015; arXiv 1505.05969).** Encodes programs as a linear map from a precondition embedding to a postcondition embedding (p1); applied to Hour of Code and Stanford CS1 (p1, p5). I did not find an LSTM over variable-state traces in the pages read (p1-5).
- **Wang and Su blended embeddings (arXiv 1907.02136).** Learns from a mixture of symbolic and concrete traces; compares with GGNN, code2vec, DYPRO, code2seq (p1); COSET about 85K programs, 65,596 after filtering (p12); C# and Python (p11). arXiv text read, not the PLDI version.
- **DeFreez et al. (FSE 2018, arXiv 1802.07779).** Embeddings from random walks over a pushdown-system encoding; goal is function synonyms and error-handling specification mining in the Linux kernel (p1). A static method.
- **SemCoder, CRUXEval, REval, NExT.** Abstract only. SemCoder trains with natural-language "monologue" execution reasoning on the PYX corpus (p1). CRUXEval has 800 Python functions with input/output prediction, pass@1 reported (p1). REval reports average behaviour-reasoning accuracy 44.4% (p1). NExT reports a 26.1% fix-rate gain on Mbpp-R for PaLM 2 (p1). All are LLM-capability studies, not distance measures.
- **Schuler and Dallmeier (2006).** Two pages. Birthmark from sets of API call sequences; evaluated by distinguishing four PNG implementations (p1); a "credibility" evaluation heading exists on p1 but its content was not extracted in detail.
- **Kim et al. (2015).** Argues static similarity is defeated by obfuscation and proposes dynamic API-invocation birthmarks (p1, p3); 50 and 53 app datasets (p5). Metrics not read.
- **Tian et al. (TSE 2018).** Shows dynamic birthmarks (SCSSB, DYKIS, JB) fail on multithreaded programs because scheduling nondeterminism perturbs generation and comparison (p1); TOB framework restores them; metrics precision, recall, F-measure, credibility, resilience (p13-14).
- **Bayer et al. (NDSS 2009).** Execution traces are generalised into behavioural profiles of OS objects, operations and dependences, because raw system-call traces vary (p3, p9); Jaccard-based similarity with LSH; quality measured by precision and recall against a reference clustering (p11); more than 75,000 samples (p1, p4). The paper cites TTAnalyze (printed in ref 14 as EICAR 2006; corrected 2026-12-14, earlier text said DIMVA 2006) as a different earlier work (ref 14, p17).
- **Forrest et al. (1996).** Normal behaviour as a database of short system-call sequences in a sliding window (p2); sendmail experiments (p3); one setting gives a 22% miss rate (p3).
- **Hoffman, Eugster, Jagannathan (PLDI 2009).** Semantic differencing of Java traces from different versions to explain regressions (p1); benchmark table incl. Daikon (p10 Table 1) with diffs, regressions, false positives and speedup.

### Topic 3: behaviour change, differential and mutation
- **Danglot et al. (EMSE 2020; arXiv 1902.08482v3).** DCI amplifies existing tests for a commit; 60 curated commits from 6 Java projects out of 1576 analysed (p2); detects change in 25 of 60 (p16); 15.29% of commits meet its applicability condition (p2); AAMPL-only variant 9 of 60 (p15, p18).
- **Kessel and Atkinson, N-version (IEEE Software 2024).** Proposes comparing many generated code versions and tests on the LASSO platform (p1); sequence sheets define tests (p3). Reference list includes a differential-testing practice paper (ICSE-SEIP 2019, p7), unread. The authors' SCAM 2019 paper could not be obtained.
- **Ojdanic et al. (TOSEM 2023).** Over 10 million mutants, 288 commits, 5 projects; 81% of commit-relevant mutants lie outside the changed code (p1). Abstract only.
- **Madeyski et al. (TSE 2014).** Review identifies 17 techniques in 22 articles, in three categories (p1). Abstract only.
- **Schuler and Zeller (STVR 2013).** About 45% of undetected mutants were equivalent in a 140-mutant manual sample, 15 minutes per mutant (p1); compares coverage, return-value frequencies and dynamic invariants between original and mutated runs (p8-9).
- **Just et al. (FSE 2014).** 357 real faults; 73% coupled to mutants, 17% not (p1-2).

### Topic 4: bug benchmarks
- **Defects4J (ISSTA 2014).** 357 real bugs from 5 programs (p1). The 395-bug figure used in the repo is a later release (Sobreira et al., p1).
- **BugsInPy (FSE 2020, arXiv 2401.15481).** 493 bugs, 17 Python programs (p1).
- **QuixBugs (SPLASH Companion 2017).** 40 programs in Python and Java, one-line bugs (p1).
- **Ye et al. (JSS 2021).** 10 repair tools on QuixBugs; 53.3% of 338 plausible patches overfitting (p1); states repeated use of the same benchmarks threatens external validity (p1).
- **Sobreira et al. (SANER 2018).** Median Defects4J patch is four lines; 92% change one file (p1). Relevant to the edit-size shortcut.
- **Martinez et al. (EMSE 2016).** Patches for 47 of 224 bugs, 9 judged correct after manual review of 84 (p3).
- **Xia et al. (ICSE 2023).** Applies 9 language models to 5 repair datasets incl. QuixBugs and Defects4J (p1, p6). Training-data overlap was not found in the passages read.

### Topic 5: evaluation methodology
- **Cameron, Gelbach, Miller (2008; working-paper version).** Abstract: with few (5-30) clusters, standard asymptotic cluster-robust tests can over-reject considerably; wild cluster bootstrap performs better than pairs cluster bootstrap in practice (p1). Context is regression coefficient tests.
- **Cameron and Miller (2015).** Pairs cluster bootstrap (p11); recommends wild cluster bootstrap with few clusters (p40).
- **Lones (2024).** Section 5.4 explains the multiplicity effect (p4, p22): 20 pairwise tests at 95% make one false positive likely. Holm is not named in the passages read.
- **Geirhos et al. (2020).** Defines shortcuts as decision rules that do well on i.i.d. test data and fail under transfer (p7).
- **Kapoor and Narayanan (2022).** 17 fields, 329 papers affected, 8-type leakage taxonomy (p1). Abstract only.
- **Allamanis (2018 preprint).** Reported metrics can be inflated by up to 100% when testing on duplicated corpora (p1).
- **Arp et al. (USENIX Security 2022).** Ten pitfalls (30 papers reviewed, p1) including spurious correlations (P4, p4), inappropriate baseline (P6, p4), inappropriate performance measures (P7, p5).
- **Xu et al. (2024).** Survey framing of benchmark data contamination (p1). Abstract only.
- **Grendar (2025 preprint).** Writes tied AUC as P(X<Y) + 0.5 P(X=Y) and derives a tie-corrected kernel (p5). Single-author preprint; not peer-reviewed as far as read.
- **Byrne (2016).** Retrieved; no tie treatment found. Not relied on.

## B. Statements in the repo that this reading contradicts or cannot support
Numbers refer to entries in `docs/research/PRIOR_ART_MATRIX.md` unless stated.

Contradicted by pages read:
1. **[41] Piech.** The entry gives the representation as an LSTM over variable-state execution traces and the languages as Python/Java. The paper (p1) encodes programs as a linear map from precondition embedding to postcondition embedding, on Hour of Code and CS1 data (p1, p5). I found no LSTM or Python/Java statement in p1-5.
2. **[M2] Wang, Singh, Su.** Entry says language Python. The dataset is a C# edX course plus CodeHunt (p3, p7). The claim that output states are used as a learning signal was not found in the pages read.
3. **[5] Bayer et al.** Entry says system-call n-grams and API sequences, with purity/NMI metrics, and names the paper "TTAnalyze". The paper abstracts system calls into OS objects, operations and dependences (p3, p9), uses Jaccard similarity and locality-sensitive hashing, and reports precision and recall against a reference clustering (p11). Searches for "n-gram", "purity" and "NMI" returned nothing in the extracted text. TTAnalyze is cited as a separate earlier tool (p17). The 75,000 sample count matches (p1).
4. **[28] Defects4J.** Entry says 395 bugs. The ISSTA 2014 paper says 357 (p1); 395 appears in Sobreira et al. (p1) for a later release.
5. **[39] DeFreez.** Entry describes API-misuse detection on Linux and FFmpeg with recall@k and AUC. The paper (p1) is about function synonyms and error-handling specification mining in Linux; I did not find FFmpeg or AUC. Both DeFreez records noted in the entry are real (Crossref); this reading covers only the FSE paper.
6. **references.bib key `just2014defects4j`.** Its DOI 10.1145/2635868.2635929 is the mutants paper ("Are mutants a valid substitute..."); the Defects4J tool paper (10.1145/2610384.2628055) is not in references.bib.

Cannot be supported by this search:
7. **[42] Sumner et al., ICST 2011.** No such record found (Crossref title query; nearest: Sumner, Bao, Zhang, ISSTA 2011 "Selecting peers for execution comparison"). The entry's description (lossless traces, six C programs, LLVM instrumentation) is unverified, as is its claim about what SBG "trades".
8. **Internal citation mismatches visible without reading the target papers:** [12] is titled "Scalable Code Clone Detection" but cites "A Study of the Uniqueness of Source Code"; [21] header is code2seq but the citation is CodeBERT; [24] and [25] each give a title and then "(see also)" a different paper; [33] and [17] already carry correction notices. These entries were not read here and should be treated as unverified.
9. **"Language scope: multi-language / cross-language" in the SBG-delta fields** ([1], [9], [34] and others) and CG-2 conflict with README ("The tracer is Python-only") and with the forbidden-claims list.
10. **CG-1 to CG-7 ("no prior work", "genuine research opportunities") and the "Why SBG is still novel" paragraphs under [41] and [42].** A bounded one-agent search cannot establish absence. Related items read here that differ from SBG in stated ways: version-pair trace differencing for regression explanation (Hoffman et al., p1), dynamic similarity from API-call/system-call sequences (Schuler and Dallmeier; Kim et al.; Tian et al.; Forrest et al.), trace abstraction into behavioural profiles (Bayer et al., p3), and output-assertion commit-change detection (Danglot et al., p1). Recommend replacing these paragraphs with neutral "differs in X from Y" statements.
11. **Cluster-bootstrap adequacy with few clusters.** README reports cluster-bootstrap CIs over 19 programs (V10) and 11 programs (V9c-val). Cameron et al. (p1) report over-rejection of standard cluster-robust tests with 5-30 clusters and prefer a wild cluster bootstrap; this concerns regression coefficients, so coverage of the percentile cluster bootstrap for AUROC is neither shown nor refuted by these papers. A Monte Carlo coverage check on SBG data would be needed to support nominal coverage; I did not run one.
12. **Holm correction.** The primary Holm (1979) paper could not be read. Lones (p22) supports the need for multiplicity correction generally but does not name Holm in the passages read.
13. **AUROC ties.** README results involve many exactly-zero scores (e.g. 73.9% of value-only pairs). Grendar (p5) gives the half-credit tie convention; whether the repo's AUROC code uses average ranks was not checked in this phase.

Consistent with README (no conflict found): README defines labels as equivalence on protocol inputs only; EquiBench defines equivalence as identical outputs for all inputs and treats the general problem as undecidable (p1), and SeqCoBench frames equivalence as identical outputs for the same inputs (p1), so the narrower README definition is a deliberate restriction, not a contradiction.

## C. Close-out additions (2026-12-14)
Full-text reads completed in the close-out (every body page read, reference lists skipped): Sumner, Bao, Zhang ISSTA 2011 (11 pages); Piech et al. ICML 2015 (pp. 1-9); Wang, Singh, Su (ICLR 2018 version, arXiv 1711.07163v4, pp. 1-10); Kessel and Atkinson, N-Version Assessment (IEEE Software 2024, arXiv 2409.14071v2, pp. 1-6). Extra checks: DeFreez FSE 2018 (11-page PDF; abstract, Sec. 3.1, Sec. 4-5 read; whole-text search finds no 'FFmpeg', 'AUC', 'ROC' or 'misuse'); Bayer NDSS 2009 and Defects4J ISSTA 2014 whole-text keyword searches ('n-gram', 'purity', 'NMI' absent; 357 present, 395 absent).
Additional contradictions found by these reads, beyond B1 to B6:
- B1 extension. Piech: the model is a nonparametric matrix model plus a recursive NN over the AST, not an LSTM (p3-5); the programs have no user-defined variables (p1, p5), so the matrix claim that the method fails on renames because of variable names is unsupported; feedback means instructor annotations (p4), not outputs; the Code.org dataset is stated to be available at code.org/research (p6).
- B2 extension. Wang, Singh, Su: the encoders are GRUs (p6, p8); the language is C# (p2-3, p7); the metric is error-pattern accuracy (Table 3, p8); the PDF header gives the venue as ICLR 2018 (p1).
- B3 correction. The Phase 6 note that TTAnalyze was published at DIMVA 2006 was wrong: ref [14] of the NDSS paper prints "15th ... (EICAR 2006) Annual Conference, April 2006" (p17 of the extracted text).
- B5 extension. DeFreez FSE 2018: evaluation is precision/recall/F-score of clusters against a hand-built gold standard of 9,600 relations over 683 functions (F 0.77, precision 87%, recall 71%) plus precision of mined specifications (Sec. 4-5).
- B7 resolved to a statement of fact: ISSTA 2011 "Selecting peers for execution comparison" does not match entry [42] (20 bugs in tar/make/grep, peer selection for debugging, graded 0-100 similarity). The listed co-authors Zheng and Bhansali: Crossref 10.1109/tse.2011.70 (IEEE TSE 2012, "Precise Calling Context Encoding") lists Sumner, Zheng, Weeratunge, Zhang; 'Bhansali' appears on no Sumner record found.
- Kessel and Atkinson IEEE Software 2024 is a position/vision paper: it proposes a platform (LASSO) and "differential GAI" services and reports no experiment; it describes test-based and cluster-based voting over outputs (p6). The one empirical figure it mentions (about 4 minutes average response time for 1,000 modules, p3) is attributed to a cited experiment (ref 13), not measured there.
