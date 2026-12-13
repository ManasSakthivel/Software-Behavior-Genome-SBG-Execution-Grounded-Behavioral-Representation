# Phase 1 report: Gate 1 = PASS (Gate 0 has since closed as PASS WITH DISCLOSED DEVIATION)

Date: 2026-12-12. Commit: see git log (branch ieee-access-readiness).

## Artifacts
- claims.yaml (59 claims, plus the forbidden list B1-B12), CLAIMS.md (generated from it), experiments/readiness/build_claims.py (regenerates both)
- scripts/check_claims.py (+ scripts/claims_allowlist.txt, 2 entries), wired as consistency check C11 and a CI job (.github/workflows/ci.yml)
- tests/test_check_claims.py, tests/test_forbidden_claims.py
- reports/readiness/PHASE1_ledger_notes.md, PHASE1_check_claims_notes.md, PAIR112_PROVENANCE.md

## Gate 1 conditions
- check_claims.py exits 0: YES (re-run by the lead's session after the fix agent finished)
- 100% of numeric claims in README and CLAIMS.md traceable: YES. PENDING_GATE0 entries count as traceable and are listed below.
- Forbidden-claims list enforced by a test: YES (40 tests pass, CPython 3.9; pytest not installed under 3.13 locally)
- consistency_check.py: 11/11. Frozen hashes: 18/18 unchanged.

## Counts
Status: {'FROZEN': 20, 'NEGATIVE': 20, 'EXPLORATORY': 15, 'QUALITATIVE': 1, 'NOT_FOUND': 2, 'FROZEN-CODE-LIMITATION': 1}
Reproduction status: {'AUDIT_REDERIVED': 10, 'NOT_REPRODUCED': 38, 'PENDING_GATE0': 11}

## PENDING_GATE0 (depend on the published-protocol / v6-v8 reproduction)
A6, A6b, A13a, A13b, A13c, A13d, A13e, Q1, BP1, V8, L1

## NOT_FOUND (no artifact backs the number; excluded from any claim)
R1, R2: the random-forest 0.9552 on V10 exists only as a hand-typed literal in reports/external_validation/generate_updated_manifest_and_matrix.py, and that row's H4 values disagree with the frozen V10 JSON. It must be produced by a script in Phase 2.1 before use.

## Hand-typed provenance (must be regenerated before any paper use)
S1, S2, S3 (SeqCoBench 0.612 vs token-bag 0.824, BugsInPy formatting shortcut 0.915) come only from a CSV whose values are hand-typed in a generator script. They are EXPLORATORY with a provenance note. One column is named auroc_rf_conv_exec_edit while its verdict text says token bag, so the baseline identity is ambiguous.

## Caveats (warnings, not failures)
- About 30 claims have a CI the checker cannot verify (no ci_json_path).
- About 68 number occurrences trace only to NOT_REPRODUCED claims.
- A 2-decimal number can match an unrelated claim by coincidence.
- The matrix text says 92% but V10_POSTHOC_SUPPLEMENT.json gives 91.5%; the ledger uses 91.5%.
- Q2 repaired-harness 0.456 is EXPLORATORY and carries the harness-change disclosure.

## Frozen-code limitation
L1: sbg/v5/temporal_genome_v5.py lines 374-382 are O(U^2 * L^2) pure Python; see PAIR112_PROVENANCE.md (outcome B, unexplained discrepancy).

Phase 2 is NOT started. It needs the lead's confirmation.
