#!/usr/bin/env python3
"""Phase 4 DESIGN diagnostics for the independent set (no predictor is scored; no AUROC / rank statistic is computed).

(1) Distribution OVERLAP of canonical edit size between label classes and by transformation (the V8 defect: classes separable by size).
    Edit size = experiments/final/edit_size_analysis._edit_size (canonical AST-unparse diff lines); normalised = edit / canonical base lines.
    Only aggregates are written (quantiles, class histograms, histogram-overlap coefficient). Per-pair values are NOT stored anywhere:
    a per-pair edit size is a predictor score and must not be written under benchmark/independent or artifacts/independent.
    Flag rule (fixed before looking): a stratum is flagged SIZE-SEPARABLE if the histogram overlap coefficient of the two classes
    (normalised-size bins below) is < 0.50, or if the inter-quartile ranges of the two classes are disjoint.
(2) Informational novelty: max token-Jaccard of each base program against the repository's existing corpus (benchmark/corpus/*), computed
    with the frozen tokenizer of benchmark/scripts/validate_fresh_program.py.  Not used for selection.

Writes artifacts/readiness/P4_EDIT_SIZE_OVERLAP.json, artifacts/readiness/P4_NOVELTY_INFO.json, reports/readiness/tables/P4_edit_size_overlap.md
"""
from __future__ import annotations

import ast
import collections
import json
import pathlib
import statistics
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "experiments" / "final"))
from edit_size_analysis import _edit_size, EDIT_BINS, _bin_idx                    # noqa: E402
from benchmark.scripts.validate_fresh_program import _tokenize, _jaccard           # noqa: E402

IND = REPO / "benchmark" / "independent"
NB_EDGES = [0.0, 0.02, 0.05, 0.10, 0.20, 0.30, 0.50, 1.0, 2.0, 1e9]


def q(vals, p):
    v = sorted(vals)
    return v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))]


def summ(vals):
    if not vals:
        return {"n": 0}
    return {"n": len(vals), "min": round(min(vals), 4), "q25": round(q(vals, .25), 4), "median": round(q(vals, .5), 4), "q75": round(q(vals, .75), 4), "max": round(max(vals), 4)}


def hist(vals, edges):
    h = [0] * (len(edges) - 1)
    for v in vals:
        for i in range(len(edges) - 1):
            if edges[i] <= v < edges[i + 1]:
                h[i] += 1
                break
    return h


def overlap(a, b, edges):
    """Histogram overlap coefficient sum_i min(p_i, q_i) on normalised class histograms."""
    if not a or not b:
        return None
    ha, hb = hist(a, edges), hist(b, edges)
    return round(sum(min(x / len(a), y / len(b)) for x, y in zip(ha, hb)), 4)


