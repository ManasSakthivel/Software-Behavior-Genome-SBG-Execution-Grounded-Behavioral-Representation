#!/usr/bin/env python3.13
"""Phase 2.3 EXPLORATORY: component ablation (V3 call-level, temporal, state) on V9c-val and V10.

Reads only frozen artifacts; reuses frozen helpers (evaluate_v9 / evaluate_v4_dev / sbg.statistics).
No refitting: sbg_v5 is the FIXED combiner 0.50*v3 + 0.25*temporal + 0.25*state (WEIGHT_FITTING.json M0, no fitted
parameters).  Leave-one-out drops one term and keeps the other frozen weights (un-renormalised; renormalising divides by a
constant and cannot change any AUROC).  Bootstrap: program-cluster, seed 42, 2000 resamples (e.ci / e.delta).
"""
from __future__ import annotations
import json, pathlib, sys, time, math

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final"))
import evaluate_v9 as e                    # noqa: E402
import evaluate_v4_dev as d4               # noqa: E402
import collections                         # noqa: E402
from sbg.statistics import auroc           # noqa: E402

OUTJ = REPO / "artifacts" / "readiness" / "P2_3_COMPONENT_ABLATION.json"
OUTM = REPO / "reports" / "readiness" / "tables" / "P2_3_COMPONENT_ABLATION.md"
W = {"sbg_v3": 0.50, "sbg_temporal": 0.25, "sbg_state": 0.25}


def load_val():
    return e.matched_complete(e.load("v9c", "val"))   # same population rule as V9_VAL_EVALUATION (V6 arm not needed)


def load_v10():
    V10 = REPO / "benchmark" / "datasets" / "v10_independent"
    meta = {m["pair_id"]: m for m in e.jl(V10 / "pairs_test.jsonl")}
    scored = {r["pair_id"]: r for r in e.jl(e.ART / "pairs_v10_test_v6exp.jsonl")}
    ok = collections.defaultdict(list)
    for pid, m in meta.items():      # same population rule as evaluate_v10.stage_run
        r = scored[pid]
        if not r["evaluated"]:
            continue
        ok[m["pair_id"] if m["semantic_relation"] == "EQUIVALENT" else m["matched_pair_id"]].append(
            {"pair_id": pid, "base_id": m["base_id"], "label": int(m["semantic_relation"] == "CHANGED"), "scores": dict(r["scores"]),
             "group": m["pair_id"] if m["semantic_relation"] == "EQUIVALENT" else m["matched_pair_id"],
             "transformation_type": m["transformation_type"]})
    return [x for g in ok.values() if len(g) == 2 and {y["label"] for y in g} == {0, 1} for x in g]


def A(pop, p):
    s, y, c = e.vec(pop, p)
    return round(auroc(s, y), 6), e.ci(s, y, c)


def run_one(name, pop):
    out = {"n_pairs": len(pop), "n_programs": len({r["base_id"] for r in pop})}
    # sanity: frozen combiner reproduces sbg_v5 on every pair
    maxdiff = max(abs(r["scores"]["sbg_v5"] - sum(w * r["scores"][k] for k, w in W.items())) for r in pop)
    zero_mismatch = sum(1 for r in pop if (r["scores"]["sbg_v5"] == 0) != (all(r["scores"][k] == 0 for k in W)))
    assert maxdiff < 5e-9 and zero_mismatch == 0, (name, maxdiff, zero_mismatch)
    out["combiner_check"] = {"max_abs_diff_vs_frozen_sbg_v5": maxdiff, "zero_pattern_mismatches": zero_mismatch}
    for r in pop:
        sc = r["scores"]
        sc["x_full"] = sum(w * sc[k] for k, w in W.items())
        sc["x_loo_no_v3"] = 0.25 * sc["sbg_temporal"] + 0.25 * sc["sbg_state"]
        sc["x_loo_no_temporal"] = 0.50 * sc["sbg_v3"] + 0.25 * sc["sbg_state"]
        sc["x_loo_no_state"] = 0.50 * sc["sbg_v3"] + 0.25 * sc["sbg_temporal"]
    cfg = {"single_full_sbg_v5(frozen)": "sbg_v5", "full_recombined": "x_full",
           "single_v3": "sbg_v3", "single_temporal": "sbg_temporal", "single_state": "sbg_state",
           "loo_drop_v3(temporal+state)": "x_loo_no_v3", "loo_drop_temporal(v3+state)": "x_loo_no_temporal",
           "loo_drop_state(v3+temporal)": "x_loo_no_state"}
    res = {}
    for k, p in cfg.items():
        a, ci = A(pop, p)
        zr = round(sum(1 for r in pop if r["scores"][p] == 0) / len(pop), 4)
        d = None
        if k.startswith("loo") or k.startswith("single_v3") or k in ("single_temporal", "single_state"):
            d = e.delta(e.vec(pop, p), e.vec(pop, "sbg_v5"))   # component-config minus full SBG V5, paired cluster bootstrap
            d = {kk: d[kk] for kk in ("delta", "ci_lower", "ci_upper")}
        res[k] = {"auroc": a, "ci95_cluster_bootstrap": ci, "exact_zero_rate": zr, "delta_vs_full_sbg_v5": d}
    out["configs"] = res
    return out


