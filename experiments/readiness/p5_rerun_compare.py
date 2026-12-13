#!/usr/bin/env python3
"""P5 (a): compare unloaded re-runs of the ORIGINAL QuixBugs / BugsInPy harnesses (scratch copies of HEAD) with the frozen artifacts.
Usage: p5_rerun_compare.py LABEL=ROOT[,ROOT2] ...  (QuixBugs root and BugsInPy root of one run, comma-separated)   each ROOT/P5_META.json holds interpreter build string + image digest + load notes.
Adapted from p2_13_aliasing_impact.py (that file is not edited).  Headline AUROC definitions: QuixBugs = all evaluated canonical pairs
(frozen QUIXBUGS_output_free_v7.json: 0.387723); BugsInPy = VALID set (evaluated and (negative or observable)); 0.409917.
AUROC = sbg.statistics.auroc; CI = sbg.statistics.cluster_bootstrap_ci (seed 42, 2000, cluster = program / bug).
Writes artifacts/readiness/P5_RERUN_COMPARE.json and reports/readiness/tables/P5_rerun.md."""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R))
from sbg.statistics import auroc, cluster_bootstrap_ci
KEYS = ("sbg_v5", "sbg_v3", "sbg_state", "sbg_temporal", "exception_fraction", "call_count", "coverage_size", "static_ast", "static_token")
DS = {"QuixBugs canonical v7 (headline)": ("artifacts/final/pairs_quixbugs_canonical_output_free_v7.jsonl", "qb", "canonical"),
      "QuixBugs declared v7": ("artifacts/final/pairs_quixbugs_declared_output_free_v7.jsonl", "qb", "declared"),
      "BugsInPy v7 (headline)": ("artifacts/final/pairs_bugsinpy_output_free_v7.jsonl", "bip", None)}
def jl(p): return [json.loads(l) for l in pathlib.Path(p).read_text().splitlines() if l.strip()]
def ok(r, kind): return bool(r.get("evaluated") and r.get("scores")) and (kind == "qb" or r["label"] == 0 or r.get("observable"))
def cl(r): return r.get("base_id") or r.get("bug_id")
def stats(rows):
    y = [r["label"] for r in rows]; s = [r["scores"]["sbg_v5"] for r in rows]; c = [cl(r) for r in rows]
    if len(set(y)) < 2: return None
    lo, hi, ne = cluster_bootstrap_ci(s, y, c, n_bootstrap=2000, seed=42)
    return {"n": len(y), "n_pos": sum(y), "auroc": round(auroc(s, y), 6), "ci95": [round(lo, 6), round(hi, 6)], "n_clusters": len(set(c))}
def main():
    runs = dict(a.split("=", 1) for a in sys.argv[1:])
    out = {"label": "P5(a): unloaded re-runs of original harnesses; EXPLORATORY diagnostics of reproducibility (headline numbers unchanged)", "runs": {}}
    for lab, root in runs.items():
        roots = [pathlib.Path(x) for x in root.split(",")]; meta = {x.name: json.loads((x / "P5_META.json").read_text()) for x in roots}; res = {"meta": meta, "datasets": {}}
        for name, (f, kind, regime) in DS.items():
            fz = {r["pair_id"]: r for r in jl(R / f)}; fp = next((x / f for x in roots if (x / f).exists()), roots[0] / f)
            if not fp.exists(): res["datasets"][name] = {"status": "NOT_RUN"}; continue
            rn = {r["pair_id"]: r for r in jl(fp)}
            fe = {i for i, r in fz.items() if ok(r, kind)}; re_ = {i for i, r in rn.items() if ok(r, kind)}
            common = sorted(fe & re_)
            d = {"n_pairs_frozen_file": len(fz), "n_pairs_rerun_file": len(rn), "pair_ids_equal": set(fz) == set(rn),
                 "evaluated_frozen": len(fe), "evaluated_rerun": len(re_), "only_in_frozen": sorted(fe - re_), "only_in_rerun": sorted(re_ - fe),
                 "common": len(common), "frozen_own_set": stats([fz[i] for i in sorted(fe)]), "rerun_own_set": stats([rn[i] for i in sorted(re_)]),
                 "frozen_common": stats([fz[i] for i in common]), "rerun_common": stats([rn[i] for i in common]), "per_key": {}}
            for k in KEYS:
                diffs = [(i, abs(fz[i]["scores"].get(k, 0) - rn[i]["scores"].get(k, 0))) for i in common
                         if fz[i]["scores"].get(k) is not None and rn[i]["scores"].get(k) is not None]
                d["per_key"][k] = {"n_pairs_changed": sum(x > 0 for _, x in diffs), "max_abs_diff": max([x for _, x in diffs], default=None),
                                   "changed": [i for i, x in diffs if x > 0] if k == "sbg_v5" else None}
            d["evaluated_flag_or_failure_kind_changed"] = [i for i in sorted(set(fz) & set(rn))
                                                           if (fz[i]["evaluated"], fz[i].get("failure_kind")) != (rn[i]["evaluated"], rn[i].get("failure_kind"))]
            res["datasets"][name] = d
        out["runs"][lab] = res
    (R / "artifacts/readiness/P5_RERUN_COMPARE.json").write_text(json.dumps(out, indent=1) + "\n")
    f4 = lambda v: "n/a" if v is None else f"{v:.4f}"
    L = ["| Dataset | Run | Interpreter | Evaluated frozen / rerun | Only-frozen / only-rerun | Frozen AUROC (own set) | Rerun AUROC (own set) | Frozen / rerun AUROC on common pairs | sbg_v5 pairs changed (common) | max abs diff sbg_v5 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for lab, res in out["runs"].items():
        for name, d in res["datasets"].items():
            if d.get("status"): L.append(f"| {name} | {lab} | | NOT RUN | | | | | | |"); continue
            ci = lambda s: f'{f4(s["auroc"])} [{f4(s["ci95"][0])}, {f4(s["ci95"][1])}]'
            L.append(f'| {name} | {lab} | {list(res["meta"].values())[0]["interpreter"][:40]} | {d["evaluated_frozen"]} / {d["evaluated_rerun"]} | {len(d["only_in_frozen"])} / {len(d["only_in_rerun"])} | '
                     f'{ci(d["frozen_own_set"])} | {ci(d["rerun_own_set"])} | {f4(d["frozen_common"]["auroc"])} / {f4(d["rerun_common"]["auroc"])} (n={d["common"]}) | '
                     f'{d["per_key"]["sbg_v5"]["n_pairs_changed"]} | {d["per_key"]["sbg_v5"]["max_abs_diff"]} |')
    L += ["", "Run metadata (from P5_META.json of each scratch copy):", ""]
    for lab, res in out["runs"].items():
        L.append(f'- {lab}: {json.dumps(res["meta"])}')
    (R / "reports/readiness/tables/P5_rerun.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
main()
