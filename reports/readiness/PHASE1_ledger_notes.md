# Phase 1: ledger notes

## What changed
- `experiments/readiness/build_claims.py`: values and CIs are stored at full artifact precision (the 6-decimal rounding is gone, which fixes A14a-e);
  CLAIMS.md display uses round-half-up at 4 dp (this also fixes Q2, 0.45625, which Python formatting had shown as 0.4562);
  the "Forbidden claims" section is wrapped in `<!-- FORBIDDEN-LIST-BEGIN/END -->`.
- New claims read by script from artifacts: A5b (edit size in exact stratification), A13e (real-bug pairs scoring exactly 0, BugsInPy),
  A1h, A3h, A4h, A8h, A11h (Holm p), A8p, A8bp, A11p (raw p), AUD1 and AUD2 (S1_verification check and mismatch counts).
- Prose and notes: p-values, counts and the 17-of-23 figure now reference those claims or are phrased without digits. The random-forest 0.9552 is
  deleted from README and CLAIMS (R1 says no artifact-backed score exists). The hand-typed CSV H4 values are not cited; only the disagreement is stated.
  The hand-typed SeqCoBench CI and the matrix verdict counts were removed from notes. The 280 s runtime is replaced by a pointer to
  `reports/readiness/PAIR112_PROVENANCE.md` (L1 text and note), no allow-list entry added.
- `paper/final_empirical_readiness_2026-11-05/FINAL_SPRINT_COMPLETION_STATUS.md` moved with `git mv` to `archive/paper/final_empirical_readiness_2026-11-05/`,
  `.superseded` sidecar written (`SUPERSEDED_BY: CLAIMS.md`), row appended to `archive/INDEX.md` (below the "Not moved" line; reorder if desired).
- `scripts/check_claims.py`, tests and `scripts/claims_allowlist.txt` untouched.

## Counts (59 claims)
- status: {"FROZEN": 20, "NEGATIVE": 20, "EXPLORATORY": 15, "QUALITATIVE": 1, "NOT_FOUND": 2, "FROZEN-CODE-LIMITATION": 1}
- reproduction_status: {"AUDIT_REDERIVED": 10, "NOT_REPRODUCED": 38, "PENDING_GATE0": 11}

## PENDING_GATE0
A6, A6b, A13a, A13b, A13c, A13d, A13e, Q1, BP1, V8, L1

## NOT_FOUND
R1, R2 (random-forest AUROC and its gap to SBG V5; no computed artifact)

## Verification
- `python3 scripts/check_claims.py`: PASS (exit 0). `pytest tests/test_check_claims.py tests/test_forbidden_claims.py`: 40 passed.
- `experiments/final/consistency_check.py`: 11/11. The 18 hashes in EXPERIMENT_MANIFEST_V4.json `hashes` all match.

## Remaining failures and caveats
- None failing. Warnings remain: CI not verifiable for claims lacking a ci_json_path (about 30); many numbers trace only to NOT_REPRODUCED claims
  (68 occurrences, not a failure). Two-decimal prints can coincide with another claim (e.g. README "0.45" traced to A14a).
- The README table's SC-6 figure is now stated as 73.9% (A12/Z4), not as a count of pairs.
