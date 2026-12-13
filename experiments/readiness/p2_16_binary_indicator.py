#!/usr/bin/env python3.13
"""Phase 8 follow-up (red-team R3), EXPLORATORY: how much of the SBG V5 AUROC is carried by 'did the trace change at all'?
Computes, with the frozen helpers (sbg.statistics.auroc, evaluate_v9.ci: program-cluster bootstrap seed 42, 2000 resamples):
  (1) AUROC of the binary indicator 1[sbg_v5 > 0] on V10 and V9c-val;
  (2) the mean over programs of the within-program AUROC (programs with both classes), V10 and V9c-val.
Writes artifacts/readiness/P2_16_binary_indicator.json. Same populations as P2_4 (load_v10, load_val)."""
from __future__ import annotations
import json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final")); sys.path.insert(0, str(REPO / "experiments" / "readiness"))
import evaluate_v9 as e                    # noqa: E402
from sbg.statistics import auroc           # noqa: E402
from p2_3_ablation import load_val, load_v10   # noqa: E402
rnd = lambda x: round(x, 6)

def one(pop):
    s, y, c = e.vec(pop, "sbg_v5")
    b = [1.0 if v > 0 else 0.0 for v in s]
    per = {}
    for v, l, g in zip(s, y, c):
        per.setdefault(g, ([], []))[0].append(v); per[g][1].append(l)
    aucs = [auroc(v, l) for v, l in per.values() if 0 < sum(l) < len(l)]
    return {"n_pairs": len(pop), "n_programs": len(per),
            "sbg_v5_pooled_auroc": rnd(auroc(s, y)),
            "binary_indicator_score_gt_0": {"auroc": rnd(auroc(b, y)), "ci": e.ci(b, y, c)},
            "mean_within_program_auroc": {"value": rnd(sum(aucs) / len(aucs)), "n_programs_with_both_classes": len(aucs)}}

def main():
    out = {"label": "EXPLORATORY (red-team follow-up)", "V10": one(load_v10()), "V9c_val": one(load_val())}
    (REPO / "artifacts/readiness/P2_16_binary_indicator.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
main()
