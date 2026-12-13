"""P2.11 (EXPLORATORY): compare Mac re-runs with the frozen pair files.

Reads frozen artifacts/final/pairs_test_<protocol>.jsonl and the re-run copies in
artifacts/readiness/repro_mac/<variant>/. Writes artifacts/readiness/P2_11_repro_compare.json.
Variants: postfix (current frozen-hash code), prefix (code at commit dc09fe40, before the
2026-10-25 input-aliasing fix). Never modifies frozen files.
"""
import json, pathlib, collections, hashlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
FROZEN = ROOT / "artifacts/final"
OUT = ROOT / "artifacts/readiness/P2_11_repro_compare.json"
SCORES = ("sbg_v5", "sbg_v3", "sbg_state", "sbg_temporal")

def load(p):
    return {json.loads(l)["pair_id"]: json.loads(l) for l in open(p) if l.strip()}

def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def compare(protocol, variant):
    fp = FROZEN / f"pairs_test_{protocol}.jsonl"
    mp = ROOT / "artifacts/readiness/repro_mac" / variant / f"pairs_test_{protocol}.jsonl"
    if not mp.exists():
        return {"status": "NOT_RUN", "path": str(mp.relative_to(ROOT))}
    F, M = load(fp), load(mp)
    both = [k for k in F if F[k].get("evaluated") and M.get(k, {}).get("evaluated")]
    res = {"protocol": protocol, "variant": variant,
           "frozen_sha256": sha(fp), "rerun_sha256": sha(mp),
           "byte_equal": sha(fp) == sha(mp),
           "n_pairs_frozen": len(F), "n_pairs_rerun": len(M),
           "n_evaluated_frozen": sum(bool(r.get("evaluated")) for r in F.values()),
           "n_evaluated_rerun": sum(bool(r.get("evaluated")) for r in M.values()),
           "n_both_evaluated": len(both), "scores": {}}
    for s in SCORES:
        d = [abs(F[k]["scores"][s] - M[k]["scores"][s]) for k in both
             if s in F[k]["scores"] and s in M[k]["scores"]]
        res["scores"][s] = {"n": len(d), "n_differing": sum(x > 1e-9 for x in d),
                            "max_abs_diff": max(d) if d else None}
    ev = [k for k in both if F[k]["variant_n_events"] != M[k]["variant_n_events"]
          or F[k]["base_n_events"] != M[k]["base_n_events"]]
    res["event_count_differing_pairs"] = len(ev)
    res["event_count_differing_by_base"] = dict(collections.Counter(F[k]["base_id"] for k in ev))
    offs = collections.Counter(F[k]["variant_n_events"] - M[k]["variant_n_events"] for k in ev)
    res["variant_event_offset_frozen_minus_rerun"] = {str(k): v for k, v in offs.most_common(8)}
    hp = [k for k in both if F[k]["base_id"] == "sort_heapsort"]
    res["sort_heapsort"] = {"evaluated_pairs": len(hp),
        "variant_events_differ": sum(F[k]["variant_n_events"] != M[k]["variant_n_events"] for k in hp)}
    return res

out = {"label": "EXPLORATORY", "comparisons": []}
for proto in ("output_free_v6", "published"):
    for var in ("postfix", "prefix"):
        out["comparisons"].append(compare(proto, var))
OUT.write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps([{k: c.get(k) for k in ("protocol", "variant", "status", "byte_equal", "n_both_evaluated", "event_count_differing_pairs")} for c in out["comparisons"]], indent=1))
