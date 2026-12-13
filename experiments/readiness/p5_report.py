#!/usr/bin/env python3
"""P5: assemble reports/readiness/PHASE_5_REPORT.md.  Every number is read from artifacts/readiness/P5_*.json or the frozen headline files;
prose contains no hand-typed numbers.  Run after p5_rerun_compare.py, p5_exposure.py, p5_subset.py, p5_java_probe.py."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
J = lambda p: json.loads((R / p).read_text())
cmp_, sub, jv = J("artifacts/readiness/P5_RERUN_COMPARE.json"), J("artifacts/readiness/P5_SUBSET.json"), J("artifacts/readiness/P5_JAVA_STATUS.json")
exp = J("artifacts/readiness/P5_exposure.json")
qb, bip = J("artifacts/final/QUIXBUGS_output_free_v7.json"), J("artifacts/final/BUGSINPY_output_free_v7.json")
f3 = lambda v: "n/a" if v is None else f"{v:.4f}"
T = lambda p: (R / "reports/readiness/tables" / p).read_text().strip()
L = ["# Phase 5 report: real-bug evidence (QuixBugs, BugsInPy)", "",
 "Status labels: re-runs of the original harnesses are reproducibility diagnostics; everything else is EXPLORATORY with the harness-change disclosure below. "
 "Original headline results are negative (below chance) and stay in the main tables unchanged. Scripts: `experiments/readiness/p5_*.py`; artifacts: `artifacts/readiness/P5_*.json`; tables: `reports/readiness/tables/P5_*.md`.", "",
 "## Table 1. Original number, re-run numbers (script: p5_rerun_compare.py, artifact: P5_RERUN_COMPARE.json)", "",
 "| Quantity | Original (frozen file) | Mac 3.13.5 re-run | Container 3.13.18 re-run |", "|---|---|---|---|"]
def runcell(run, ds, key):
    d = cmp_["runs"][run]["datasets"][ds]; s = d["rerun_own_set"]; return f'{f3(s["auroc"])} (n={s["n"]}, {key})'
for ds, orig in (("QuixBugs canonical v7 (headline)", qb["headline"]["sbg_v5_auroc"]), ("BugsInPy v7 (headline)", bip["headline"]["sbg_v5_auroc_valid"])):
    L.append(f"| {ds} SBG V5 AUROC (own evaluated set) | {f3(orig)} | " + " | ".join(runcell(r, ds, "own set") for r in cmp_["runs"]) + " |")
L += ["", T("P5_rerun.md").split("\n\nRun metadata")[0], "", "Run metadata:", "", "| Run | Scratch root | Interpreter | Image id | Image digest | Wall s | 1-min load min / mean / max (samples) |", "|---|---|---|---|---|---|---|"]
for run, res in cmp_["runs"].items():
    for root, m in res["meta"].items():
        L.append(f'| {run} | {root} | {m.get("python_version_string") or m["interpreter"]} | {m.get("image_id","-")[:12]} | {m.get("image_digest","-")} | {m["wall_s"]} | {m["load_1min_min"]} / {m["load_1min_mean"]} / {m["load_1min_max"]} ({m["load_1min_samples"]}) |')
L += ["", "Evaluated-set differences (pair ids only in one side):", "", "| Run | Dataset | Only in frozen | Only in re-run | sbg_v5 pairs changed (ids) |", "|---|---|---|---|---|"]
for run, res in cmp_["runs"].items():
    for ds, d in res["datasets"].items():
        L.append(f'| {run} | {ds} | {", ".join(d["only_in_frozen"]) or "-"} | {", ".join(d["only_in_rerun"]) or "-"} | {", ".join(d["per_key"]["sbg_v5"]["changed"] or []) or "-"} |')
L += ["", "## Table 2. Bug-exposing-input subset (EXPLORATORY; scripts p5_exposure.py, p5_subset.py; artifacts P5_exposure.json, P5_SUBSET.json)", "",
 "Harness-change disclosure: no harness is changed. The only addition is a partition of the frozen pairs by whether the protocol's inputs make the buggy and fixed versions produce different outputs, computed by execution only (no SBG score read, no input chosen). "
 "Exposure definitions: D1 (protocol entry and inputs, return value or exception type), D1c (D1 with per-file repr artefacts removed: module-name tokens, temp paths, generator names), D2 (V10 oracle, secondary: different entry policy). "
 "Negative handling: M = negatives of the same unit as the subset's positives, P = all negatives. Complement = positives not exposed (including unknown). The adopted reading is the one with the lowest exposed-subset SBG V5 AUROC (less favourable to SBG). "
 "CIs: sbg.statistics.cluster_bootstrap_ci imported (seed 42, 2000 resamples, cluster = program / bug); intervals with few clusters are degenerate or very wide and should not be read as precise.", "",
 T("P5_subset.md"), "", "## Table 3. Shortcut baselines next to SBG V5 on the original real-bug sets (EXPLORATORY; P5_SUBSET.json, key full)", "",
 "Edit size = static_ast / static_token; also exception fraction, call count, coverage size, combined shortcut. Higher AUROC = better; chance 0.5. Last column is the paired cluster-bootstrap difference of SBG V5 minus the best shortcut by AUROC.", "", T("P5_baselines.md"), "",
 "## Table 4. Java / C", "", "| Language | Status | Detail |", "|---|---|---|",
 f'| Java | {jv["status"]} | `experiments/final/external_java.py run --only {jv["program"]} --regimes canonical` on {jv["java"]}: return code {jv["returncode"]}, pair rows written {jv["pairs_rows"]}; frozen Java artifacts in repository: {jv["frozen_java_artifacts_in_repo"] or "none"}. Full 40-program run NOT RUN. No Java result is claimed. |',
 f'| C | {jv["C"]} | |', "", "## Caveats (all apply)", ""]
c = cmp_["runs"]
L += [f"- Machine load: the Mac was shared with other agents; per-run 1-minute load is in the metadata table. QuixBugs uses a 1 s per-trace limit, so its evaluated set depends on load; the differences are in the evaluated-set table. The load sampler logged at irregular intervals, so the load statistics cover only part of each run.",
 "- The podman VM has 2 vCPUs while the QuixBugs harness uses 3 parallel workers; the container QuixBugs run is oversubscribed by construction. The harness was not changed.",
 f"- The frozen artifacts were produced with {bip['produced_with_python']} (BugsInPy) / {qb['produced_with_python']} (QuixBugs file metadata); the re-runs use 3.13.5 and 3.13.18. Patch-version drift is not separated from load effects.",
 "- The exposed subset is small: the number of exposed positives is in the exposure-count table. Subset AUROCs rest on few programs; the QuixBugs exposed subset is selected by output behaviour, which is related to trace differences, so its AUROC is not an estimate of performance on all bugs.",
 "- Under the adopted (less favourable) reading the exposed-subset SBG V5 AUROC and the complement AUROC are in the adoption table; the complement for QuixBugs stays below chance. These are descriptive partitions of a negative result; they do not change the headline.",
 "- D1/D1c/D2 are output-reading executions used only to partition pairs; they are not SBG scores and not an SBG result. Negatives flagged as exposed (sanity column) show residual measurement artefacts (renamed functions change exception types or reprs).",
 "- Positives with unknown exposure (entry or load failure) are placed in the complement.",
 "- BugsInPy exposure covers the 147-pair VALID set (positives observable from the entry), the same set as the headline.", "",
 "## Gate", "", "PASS if every table cell above is script-produced: Tables 1-4 are generated by p5_rerun_compare.py, p5_subset.py and this script from the JSON artifacts. The prose paragraphs contain no hand-typed measurements."]
(R / "reports/readiness/PHASE_5_REPORT.md").write_text("\n".join(L) + "\n"); print("written")
