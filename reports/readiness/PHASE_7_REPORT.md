# Phase 7 report: reproducibility package. Gate 7 = PASS WITH DISCLOSED DEVIATION

| Deliverable | File | Status |
|---|---|---|
| Licence and provenance table | `reports/readiness/LICENSES_PROVENANCE.md` | written; 17 assets, several licences UNKNOWN, ansible GPL-3.0 units inside the MIT tree (human action) |
| Statistics appendix | `reports/readiness/STATISTICS_APPENDIX.md` | written, every procedure traced to path:line; line numbers drift if files change |
| Threats to validity | `reports/readiness/THREATS_TO_VALIDITY.md` | 20 threats, each with evidence and mitigation or "not mitigated" (includes same-author V10, inputs-only equivalence, Python only, O(U^2 L^2), aliasing history, chronology, interpreter deviations) |
| REPRODUCE.md | `REPRODUCE.md` (merged from `REPRODUCE_DRAFT.md`), `Containerfile` (new `BASE` build argument; default unchanged) | merged |
| Fresh-clone reproduction test | `reports/readiness/fresh_clone_container_test.log` | PASS: clone of the pushed branch (HEAD e5407e17), arm64 container, CPython 3.13.18: `tests/` 312 passed, 4 skipped (10 min 49 s); `consistency_check.py` 11/11; `check_claims.py` PASS; `check_reproduction.py` passed |
| Unknowns | `reports/readiness/PHASE7_notes.md` | listed |

Deviations:
- The fresh-clone run covers `tests/` only; the independent verifier runs `sbg/ tests/` (Phase 8). The heavy `make reproduce-all` has never completed inside a container; the published-protocol deviation is documented in `PUBLISHED_PROTOCOL_GAP.md`.
- The `BASE` build argument was applied to `Containerfile` but the arm64 build with `--build-arg BASE=...` was not re-run after the edit; the existing `container-build-local` target (which rewrites the `FROM` line) still applies. The committed default base is the s390x digest.
- Docs stale or conflicting with findings: `docs/current/REPRODUCTION.md` ("single core is enough") is superseded by REPRODUCE.md section 3; `docs/current/STATISTICAL_PROTOCOL.md` describes a permutation test while the code computes a bootstrap p-value (recorded in THREATS_TO_VALIDITY.md); `CITATION.cff` points to an archived report.
