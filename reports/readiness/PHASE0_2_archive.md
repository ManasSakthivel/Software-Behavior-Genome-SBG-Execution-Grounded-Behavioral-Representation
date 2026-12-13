# Phase 0.2: archive of superseded material

Moved with `git mv` (no commit), contents unmodified, nothing deleted. Layout: `archive/<original path>`, each with a sibling `<name>.superseded` (`SUPERSEDED_BY: CLAIMS.md`). Full list with reasons: `archive/INDEX.md`. 19 items moved:

- 13 agent workspaces: `paper/empirical_sprint_2026-11-04/agent_{1,2,4,5,6,7}`, `paper/final_empirical_readiness_2026-11-05/agent_{1..6}` (the only `*_ws`, `agent_5/_ws`, travels inside agent_5)
- `FINAL_STANFORD_READINESS_REPORT.md`
- `artifacts/paper_evidence/RESEARCH_STATUS.md`, `RESEARCH_STATUS_V3.md`, `RESEARCH_STATUS_V4.md`
- `reports/external_validation/SBG_UPDATED_EXTERNAL_VALIDATION_REPORT.md` (Nov 16; the "READY FOR SUBMISSION" verdict is a LaTeX string `READY\ FOR\ SUBMISSION`, so the plain grep only hit other docs)
- `reports/external_validation/SBG_FIVE_DATASET_VALIDATION_REPORT.md` (Nov 20) and `SBG_EXTERNAL_RESULTS_MATRIX.csv` (its matrix; the report's matrix is inline)

Kept in place: all other CSVs in reports/external_validation (incl. SBG_UPDATED_EXTERNAL_RESULTS_MATRIX.csv and per-dataset results); `docs/archive/superseded/FINAL_SCIENTIFIC_STATUS_V3/V4.md` (already archived); `paper/*/_baseline`, `FINAL_SPRINT_COMPLETION_STATUS.md`.
Skipped for protection: none (no moved file is in the manifest hashes, artifacts/final, sbg/, benchmark/, or the named scripts).

## Hash check
18 SHA-256 hashes of EXPERIMENT_MANIFEST_V4.json "hashes" re-verified at original paths: 18 checked, 0 mismatches.

## Broken references (not fixed)
Functional:
- `experiments/final/stanford_gate.py:31` reads `REPO_ROOT/FINAL_STANFORD_READINESS_REPORT.md` -> `make gate` and the gate recompute in `experiments/final/consistency_check.py:418` (compares to artifacts/final/STANFORD_GATE.json, frozen) will break or change verdict.
- `experiments/final/verify_trace_v3.py:16` and `verify_trace_v4.py:6` read `artifacts/paper_evidence/RESEARCH_STATUS_V3/V4.md` -> `tests/test_v10_independent.py:79` (runs verify_trace_v4) will fail.
- `reports/external_validation/generate_manifest_and_matrix.py` writes SBG_EXTERNAL_RESULTS_MATRIX.csv (regenerates it only if run).
Documentation links only: STATUS.md, README.md (other agent), CITATION.cff, docs/VERSION_MAP.md, artifacts/paper_evidence/{REPRODUCIBILITY,PHASE7_ACCEPTANCE,FINAL_STATISTICAL_AUDIT,DATA_VALIDATION,FINAL_REPRODUCIBILITY_AUDIT,MANUSCRIPT_CLAIMS_CHECKLIST,REAL_BUG_GENERALISATION_AUDIT}.md, artifacts/final/STANFORD_GATE.json (frozen text), reports/sprint2/*, reports/remediation/23_BLOCKER_CLOSURE_REGISTER.md, paper/*/FINAL_SPRINT_COMPLETION_STATUS.md and _baseline lists.
Suggested resolution: point stanford_gate.py/verify_trace_v3/v4 at archive/ paths (non-frozen scripts), or restore those 3-4 files if tests must stay green.
