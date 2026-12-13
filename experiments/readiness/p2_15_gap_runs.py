"""Gate 0 cause search: compare published-protocol re-runs with the frozen file and with each other.
Usage: p2_15_gap_runs.py name=path [name=path ...]   (path = a pairs_test_published.jsonl written by run_main_evaluation.py)
Per run vs frozen and per run pair: pairs differing in each score, max abs diff, event-count differing pairs by base program,
pooled AUROC (average-rank ties). Writes artifacts/readiness/P2_15_gap_runs.json. Diagnostic only."""
import json, pathlib, sys, itertools, collections
R = pathlib.Path(__file__).resolve().parents[2]
KEYS = ("sbg_v5", "sbg_v3", "sbg_state", "sbg_temporal")
def load(p): return {r["pair_id"]: r for r in map(json.loads, pathlib.Path(p).read_text().splitlines()) if r.get("evaluated")}
def auroc(y, s):
    o = sorted(range(len(s)), key=lambda i: s[i]); rk = [0.0]*len(s); i = 0
    while i < len(s):
        j = i
        while j+1 < len(s) and s[o[j+1]] == s[o[i]]: j += 1
        for k in range(i, j+1): rk[o[k]] = (i+j)/2+1
        i = j+1
    n1 = sum(y); n0 = len(y)-n1
    return (sum(r for r, l in zip(rk, y) if l)-n1*(n1+1)/2)/(n1*n0)
def cmp(A, B):
    ids = sorted(set(A) & set(B)); out = {"n": len(ids), "n_differing": {}, "max_abs_diff": {}}
    for k in KEYS:
        d = [abs(A[i]["scores"][k]-B[i]["scores"][k]) for i in ids]
        out["n_differing"][k] = sum(x > 0 for x in d); out["max_abs_diff"][k] = max(d)
    ev = [i for i in ids if (A[i]["base_n_events"], A[i]["variant_n_events"]) != (B[i]["base_n_events"], B[i]["variant_n_events"])]
    out["event_count_differing_pairs"] = len(ev)
    out["event_count_differing_by_base"] = dict(collections.Counter(A[i]["base_id"] for i in ev))
    return out
def main():
    runs = {"frozen": load(R/"artifacts/final/pairs_test_published.jsonl")}
    for a in sys.argv[1:]:
        n, p = a.split("=", 1); runs[n] = load(p)
    y = {i: r["label"] for i, r in runs["frozen"].items()}
    res = {"runs": {}, "pairwise": {}}
    for n, r in runs.items():
        ids = sorted(set(r) & set(y)); res["runs"][n] = {"n_evaluated": len(r), "auroc": {k: auroc([y[i] for i in ids], [r[i]["scores"][k] for i in ids]) for k in KEYS}}
    for a, b in itertools.combinations(runs, 2):
        res["pairwise"][f"{a}__vs__{b}"] = cmp(runs[a], runs[b])
    fz = res["runs"]["frozen"]["auroc"]
    res["summary_vs_frozen"] = {
        "max_abs_pooled_auroc_diff": max(abs(v-fz[k]) for n, r in res["runs"].items() if n != "frozen" for k, v in r["auroc"].items()),
        "max_abs_per_pair_score_diff": max(max(v["max_abs_diff"].values()) for k, v in res["pairwise"].items() if k.startswith("frozen__")),
        "closing_tolerance_chosen_after_seeing_data": {"per_pair_abs_diff": 0.05, "pooled_auroc_abs_diff": 0.001}}
    (R/"artifacts/readiness/P2_15_gap_runs.json").write_text(json.dumps(res, indent=1)+"\n")
    for k, v in res["pairwise"].items():
        print(f'{k:28s} n={v["n"]} v5 differing={v["n_differing"]["sbg_v5"]} max={v["max_abs_diff"]["sbg_v5"]:.6f} events differing={v["event_count_differing_pairs"]} {v["event_count_differing_by_base"]}')
main()
