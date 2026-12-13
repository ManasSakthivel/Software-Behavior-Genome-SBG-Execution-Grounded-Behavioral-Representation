"""Impact of the input-aliasing fix on headline datasets (diagnostic; EXPLORATORY).
Three score sets per dataset: FROZEN (committed artifact), FIXED (current code re-run in a scratch copy),
REVERT (current code with only `return copy.deepcopy(inputs)` -> `return inputs` in protocol.py, re-run in a scratch copy).
Reports pooled AUROC (average-rank ties), max per-pair difference and the list of pairs whose score changed.
Usage: p2_13_aliasing_impact.py --fixed DIR --revert DIR   (DIR = root of each scratch copy)
Writes artifacts/readiness/ALIASING_IMPACT.json."""
import argparse, json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
KEYS = ("sbg_v5", "sbg_v3", "sbg_state", "sbg_temporal")
def jl(p): return [json.loads(l) for l in pathlib.Path(p).read_text().splitlines() if l.strip()]
def auroc(y, s):
    order = sorted(range(len(s)), key=lambda i: s[i]); ranks = [0.0]*len(s); i = 0
    while i < len(s):
        j = i
        while j+1 < len(s) and s[order[j+1]] == s[order[i]]: j += 1
        for k in range(i, j+1): ranks[order[k]] = (i+j)/2+1
        i = j+1
    n1 = sum(y); n0 = len(y)-n1
    return None if n1 == 0 or n0 == 0 else (sum(r for r, l in zip(ranks, y) if l)-n1*(n1+1)/2)/(n1*n0)
def v10_labels():
    return {r["pair_id"]: int(r["semantic_relation"] == "CHANGED") for r in jl(R/"benchmark/datasets/v10_independent/pairs_test.jsonl")}
def ev(rows): return {r["pair_id"]: r for r in rows if r.get("evaluated") and r.get("scores")}
DATASETS = [
 ("V10 test", "artifacts/final/pairs_v10_test_v6exp.jsonl", "artifacts/final/pairs_v10_test_v6exp.jsonl", "v10"),
 ("V9c-val", "artifacts/final/pairs_v9c_val_output_free_v8.jsonl+artifacts/final/pairs_v8val_output_free_v8.jsonl", "artifacts/final/pairs_v9c_val_v6exp.jsonl", "frozen"),
 ("QuixBugs canonical v7", "artifacts/final/pairs_quixbugs_canonical_output_free_v7.jsonl", "artifacts/final/pairs_quixbugs_canonical_output_free_v7.jsonl", "frozen"),
 ("QuixBugs declared v7", "artifacts/final/pairs_quixbugs_declared_output_free_v7.jsonl", "artifacts/final/pairs_quixbugs_declared_output_free_v7.jsonl", "frozen"),
 ("BugsInPy v7", "artifacts/final/pairs_bugsinpy_output_free_v7.jsonl", "artifacts/final/pairs_bugsinpy_output_free_v7.jsonl", "frozen"),
]
def compare(name, A, B, ids, lab):
    y = [lab[i] for i in ids]; out = {"n": len(ids), "auroc": {}, "max_abs_diff": {}, "pairs_changed": {}}
    for k in KEYS:
        a = [A[i]["scores"][k] for i in ids]; b = [B[i]["scores"][k] for i in ids]
        d = [abs(x-z) for x, z in zip(a, b)]
        out["auroc"][k] = {"a": auroc(y, a), "b": auroc(y, b)}
        out["max_abs_diff"][k] = max(d) if d else None
        out["pairs_changed"][k] = [i for i, x in zip(ids, d) if x > 0]
    return out
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--fixed", required=True); ap.add_argument("--revert", required=True); a = ap.parse_args()
    roots = {"fixed": pathlib.Path(a.fixed), "revert": pathlib.Path(a.revert)}
    res = []
    for name, fz, sc, lk in DATASETS:
        F = ev([r for f in fz.split("+") for r in jl(R/f)]); row = {"dataset": name, "frozen_file": fz}
        S = {}
        for v, root in roots.items():
            f = root/sc
            S[v] = ev(jl(f)) if f.exists() else None
        if any(x is None for x in S.values()): row["status"] = "NOT_RUN"; res.append(row); continue
        lab = v10_labels() if lk == "v10" else {i: r["label"] for i, r in F.items()}
        common = sorted(set(F) & set(S["fixed"]) & set(S["revert"]) & set(lab))
        row.update(n_evaluated={"frozen": len(F), "fixed": len(S["fixed"]), "revert": len(S["revert"]), "common": len(common)},
                   frozen_vs_fixed=compare(name, F, S["fixed"], common, lab),
                   frozen_vs_revert=compare(name, F, S["revert"], common, lab),
                   fixed_vs_revert=compare(name, S["fixed"], S["revert"], common, lab))
        res.append(row)
    p = R/"artifacts/readiness/ALIASING_IMPACT.json"
    p.write_text(json.dumps({"label": "EXPLORATORY diagnostic; scratch re-runs on Mac, CPython 3.13.5, PYTHONHASHSEED=0", "datasets": res}, indent=1)+"\n")
    for r in res:
        if r.get("status"): print(r["dataset"], r["status"]); continue
        for c in ("frozen_vs_fixed", "frozen_vs_revert", "fixed_vs_revert"):
            x = r[c]; f4 = lambda v: "n/a" if v is None else f"{v:.4f}"
            print(f'{r["dataset"]:24s} {c:17s} n={x["n"]:4d} v5 AUROC {f4(x["auroc"]["sbg_v5"]["a"])}->{f4(x["auroc"]["sbg_v5"]["b"])} '
                            f'maxdiff v5 {x["max_abs_diff"]["sbg_v5"]:.6f} changed v5 {len(x["pairs_changed"]["sbg_v5"])}')
main()
