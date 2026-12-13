#!/usr/bin/env python3.13
"""Phase 3.3e: ONE stated QuixBugs reporting rule, with the table that implements it.

RULE (stated once, applies to every document): The canonical-input QuixBugs AUROC (SBG V5 0.388, protocol-synthesised inputs, all 152 pairs
evaluated) is the PRIMARY QuixBugs result.  The declared-input AUROC (SBG V5 0.7022) is never quoted without it: it is always reported
alongside the canonical result AND with its evaluated-pair count (99 of 152 pairs evaluated; 53 not evaluated), and it is a secondary,
different-regime figure on a subset, not a replacement for the canonical result.

Reads artifacts/final/pairs_quixbugs_{canonical,declared}_output_free_v7.jsonl (frozen); sbg.statistics.auroc and evaluate_v9.ci
(program-cluster bootstrap, seed 42, 2000 resamples).  Clusters = base program."""
from __future__ import annotations
import json, pathlib, sys, collections
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final"))
import evaluate_v9 as e                         # noqa: E402
from sbg.statistics import auroc                # noqa: E402

RULE = ("The canonical-input AUROC (0.388) is the primary QuixBugs result; the declared-input AUROC (0.7022) is always reported alongside it, "
        "with its evaluated-pair count (99 of 152).")

def regime(name):
    rows = e.jl(e.ART / f"pairs_quixbugs_{name}_output_free_v7.jsonl")
    ev = [r for r in rows if r["evaluated"]]
    out = {"file": f"artifacts/final/pairs_quixbugs_{name}_output_free_v7.jsonl", "pairs_total": len(rows), "pairs_evaluated": len(ev),
           "pairs_not_evaluated": len(rows) - len(ev), "not_evaluated_by_kind": dict(collections.Counter(r["pair_kind"] for r in rows if not r["evaluated"])),
           "n_changed_evaluated": sum(r["label"] for r in ev), "n_equivalent_evaluated": sum(1 - r["label"] for r in ev),
           "n_programs_evaluated": len({r["base_id"] for r in ev})}
    for p in ("sbg_v5", "call_count", "exception_fraction", "coverage_size", "static_ast", "static_token"):
        s = [r["scores"][p] for r in ev]; y = [r["label"] for r in ev]; c = [r["base_id"] for r in ev]
        out[p] = {"auroc": round(auroc(s, y), 6), "ci": e.ci(s, y, c)}
    return out

def main():
    res = {"label": "primary QuixBugs result (canonical) + secondary declared; frozen files, no tuning", "rule": RULE,
           "canonical": regime("canonical"), "declared": regime("declared")}
    (REPO / "artifacts/readiness/P3_quixbugs_rule.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# P3 QuixBugs reporting rule", "", f"Rule: {RULE}", "", "Script experiments/readiness/p3_3e_quixbugs_rule.py; artifact artifacts/readiness/P3_quixbugs_rule.json. Program-cluster bootstrap, seed 42, 2000 resamples.", "",
         "| regime | role | pairs evaluated / total | CHANGED / EQUIVALENT evaluated | programs | SBG V5 AUROC [95% CI] |", "|---|---|---|---|---|---|"]
    for n, role in (("canonical", "PRIMARY"), ("declared", "secondary, alongside")):
        d = res[n]; a = d["sbg_v5"]
        L.append(f"| {n} | {role} | {d['pairs_evaluated']} / {d['pairs_total']} | {d['n_changed_evaluated']} / {d['n_equivalent_evaluated']} | {d['n_programs_evaluated']} | {a['auroc']:.4f} [{a['ci'][0]:.3f}, {a['ci'][1]:.3f}] |")
    (REPO / "reports/readiness/tables/P3_quixbugs_rule.md").write_text("\n".join(L) + "\n")
    print(json.dumps({k: (v if k != "rule" else v) for k, v in res.items()}, indent=1))
main()
