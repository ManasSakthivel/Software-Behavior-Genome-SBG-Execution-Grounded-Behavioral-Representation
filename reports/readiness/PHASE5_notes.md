# Phase 5 working notes (no results here; see PHASE_5_REPORT.md)
Run order: Mac 3.13.5 QuixBugs then BugsInPy; then container (localhost/sbg-repro:local) QuixBugs then BugsInPy; then exposure; then Java smoke test. All from scratch copies of HEAD (git archive) under the session scratchpad; PYTHONHASHSEED=0.
Long wall times are dominated by non-terminating buggy programs hitting harness limits; the machine was shared with other agents.
Pipeline for the report: p5_meta.py (per-run META) -> p5_rerun_compare.py -> p5_exposure.py -> p5_subset.py -> p5_java_probe.py -> p5_report.py.
Exposure definition D1c was added after inspecting negatives flagged as exposed by D1 (repr artefacts: module-name tokens, temp paths, generator names); this was decided from execution output only, before the subset statistics were computed.
Scratch outputs (not committed): scratchpad dirs mac_qb, mac_bip, ctr_qb, ctr_bip, p5_java.
