"""Pooled pair-level AUROC (average-rank ties) on frozen vs Mac re-run pair files.
Diagnostic only: shows whether the reproduction gap moves a headline number.
Reads artifacts/final/pairs_test_<protocol>.jsonl and artifacts/readiness/repro_mac/<variant>/.
Writes artifacts/readiness/P2_12_repro_auroc.json."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
def load(p):
    return {r["pair_id"]: r for r in map(json.loads, p.read_text().splitlines()) if r.get("evaluated")}
def auroc(y, s):
    order = sorted(range(len(s)), key=lambda i: s[i]); ranks = [0.0]*len(s); i = 0
    while i < len(s):
        j = i
        while j+1 < len(s) and s[order[j+1]] == s[order[i]]: j += 1
        for k in range(i, j+1): ranks[order[k]] = (i+j)/2+1
        i = j+1
    n1 = sum(y); n0 = len(y)-n1
    return (sum(r for r, l in zip(ranks, y) if l) - n1*(n1+1)/2)/(n1*n0)
out = []
for proto in ("published", "output_free_v6"):
    fz = load(R/f"artifacts/final/pairs_test_{proto}.jsonl")
    for var in ("postfix", "prefix"):
        f = R/f"artifacts/readiness/repro_mac/{var}/pairs_test_{proto}.jsonl"
        if not f.exists(): out.append({"protocol": proto, "variant": var, "status": "NOT_RUN"}); continue
        rr = load(f); ids = sorted(set(fz) & set(rr)); y = [fz[i]["label"] for i in ids]
        row = {"protocol": proto, "variant": var, "n": len(ids), "auroc": {}}
        for k in ("sbg_v5", "sbg_v3", "sbg_state", "sbg_temporal"):
            a = auroc(y, [fz[i]["scores"][k] for i in ids]); b = auroc(y, [rr[i]["scores"][k] for i in ids])
            row["auroc"][k] = {"frozen": round(a, 6), "rerun": round(b, 6), "diff": round(b-a, 6)}
        out.append(row)
p = R/"artifacts/readiness/P2_12_repro_auroc.json"
p.write_text(json.dumps(out, indent=1)+"\n"); print(json.dumps(out, indent=1))
