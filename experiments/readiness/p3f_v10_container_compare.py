#!/usr/bin/env python3
"""Close-out 3f (EXPLORATORY): V10 re-extracted in the arm64 container (CPython 3.13.18, the interpreter the independent run uses)
with the unchanged frozen code (experiments/final/score_v6_experimental.py --design v10 --split test --workers 2, PYTHONHASHSEED=0),
compared with the frozen artifacts/final/pairs_v10_test_v6exp.jsonl. Overwrites nothing. Stated tolerance (the Gate 0 tolerance,
chosen post hoc, see reports/readiness/PUBLISHED_PROTOCOL_GAP.md): per-pair |score difference| <= 0.05 and pooled AUROC difference <= 0.001.
Reads artifacts/readiness/v10_container/pairs_v10_test_v6exp.jsonl; writes artifacts/readiness/P3F_v10_container.json."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
KEYS = ("sbg_v5", "sbg_v3", "sbg_temporal", "sbg_state", "exception_fraction", "call_count", "n_functions", "coverage_size")
EXTRA = ("sbg_state_v6", "sbg_v6")
def jl(p): return [json.loads(l) for l in pathlib.Path(p).read_text().splitlines() if l.strip()]
def auroc(y, s):
    o = sorted(range(len(s)), key=lambda i: s[i]); rk = [0.0]*len(s); i = 0
    while i < len(s):
        j = i
        while j+1 < len(s) and s[o[j+1]] == s[o[i]]: j += 1
        for k in range(i, j+1): rk[o[k]] = (i+j)/2+1
        i = j+1
    n1 = sum(y); n0 = len(y)-n1
    return (sum(r for r, l in zip(rk, y) if l)-n1*(n1+1)/2)/(n1*n0)
fz = {r["pair_id"]: r for r in jl(R/"artifacts/final/pairs_v10_test_v6exp.jsonl")}
ct = {r["pair_id"]: r for r in jl(R/"artifacts/readiness/v10_container/pairs_v10_test_v6exp.jsonl")}
lab = {m["pair_id"]: int(m["semantic_relation"] == "CHANGED") for m in jl(R/"benchmark/datasets/v10_independent/pairs_test.jsonl")}
ids = sorted(set(fz) & set(ct))
out = {"label": "EXPLORATORY; container CPython 3.13.18 (image digest sha256:0810388095f40e58c3d5a04012d7aa660e0be263e1b7fcfdb43fb26504535cfc), PYTHONHASHSEED=0",
       "n_pairs_frozen": len(fz), "n_pairs_container": len(ct), "n_common": len(ids),
       "evaluated_status_differs": [i for i in ids if fz[i]["evaluated"] != ct[i]["evaluated"]],
       "tolerance_chosen_post_hoc": {"per_pair_abs_diff": 0.05, "pooled_auroc_abs_diff": 0.001}}
ev = [i for i in ids if fz[i]["evaluated"] and ct[i]["evaluated"]]
out["n_both_evaluated"] = len(ev)
sc = {}
for k in KEYS:
    d = [abs(fz[i]["scores"][k]-ct[i]["scores"][k]) for i in ev]
    sc[k] = {"n_differing": sum(x > 0 for x in d), "max_abs_diff": max(d)}
for k in EXTRA:
    d = [abs(fz[i][k]-ct[i][k]) for i in ev if k in fz[i] and k in ct[i]]
    sc[k] = {"n_differing": sum(x > 0 for x in d), "max_abs_diff": max(d) if d else None}
out["scores"] = sc
y = [lab[i] for i in ev if i in lab]; e2 = [i for i in ev if i in lab]
out["pooled_auroc_sbg_v5"] = {"frozen": auroc(y, [fz[i]["scores"]["sbg_v5"] for i in e2]), "container": auroc(y, [ct[i]["scores"]["sbg_v5"] for i in e2])}
out["pooled_auroc_sbg_v5"]["abs_diff"] = abs(out["pooled_auroc_sbg_v5"]["frozen"]-out["pooled_auroc_sbg_v5"]["container"])
mx = max(v["max_abs_diff"] or 0 for v in sc.values())
out["within_tolerance"] = bool(mx <= 0.05 and out["pooled_auroc_sbg_v5"]["abs_diff"] <= 0.001 and not out["evaluated_status_differs"])
out["max_abs_diff_any_score"] = mx
(R/"artifacts/readiness/P3F_v10_container.json").write_text(json.dumps(out, indent=1)+"\n")
print(json.dumps({k: out[k] for k in ("n_common", "n_both_evaluated", "evaluated_status_differs", "pooled_auroc_sbg_v5", "max_abs_diff_any_score", "within_tolerance")}, indent=1))
print({k: v["n_differing"] for k, v in sc.items()})
