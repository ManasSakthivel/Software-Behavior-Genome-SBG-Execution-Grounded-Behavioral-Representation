#!/usr/bin/env python3.13
"""Phase 3.3b EXPLORATORY: V9c-val SBG V5 AUROC excluding output-silent CHANGED pairs.
Output-silent CHANGED = CHANGED pair whose frozen label oracle (benchmark.scripts.generate_v10_independent.oracle, 11 protocol inputs,
same call as P2_2) shows NO difference between base and variant.  Population = load_val (P2_3/P2_16 population, 432 pairs).
Readings (all reported; the one least favourable to SBG is marked adopted):
  all            pooled with all pairs (headline)
  A_drop_silent  drop the silent CHANGED pairs only (their EQUIVALENT partners stay; sets become unmatched)
  B_drop_sets    drop the silent CHANGED pairs together with their matched EQUIVALENT partners
  C_label_consistent  keep only matched sets in which BOTH members' labels agree with the oracle (CHANGED differs, EQUIVALENT does not)
  excluded_set   the silent CHANGED pairs + their EQ partners (AUROC with the nominal labels; labels there are doubtful)
Frozen helpers: sbg.statistics.auroc, evaluate_v9.ci (program-cluster bootstrap, seed 42, 2000 resamples).
V10 is computed the same way (no silent CHANGED pairs exist there by construction of its labels)."""
from __future__ import annotations
import json, pathlib, sys, collections
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final")); sys.path.insert(0, str(REPO / "experiments" / "readiness"))
import evaluate_v9 as e                         # noqa: E402
from sbg.statistics import auroc                # noqa: E402
from p2_3_ablation import load_v10, load_val    # noqa: E402
from benchmark.scripts.generate_v10_independent import oracle, usable   # noqa: E402

def paths(split):
    m = {}
    for d in (e.V9 / f"pairs_{split}.jsonl", e.V8 / f"pairs_{split}.jsonl"):
        for r in e.jl(d):
            m[r["pair_id"]] = (r["base_path"], r["variant_path"])
    return m

def paths10():
    return {m["pair_id"]: (m["base_path"], m["variant_path"]) for m in e.jl(REPO / "benchmark/datasets/v10_independent/pairs_test.jsonl")}

def stat(rows):
    s, y, c = e.vec(rows, "sbg_v5")
    if len(set(y)) < 2:
        return {"n_pairs": len(rows), "note": "single class"}
    return {"n_pairs": len(rows), "n_changed": sum(y), "n_equivalent": len(y) - sum(y), "n_programs": len(set(c)),
            "auroc": round(auroc(s, y), 6), "ci": e.ci(s, y, c)}

def run(name, pop, pm):
    cache = {}
    def orc(p):
        if p not in cache:
            cache[p] = oracle(REPO / p)
        return cache[p]
    for r in pop:
        bp, vp = pm[r["pair_id"]]
        ob, ov = orc(bp), orc(vp)
        r["_usable"] = bool(usable(ob) and usable(ov) and len(ob) == len(ov))
        r["_odiff"] = r["_usable"] and any(a != b for a, b in zip(ob, ov))
    ch = [r for r in pop if r["label"] == 1]
    silent = [r for r in ch if not r["_odiff"]]
    sil_groups = {r["group"] for r in silent}
    grp = collections.defaultdict(list)
    for r in pop:
        grp[r["group"]].append(r)
    A = [r for r in pop if r not in silent]
    B = [r for r in pop if r["group"] not in sil_groups]
    C = [r for g in grp.values() if all((x["_odiff"] if x["label"] else not x["_odiff"]) for x in g) for r in g]
    X = [r for r in pop if r["group"] in sil_groups]
    res = {"n_pairs": len(pop), "n_changed": len(ch), "n_unusable_oracle": sum(not r["_usable"] for r in pop),
           "n_output_silent_changed": len(silent), "share_of_changed": round(len(silent) / len(ch), 4),
           "n_equivalent_with_output_diff": sum(1 for r in pop if r["label"] == 0 and r["_odiff"]),
           "silent_changed_by_program": dict(collections.Counter(r["base_id"] for r in silent)),
           "all": stat(pop), "A_drop_silent": stat(A), "B_drop_sets": stat(B), "C_label_consistent": stat(C), "excluded_set": stat(X) if silent else None}
    cand = {k: res[k]["auroc"] for k in ("all", "A_drop_silent", "B_drop_sets", "C_label_consistent") if res[k] and "auroc" in res[k]}
    res["adopted_reading_least_favourable"] = min(cand, key=cand.get)
    res["adopted_auroc"] = cand[res["adopted_reading_least_favourable"]]
    return res

def main():
    out = {"label": "EXPLORATORY", "V9c_val": run("V9c_val", load_val(), paths("val")), "V10": run("V10", load_v10(), paths10())}
    (REPO / "artifacts/readiness/P3_3b_silent_exclusion.json").write_text(json.dumps(out, indent=1) + "\n")
    f = lambda d: "n/a" if not d or "auroc" not in d else f"{d['auroc']:.4f} [{d['ci'][0]:.3f}, {d['ci'][1]:.3f}] (n={d['n_pairs']}, {d['n_changed']} CH)"
    L = ["# P3.3b output-silent CHANGED exclusion (EXPLORATORY)", "", "Script experiments/readiness/p3_3b_silent_exclusion.py; artifact artifacts/readiness/P3_3b_silent_exclusion.json. SBG V5, program-cluster bootstrap seed 42, 2000 resamples.", "",
         "| population | silent CHANGED / CHANGED | all pairs | A drop silent | B drop silent sets | C label-consistent sets | excluded set | adopted (least favourable) |", "|---|---|---|---|---|---|---|---|"]
    for n in ("V9c_val", "V10"):
        d = out[n]
        L.append(f"| {n} | {d['n_output_silent_changed']}/{d['n_changed']} ({d['share_of_changed']:.1%}) | {f(d['all'])} | {f(d['A_drop_silent'])} | {f(d['B_drop_sets'])} | {f(d['C_label_consistent'])} | {f(d['excluded_set'])} | {d['adopted_reading_least_favourable']} {d['adopted_auroc']:.4f} |")
    (REPO / "reports/readiness/tables/P3_3b_silent_exclusion.md").write_text("\n".join(L) + "\n")
    print(json.dumps(out, indent=1))
main()
