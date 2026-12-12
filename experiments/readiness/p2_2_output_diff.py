#!/usr/bin/env python3
"""P2.2 (EXPLORATORY, not preregistered): output-differential upper bound using the frozen label-defining oracle.

Run:  PYTHONHASHSEED=0 python3.13 experiments/readiness/p2_2_output_diff.py
Reuses benchmark/scripts/generate_v10_independent.oracle (frozen; (return value, exception type, in-place arg mutation, stdout) of the
structurally selected entry on the protocol's 11 inputs), the frozen populations (sprint_common) and the frozen bootstrap helpers (evaluate_v9.ci/delta).
Score = fraction of oracle inputs on which base and variant observable behaviour differ.  A pair with an unusable oracle (None/timeout) on either side
gets score 0 and is counted.  NOT a competitor to SBG: on V10 the label is DEFINED by this comparison, so AUROC is 1.0 by construction (circular).
"""
from __future__ import annotations
import collections, json, pathlib, sys, time, platform
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final"))
import sprint_common as C
import evaluate_v9 as e
from sbg.statistics import auroc
from benchmark.scripts.generate_v10_independent import oracle, usable


def paths_v9c_val():
    m = {}
    for d in (e.V9 / "pairs_val.jsonl", e.V8 / "pairs_val.jsonl"):
        for r in e.jl(d):
            m[r["pair_id"]] = (r["base_path"], r["variant_path"])
    return m


def main():
    t0 = time.time()
    cache = {}
    def orc(p):
        if p not in cache:
            cache[p] = oracle(REPO / p)
        return cache[p]
    out = {"artifact": "P2_2_output_diff", "status": "EXPLORATORY (not preregistered)", "python": platform.python_version(),
           "oracle": "benchmark/scripts/generate_v10_independent.oracle (frozen, imported)", "datasets": {}}
    pops = {"V9c-val": (C.load_v9c_population("val"), paths_v9c_val()),
            "V10": (C.load_v10_population()[0], None)}
    for name, (pop, pm) in pops.items():
        for r in pop:
            bp, vp = pm[r["pair_id"]] if pm else (r["base_path"], r["variant_path"])
            ob, ov = orc(bp), orc(vp)
            if not (usable(ob) and usable(ov)) or len(ob) != len(ov):
                r["scores"]["out_diff"], r["_unusable"] = 0.0, True
            else:
                r["scores"]["out_diff"], r["_unusable"] = sum(a != b for a, b in zip(ob, ov)) / len(ob), False
            r["scores"]["out_diff_any"] = float(r["scores"]["out_diff"] > 0)
        y = [r["label"] for r in pop]
        ch = [r for r in pop if r["label"] == 1]; eq = [r for r in pop if r["label"] == 0]
        d = {"n_pairs": len(pop), "n_programs": len({r["base_id"] for r in pop}),
             "n_unusable_oracle": sum(r["_unusable"] for r in pop),
             "CHANGED_with_output_difference": sum(r["scores"]["out_diff_any"] > 0 for r in ch), "n_changed": len(ch),
             "EQUIVALENT_with_output_difference": sum(r["scores"]["out_diff_any"] > 0 for r in eq), "n_equivalent": len(eq),
             "predictors": {}}
        for p in ("out_diff", "out_diff_any", "sbg_v5"):
            s, yy, cc = e.vec(pop, p)
            d["predictors"][p] = {"auroc": round(auroc(s, yy), 6), "ci95": e.ci(s, yy, cc)}
        dl = e.delta(e.vec(pop, "out_diff"), e.vec(pop, "sbg_v5"))
        d["out_diff_minus_sbg_v5"] = {k: dl[k] for k in ("delta", "ci_lower", "ci_upper", "p_two_sided")}
        d["changed_unobserved_by_program"] = dict(collections.Counter(r["base_id"] for r in ch if r["scores"]["out_diff_any"] == 0))
        out["datasets"][name] = d
        print(name, json.dumps({k: v for k, v in d.items() if k != "changed_unobserved_by_program"}), flush=True)
    out["runtime_seconds"] = round(time.time() - t0)
    (REPO / "artifacts/readiness/P2_2_output_diff.json").write_text(json.dumps(out, indent=2) + "\n")
    L = ["# P2.2 output-differential upper bound (EXPLORATORY, not preregistered)", "",
         "Oracle = frozen label-defining comparison (11 protocol inputs). On V10 it defines the labels, so AUROC 1.0 is circular and is NOT evidence of superiority.", "",
         "| Dataset | pairs/programs | oracle AUROC (fraction of inputs differing) [95% CI] | binary any-diff AUROC | SBG V5 AUROC | oracle minus SBG V5 [95% CI] | CHANGED with diff | EQUIVALENT with diff | unusable |", "|---|---|---|---|---|---|---|---|---|"]
    for n, d in out["datasets"].items():
        P, dl = d["predictors"], d["out_diff_minus_sbg_v5"]
        L.append(f"| {n} | {d['n_pairs']}/{d['n_programs']} | {P['out_diff']['auroc']:.4f} [{P['out_diff']['ci95'][0]:.4f}, {P['out_diff']['ci95'][1]:.4f}] | {P['out_diff_any']['auroc']:.4f} | "
                 f"{P['sbg_v5']['auroc']:.4f} | {dl['delta']:+.4f} [{dl['ci_lower']:+.4f}, {dl['ci_upper']:+.4f}] | {d['CHANGED_with_output_difference']}/{d['n_changed']} | {d['EQUIVALENT_with_output_difference']}/{d['n_equivalent']} | {d['n_unusable_oracle']} |")
    (REPO / "reports/readiness/tables/P2_2_output_diff.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
