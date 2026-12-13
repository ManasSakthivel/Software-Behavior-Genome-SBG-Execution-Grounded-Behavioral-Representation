# Close-out verifier report (independent)

Verified commit f326e505 (branch ieee-access-readiness), fresh clone in a scratch directory plus the live tree. Live tree `git status --short` was empty. No git writes; nothing verified was edited. VM identifiers are referred to by fragment number only (fragment 1 host, 2 host label, 3 domain, 4 user, 5 password).

| # | Check | Result |
|---|-------|--------|
| 1 | 18 frozen SHA-256 hashes (live and clone) | PASS (18/18 in both, recomputed from hashes_start.json expected values) |
| 1b | diff pre-readiness-audit..HEAD on frozen set | PASS: 730 files, 729 Added all under benchmark/independent (new directory), 1 Modified = artifacts/final/STANFORD_GATE.json (3 insertions, 3 deletions; allowed, regenerated with lead approval). Zero changes to sbg/, existing benchmark/ files, extraction.py, evaluate_v9.py, evaluate_v10.py, fit_weights.py, other artifacts/final/*.json |
| 2 | check_claims.py exit 0; consistency_check.py exit 0, 11/11; pytest 3 test files | PASS (68 passed, system Python 3.9) |
| 3 | Full suite, arm64 container (image digest sha256:0810388095f4..., PYTHONHASHSEED=0) | PASS: 875 passed, 4 skipped, 0 failed, 727 s |
| 4 | Forbidden-claims grep (5 files) | PASS: no prohibited assertion (see below) |
| 5 | VM fragments and attribution strings | PASS for fragments 1,2,3,5 and all attribution trailers; fragment 4 caveat (below) |
| 6 | Independent set | PASS: artifacts/independent absent (live and clone); benchmark/independent has 0 hits for sbg_v and 0 for auroc; p4_freeze_manifest.py verify prints MANIFEST VERIFIED, exit 0; tag independent-freeze-v2 absent locally and on origin |
| 7 | README mermaid and links | PASS: 4 mermaid blocks, all `flowchart LR/TB`, labels quoted, subgraph/end balanced (5/5 in blocks 3 and 4), no duplicate node definitions, no undefined edge ids; 20 README links and 28 docs/INDEX.md links (and 3 in REPO_MAP.md) all resolve; 0 broken |
| 8 | PHASE_0..8_REPORT.md | PASS: all 9 exist and are non-empty |
| 9 | Podman not Docker | PASS with 1 minor note (below) |
| 10 | CI | Newest run 49123863116 on f326e505: completed, success. All 7 jobs success (scientific integrity, tests py3.13, tests py3.9, fast experiments reproduce py3.13 and py3.9, claims traceability py3.9 and py3.13). Previous run 49123821341 (0b80abd5) was cancelled (superseded); run 49121918270 (42a3908b) success |

## 4. Forbidden-claims hits (README, CLAIMS, docs/INDEX, docs/REPO_MAP, CLAIM_DECISION)
- README.md:63 "Rows other than the first" - ordinary word, not a claim.
- README.md:183 "No claim of priority or uniqueness is made." - quoted prohibition.
- docs/REPO_MAP.md:11 "the first" - ordinary word.
- CLAIMS.md:48 (A16) COBOL provided no evaluation - negative statement, not a result.
- CLAIMS.md:331-344 (B1, B2, B6, B7, B10, B12 and "recovery / ready for submission / validated" line) - the prohibited-claims table, quoted prohibitions.
- CLAIM_DECISION.md:35 (CS-M21 no COBOL evaluation) - negative statement; lines 39-49 (CS-N1, N2, N8, N10, N11) - quoted prohibitions.
- docs/INDEX.md: zero hits.

## 5. Counts (identifiers searched case-insensitive, fixed strings)
Tracked tree / `git log -p origin/main..HEAD` (27 commits) / commit messages:
- fragment 1: 0 / 0 / 0; fragment 2: 0 / 0 / 0; fragment 3: 0 / 0 / 0; fragment 5: 0 / 0 / 0. Filename hits 0.
- fragment 4 is a 4-letter ordinary dictionary word (no @ or dot); naive substring search gives thousands of hits in the tree and 200 in the log patches, and 0 in commit messages. Not an identifier hit; the `fragment4@` form has 0 hits. Treat as non-informative; no action.
- PR 4 body: 0 for fragments 1,2,3,4,5.
- Co-Authored-By: tree 0, messages 0, log -p 0, PR body 0. Claude-Session: 0/0/0/0. noreply@anthropic: 0/0/0/0.
- "Generated with" (case-insensitive substring): tree 5, log -p 3, messages 0, PR body 1. All are the words "regenerated with" (make_tables.py:358, docs/generated/readme_results.md, FINAL_READINESS_REPORT.md, VERIFIER_REPORT.md, PR body line 31). No attribution line; "Claude Code" and the robot emoji: 0 in tree and PR body. False positive, not a FAIL.

### Other remote refs (origin heads/tags, `git log -S`/`--grep`, read-only)
- Fragment 1, 2, 5: 0 on every ref. Fragment 3 (domain): 2 commits on research/v8-linux-validation only.
- Co-Authored-By/noreply@anthropic commit messages: main and every branch that contains main history carry 3 (pre-existing on main, untouched); extra on feature/sbg-v6-redesign 12, feature/sbg-v7-architecture 13, feature/sbg-v7-p0-reconciliation 18, research/v6-evaluation-correction 1, research/v7b-final-validation 53, research/v8-final-design 54, research/v8-implementation 55, research/v8-linux-validation 61, research/v8-mac-hardening 57; tags v6-holdout-complete 12, v7-design-package-original 13. Claude-Session: 0 everywhere.
- ieee-access-readiness adds none beyond main's 3.

## Notes and recommended actions
1. Not a failure of this branch: main itself holds 3 commits with the attribution trailer, and research/v8-linux-validation holds the domain fragment in 2 commits. Out of scope (main untouched by instruction); the human decides whether to rewrite those refs.
2. docs/research/THREATS_TO_VALIDITY.md:565 suggests "Docker or OCI container" as future work (pre-existing research doc). Optional fix: change to "an OCI container (Podman)". Other docker hits are archived datasets (Bears/BugSwarm), the docker.io registry host in the Makefile, and `/.dockerenv` detection in p4_score_independent.py (container detection only).
3. Tag independent-freeze-v2 correctly does not exist; the lead creates it after this report.
4. Make sure HEAD is still f326e505 when tagging; CI run on that SHA is green.
