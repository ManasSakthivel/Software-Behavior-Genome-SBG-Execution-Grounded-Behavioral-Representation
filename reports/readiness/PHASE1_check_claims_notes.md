# Phase 1: check_claims.py notes

Files: `scripts/check_claims.py`, `scripts/claims_allowlist.txt`, `tests/test_check_claims.py`,
`tests/test_forbidden_claims.py`, fixtures `tests/fixtures/check_claims/`, C11 in
`experiments/final/consistency_check.py` (now 11 checks), CI job `claims-traceability` (py 3.9 and 3.13).

## Design decisions
- Number universe = `value`, `ci` and the integers in `dataset` of each claim. Comparison is at the printed
  precision (round-half-up), sign-sensitive. A printed `[a, b]` must match one claim's `ci` as a pair.
  Percentages match `x*100` or `x`. Integers are checked only next to a metric word (pairs, programs, bugs, tests, sets...).
- Skipped for numbers: inline code, fenced code, URLs/link targets, `archive/` and `_baseline/` dirs, the
  FORBIDDEN-LIST fence, and "Withdrawn claims" blocks containing the word "withdrawn".
- Forbidden phrases: built-in regexes plus every `forbidden[].text` as a literal. A negation earlier in the sentence
  ("does not show equivalence") exempts all but the novelty words.
- Source check: sha256, then value at `json_path` (dotted keys such as `recall.0.8` supported), tolerance 1e-9.
  A `ci` is verified only if `ci_json_path` exists or the node holds `ci`/`ci_lo,ci_hi`; otherwise a warning.
- Limitation: 2-decimal prints can match a different claim by coincidence (README "0.45" is traced to A14a = 0.447).
- NOT_REPRODUCED-only matches are reported as a count, not a failure.

## Unresolved at time of writing (77 failures; nothing was loosened)
Registry (5): A14a-e `value` is rounded to 6 dp but the source holds full precision (e.g. 0.447022 vs 0.44702194...).
Fix in build_claims.py (store full precision) .

README.md numbers not traceable: 0.500 (l.33, edit size in matched row), 0.117 (l.43, raw p), 0.090 (l.47, Holm p),
0.9552 (l.50, RF value stated as not reported), 17 (l.58), 26 and 41 (l.59).
Fix options: add claims for p-values / counts, or drop the numbers.

CLAIMS.md not traceable (27): 0.9552 (l.39, 82), 0.4562 (52, 92), 42 (60, 61, 66, 69), 0.005 (62, 63), 0.500 (64),
0.809 (67, 82), 0.117 (68), 0.030 and 0.090 (73), 17 (74), 26 and 41 (75), 0.0014 and 0.914 (82), 18 (86),
[0.5780, 0.6450] (88), 34 and 47 (90), 280 (96). Mostly p-values and counts in the notes section.
The "Forbidden claims" section (l.98-117) is not fenced: 25 forbidden-phrase hits until it is wrapped in
`<!-- FORBIDDEN-LIST-BEGIN -->` / `<!-- FORBIDDEN-LIST-END -->`. Line 117 ("Also prohibited wording") sits inside it.

paper/final_empirical_readiness_2026-11-05/FINAL_SPRINT_COMPLETION_STATUS.md: 8 numbers (256, 14955, 79, 0.797088,
0.4085, 12, 0.968) and a COBOL mention (l.44). Decide whether this status log is in scope or should move to an archive dir.

Allow-list (2 entries): `3.13` near CPython; `80` near recall.
