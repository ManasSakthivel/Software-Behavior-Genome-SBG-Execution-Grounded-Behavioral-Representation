#!/usr/bin/env python3.13
"""Phase 3.3c EXPLORATORY: bounds on the V10 headline AUROC from the dropped non-terminating pairs.
V10 pairs_test.jsonl has 644 rows (322 CHANGED, 322 EQUIVALENT, each CHANGED matched to one EQUIVALENT).  artifacts/final/pairs_v10_test_v6exp.jsonl marks
641 evaluated; the 3 unevaluated rows are CHANGED pairs (failure 'nonterminating').  The headline population (638, load_v10) drops each matched set
with an unevaluated member, i.e. also the 3 EQUIVALENT partners.  This script restores the 3 matched sets (3 CHANGED + 3 EQUIVALENT partners, whose
frozen sbg_v5 scores exist) -> 644 pairs, and assigns the 3 CHANGED pairs a hypothetical sbg_v5:
  worst  = strictly below every score in the population (-1.0; beyond the score range, so also below the exact-zero mass)
  worst_tie0 = 0.0 (the lowest score the scorer can emit; ties with the zero mass count 0.5)
  best   = strictly above every score (2.0), also 1.0 (the scorer's maximum, tied with any 1.0 scores)
  EQUIVALENT dropped pairs: none exist (all 3 dropped rows are CHANGED), so the 'EQUIVALENT gets highest' worst case is vacuous.
These are bounds, not estimates: a non-terminating variant has no sbg_v5 at all.  Frozen helpers: sbg.statistics.auroc, evaluate_v9.ci."""
from __future__ import annotations
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final")); sys.path.insert(0, str(REPO / "experiments" / "readiness"))
import evaluate_v9 as e                         # noqa: E402
from sbg.statistics import auroc                # noqa: E402
from p2_3_ablation import load_v10              # noqa: E402

def main():
    meta = {m["pair_id"]: m for m in e.jl(REPO / "benchmark/datasets/v10_independent/pairs_test.jsonl")}
    scored = {r["pair_id"]: r for r in e.jl(e.ART / "pairs_v10_test_v6exp.jsonl")}
    dropped = [p for p, r in scored.items() if not r["evaluated"]]
    partners = [meta[p]["matched_pair_id"] for p in dropped]
    pop = load_v10()
    in_pop = {r["pair_id"] for r in pop}
    s0 = [r["scores"]["sbg_v5"] for r in pop]
    base = {"n_rows": len(meta), "n_changed_rows": sum(m["semantic_relation"] == "CHANGED" for m in meta.values()),
            "n_evaluated": sum(r["evaluated"] for r in scored.values()), "n_headline_population": len(pop),
            "dropped": [{"pair_id": p, "base_id": meta[p]["base_id"], "relation": meta[p]["semantic_relation"], "failure": scored[p].get("failure"),
                         "matched_equivalent_partner": q, "partner_evaluated": scored[q]["evaluated"], "partner_in_headline_population": q in in_pop,
                         "partner_sbg_v5": scored[q]["scores"]["sbg_v5"]} for p, q in zip(dropped, partners)],
           "min_score_in_population": min(s0), "max_score_in_population": max(s0)}
    restored = [(q, 0, meta[q]["base_id"], scored[q]["scores"]["sbg_v5"]) for q in partners]
    def with_dropped(v):
        s = list(s0); y = [r["label"] for r in pop]; c = [r["base_id"] for r in pop]
        for q, l, b, sc in restored:
            s.append(sc); y.append(0); c.append(b)
        for p in dropped:
            s.append(v); y.append(1); c.append(meta[p]["base_id"])
        return s, y, c
    res = {"label": "EXPLORATORY (bounds, not estimates)", **base, "headline_638": {"auroc": round(auroc(s0, [r["label"] for r in pop]), 6), "ci": e.ci(s0, [r["label"] for r in pop], [r["base_id"] for r in pop])}}
    for name, v in (("worst_case_below_all", -1.0), ("worst_case_tie_at_0", 0.0), ("best_case_above_all", 2.0), ("best_case_tie_at_1", 1.0)):
        s, y, c = with_dropped(v)
        res[name] = {"assigned_score_to_3_dropped_CHANGED": v, "n_pairs": len(s), "n_changed": sum(y), "auroc": round(auroc(s, y), 6), "ci": e.ci(s, y, c)}
    res["note"] = "All 3 dropped rows are CHANGED (nonterminating variants), so 'dropped EQUIVALENT gets highest score' is vacuous; restoring a dropped CHANGED row also restores its matched EQUIVALENT partner (frozen score used). Worst-case lower CI bound is the figure to quote."
    (REPO / "artifacts/readiness/P3_3c_dropped_pairs.json").write_text(json.dumps(res, indent=1) + "\n")
    f = lambda d: f"{d['auroc']:.4f} [{d['ci'][0]:.3f}, {d['ci'][1]:.3f}]"
    L = ["# P3.3c V10 dropped non-terminating pairs: bounds (EXPLORATORY)", "", "Script experiments/readiness/p3_3c_dropped_pairs.py; artifact artifacts/readiness/P3_3c_dropped_pairs.json. SBG V5, cluster bootstrap seed 42, 2000 resamples.", "",
         f"Rows 644; evaluated 641; headline population 638. Dropped: {', '.join(d['pair_id'] + ' (' + d['relation'] + ', ' + str(d['failure']) + ')' for d in base['dropped'])}.", "",
         "| case | pairs | AUROC [95% CI] |", "|---|---:|---|", f"| headline (as frozen) | 638 | {f(res['headline_638'])} |"]
    for k in ("worst_case_below_all", "worst_case_tie_at_0", "best_case_above_all", "best_case_tie_at_1"):
        L.append(f"| {k} (dropped CHANGED score {res[k]['assigned_score_to_3_dropped_CHANGED']}) | {res[k]['n_pairs']} | {f(res[k])} |")
    (REPO / "reports/readiness/tables/P3_3c_dropped_pairs.md").write_text("\n".join(L) + "\n")
    print(json.dumps(res, indent=1))
main()