def main():
    pairs = [json.loads(l) for l in (IND / "pairs.jsonl").read_text().splitlines() if l.strip()]
    base_lines, rows = {}, []
    for p in pairs:
        bp = p["base_path"]
        if bp not in base_lines:
            base_lines[bp] = len(ast.unparse(ast.parse((REPO / bp).read_text())).splitlines())
        raw = _edit_size(bp, p["variant_path"])
        rows.append({"pair_id": p["pair_id"], "stratum": p["stratum"], "label": p["semantic_relation"], "type": p["transformation_type"],
                     "raw": raw, "norm": raw / base_lines[bp], "matched": p.get("matched_pair_id")})
    out = {"artifact": "P4_EDIT_SIZE_OVERLAP", "status": "DESIGN DIAGNOSTIC (no predictor evaluated; no AUROC or rank statistic computed; per-pair values not stored)",
           "norm_bin_edges": NB_EDGES, "raw_bins": EDIT_BINS, "flag_rule": "SIZE-SEPARABLE if overlap coefficient < 0.50 or class IQRs disjoint", "strata": {}}
    lines = ["# P4 edit-size overlap (design diagnostic; no predictor score or AUROC)\n",
             "Script experiments/readiness/p4_edit_size_overlap.py, artifact artifacts/readiness/P4_EDIT_SIZE_OVERLAP.json.\n"]
    for stratum in ("S1", "S2", "ALL"):
        sub = [r for r in rows if stratum == "ALL" or r["stratum"] == stratum]
        ch = [r for r in sub if r["label"] == "CHANGED"]
        eq = [r for r in sub if r["label"] == "EQUIVALENT"]
        blk = {"n_changed": len(ch), "n_equivalent": len(eq)}
        for key, nm, edges in (("norm", "normalised", NB_EDGES), ("raw", "raw_lines", [0, 3, 6, 11, 21, 41, 1e9])):
            a, b = [r[key] for r in ch], [r[key] for r in eq]
            ov = overlap(a, b, edges)
            iqr_disjoint = bool(a and b and (q(a, .25) > q(b, .75) or q(b, .25) > q(a, .75)))
            blk[nm] = {"CHANGED": summ(a), "EQUIVALENT": summ(b), "histogram_edges": edges, "hist_CHANGED": hist(a, edges), "hist_EQUIVALENT": hist(b, edges),
                       "overlap_coefficient": ov, "iqr_disjoint": iqr_disjoint,
                       "flag_size_separable": bool((ov is not None and ov < 0.5) or iqr_disjoint)}
        by_t = collections.defaultdict(list)
        for r in sub:
            by_t[(r["label"], r["type"])].append(r["norm"])
        blk["by_transformation_normalised"] = {f"{k[0][:2]}:{k[1]}": summ(v) for k, v in sorted(by_t.items())}
        if stratum == "S1":
            byid = {r["pair_id"]: r for r in rows}
            d = [byid[r["pair_id"]]["raw"] - byid[r["matched"]]["raw"] for r in ch if r["matched"] in byid]
            blk["matched_set_raw_edit_difference_CHANGED_minus_EQUIVALENT"] = {**summ(d), "n_zero": sum(1 for x in d if x == 0)}
        out["strata"][stratum] = blk
        n = blk["normalised"]
        lines.append(f"\n## {stratum}: CHANGED n={len(ch)}, EQUIVALENT n={len(eq)}\n")
        lines.append("| quantity | CHANGED (min/q25/med/q75/max) | EQUIVALENT (min/q25/med/q75/max) | overlap coeff | IQR disjoint | FLAG separable |\n|---|---|---|---|---|---|")
        for nm in ("normalised", "raw_lines"):
            b = blk[nm]
            f = lambda s: "/".join(str(s.get(k)) for k in ("min", "q25", "median", "q75", "max"))        # noqa: E731
            lines.append(f"| {nm} | {f(b['CHANGED'])} | {f(b['EQUIVALENT'])} | {b['overlap_coefficient']} | {b['iqr_disjoint']} | {b['flag_size_separable']} |")
        lines.append("\n| class:type | n | median normalised edit | q25 | q75 |\n|---|---|---|---|---|")
        for k, v in blk["by_transformation_normalised"].items():
            lines.append(f"| {k} | {v['n']} | {v['median']} | {v['q25']} | {v['q75']} |")
        if stratum == "S1":
            md = blk["matched_set_raw_edit_difference_CHANGED_minus_EQUIVALENT"]
            lines.append(f"\nMatched-set raw edit difference (CHANGED minus EQUIVALENT member): min/q25/med/q75/max = {md['min']}/{md['q25']}/{md['median']}/{md['q75']}/{md['max']}, sets with zero difference: {md['n_zero']} of {md['n']}.")
    (REPO / "artifacts/readiness/P4_EDIT_SIZE_OVERLAP.json").write_text(json.dumps(out, indent=1) + "\n")
    tdir = REPO / "reports/readiness/tables"
    tdir.mkdir(parents=True, exist_ok=True)
    (tdir / "P4_edit_size_overlap.md").write_text("\n".join(lines) + "\n")
    # ---- novelty (informational) ---------------------------------------------------------------------------------------------
    known = {}
    for d in ("base_programs", "fresh_programs"):
        for p in sorted((REPO / "benchmark/corpus" / d).glob("*.py")):
            known[f"{d}/{p.name}"] = set(_tokenize(p.read_text()))
    nov = {}
    for bp in sorted(base_lines):
        t = set(_tokenize((REPO / bp).read_text()))
        best = max(((_jaccard(list(t), list(k)), n) for n, k in known.items()), default=(0.0, ""))
        nov[pathlib.Path(bp).stem] = {"max_jaccard": round(best[0], 4), "against": best[1]}
    vals = [v["max_jaccard"] for v in nov.values()]
    (REPO / "artifacts/readiness/P4_NOVELTY_INFO.json").write_text(json.dumps({
        "artifact": "P4_NOVELTY_INFO", "status": "INFORMATIONAL (not a selection rule)", "tokenizer": "benchmark/scripts/validate_fresh_program._tokenize",
        "n_programs": len(nov), "summary": summ(vals), "n_above_0.10": sum(1 for v in vals if v > 0.10), "per_program": nov}, indent=1) + "\n")
    print(json.dumps({k: {"n_ch": v["n_changed"], "n_eq": v["n_equivalent"], "norm_overlap": v["normalised"]["overlap_coefficient"], "flag": v["normalised"]["flag_size_separable"]}
                      for k, v in out["strata"].items()}))
    print("novelty", summ(vals), "above .10:", sum(1 for v in vals if v > 0.10))


if __name__ == "__main__":
    main()