def main():
    t0 = time.time()
    val, v10 = load_val(), load_v10()
    frozen = {"val": json.loads((REPO / "artifacts/paper_evidence/V9_VAL_EVALUATION.json").read_text())["v9c_matched"],
              "v10": json.loads((REPO / "artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json").read_text())}
    res = {"artifact": "P2_3_COMPONENT_ABLATION", "status": "EXPLORATORY (Phase 2; post hoc; not pre-registered)",
           "method": __doc__.strip(), "weights": W, "seed": 42, "n_boot": 2000}
    chk = {}
    for nm, pop, fz in (("V9c-val", val, frozen["val"]["predictors"]), ("V10", v10, frozen["v10"]["predictors"])):
        r = run_one(nm, pop)
        # reproduce frozen headline numbers before reporting anything new
        for p in ("sbg_v5", "sbg_v3", "sbg_temporal", "sbg_state"):
            if p in fz:
                a, ci = A(pop, p)
                assert a == fz[p]["auroc"] and ci == fz[p]["ci95_cluster_bootstrap"], (nm, p, a, ci, fz[p])
                chk[f"{nm}:{p}"] = {"reproduced_auroc": a, "frozen_auroc": fz[p]["auroc"], "ci_match": True}
        assert r["configs"]["full_recombined"]["auroc"] == r["configs"]["single_full_sbg_v5(frozen)"]["auroc"]
        res[nm] = r
    res["frozen_reproduction_asserts_passed"] = chk
    res["runtime_seconds"] = round(time.time() - t0, 1)
    OUTJ.write_text(json.dumps(res, indent=2) + "\n")
    L = ["# P2.3 Component ablation (EXPLORATORY)", "", "Frozen combiner sbg_v5 = 0.50 v3 + 0.25 temporal + 0.25 state; no refitting. Program-cluster bootstrap, seed 42, 2000 resamples. Delta = configuration minus full SBG V5 (paired cluster bootstrap).", ""]
    for nm in ("V9c-val", "V10"):
        r = res[nm]
        L += [f"## {nm} ({r['n_pairs']} pairs, {r['n_programs']} programs)", "", "| configuration | AUROC | 95% CI | exact-zero rate | delta vs full | delta 95% CI |", "|---|---|---|---|---|---|"]
        for k, v in r["configs"].items():
            d = v["delta_vs_full_sbg_v5"]
            L.append(f"| {k} | {v['auroc']:.4f} | [{v['ci95_cluster_bootstrap'][0]:.4f}, {v['ci95_cluster_bootstrap'][1]:.4f}] | {v['exact_zero_rate']:.3f} | "
                     + (f"{d['delta']:+.4f} | [{d['ci_lower']:+.4f}, {d['ci_upper']:+.4f}] |" if d else "- | - |"))
        L.append("")
    OUTM.write_text("\n".join(L) + "\n")
    print(json.dumps({k: {c: (v["auroc"], v["ci95_cluster_bootstrap"]) for c, v in res[k]["configs"].items()} for k in ("V9c-val", "V10")}, indent=1))
    print("runtime", res["runtime_seconds"])


if __name__ == "__main__":
    main()
