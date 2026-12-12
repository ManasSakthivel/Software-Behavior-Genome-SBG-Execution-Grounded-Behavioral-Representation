#!/usr/bin/env python3
"""P2.1 (EXPLORATORY, not preregistered): unified baseline table on IDENTICAL pairs, V9c-val and V10.

Run:  PYTHONHASHSEED=0 experiments/readiness/.venv_rf/bin/python experiments/readiness/p2_1_baselines.py
Reads frozen artifacts only.  Reuses frozen helpers: sprint_common (populations), evaluate_v9 (ci/delta/vec/load/matched_complete),
sbg.statistics (auroc, cluster_bootstrap_ci, paired_cluster_bootstrap_delta; program-cluster, seed 42, 2000 resamples),
fit_weights (frozen logistic), static_baselines (token/AST distances), edit_size_analysis (edit size).
New here (no frozen implementation existed): random forest (scikit-learn), tuned logistic (scikit-learn), M_X for V9c.
Tuning: development programs only (v9c train + dev), leave-program-group-out 5-fold CV (fold = sorted-program-index % 5),
identical folds and identical budget (6 configs) for every tuned method.  The scored sets (V9c-val, V10) are never used for fitting/selection.
"""
from __future__ import annotations

import collections, hashlib, json, pathlib, sys, time, platform
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "experiments" / "final"))
sys.path.insert(0, str(REPO))
import sprint_common as C
import evaluate_v9 as e
from sbg.statistics import auroc
import numpy as np, sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

SEED = 42
FEATS = {"X": ["exception_fraction", "call_count", "coverage_size"], "EX": ["edit", "exception_fraction", "call_count", "coverage_size"]}
RF_GRID = [dict(max_depth=d, min_samples_leaf=l) for d, l in [(3, 5), (5, 5), (None, 5), (5, 20), (None, 20), (None, 1)]]
LR_GRID = [dict(C=c) for c in (0.01, 0.1, 1.0, 10.0, 100.0, 1000.0)]
assert len(RF_GRID) == len(LR_GRID)


def mk(kind, hp):
    if kind == "RF":
        return RandomForestClassifier(n_estimators=300, random_state=SEED, n_jobs=1, **hp)
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, **hp))


def XY(rows, f):
    return np.array([[r["scores"][k] for k in f] for r in rows], float), np.array([r["label"] for r in rows])


def cv_auroc(kind, hp, rows, f, folds):
    oof = [None] * len(rows)
    for k in range(5):
        tr = [i for i, g in enumerate(folds) if g != k]; te = [i for i, g in enumerate(folds) if g == k]
        X, y = XY([rows[i] for i in tr], f); m = mk(kind, hp).fit(X, y)
        p = m.predict_proba(XY([rows[i] for i in te], f)[0])[:, 1]
        for i, v in zip(te, p):
            oof[i] = float(v)
    return auroc(oof, [r["label"] for r in rows])


def main():
    t0 = time.time()
    dev = []
    for sp in ("train", "dev"):
        dev += e.matched_complete(e.load("v9c", sp))
    progs = sorted({r["base_id"] for r in dev}); pidx = {p: i for i, p in enumerate(progs)}
    folds = [pidx[r["base_id"]] % 5 for r in dev]
    tuning = {"pool": f"v9c train+dev matched-complete: {len(dev)} pairs, {len(progs)} programs", "folds": "program index % 5", "n_configs_each": len(RF_GRID)}
    fitted = {}
    for kind, grid in (("RF", RF_GRID), ("LR", LR_GRID)):
        for fs, f in FEATS.items():
            res = [(cv_auroc(kind, hp, dev, f, folds), hp) for hp in grid]
            best = max(range(len(res)), key=lambda i: (round(res[i][0], 12), -i))
            X, y = XY(dev, f)
            fitted[(kind, fs)] = mk(kind, res[best][1]).fit(X, y)
            tuning[f"{kind}_{fs}"] = {"grid_cv_auroc": [{"hp": h, "cv_auroc": round(a, 6)} for a, h in res], "chosen": res[best][1]}
            print("tuned", kind, fs, res[best], round(time.time() - t0), "s", flush=True)

    out = {"artifact": "P2_1_baselines", "status": "EXPLORATORY (not preregistered); no frozen threshold/protocol changed",
           "env": {"python": platform.python_version(), "sklearn": sklearn.__version__, "numpy": np.__version__, "PYTHONHASHSEED": "0 required"},
           "bootstrap": "program-cluster percentile, seed 42, 2000 resamples (evaluate_v9.ci / evaluate_v9.delta -> sbg.statistics)",
           "tuning": tuning, "datasets": {}}
    for name, pop in (("V9c-val", C.load_v9c_population("val")), ("V10", C.load_v10_population()[0])):
        for r in pop:
            sc = r["scores"]
            for (kind, fs), m in fitted.items():
                sc[f"{kind}_{fs}"] = 0.0
            for kind, fs in fitted:
                X, _ = XY([r], FEATS[fs]); sc[f"{kind}_{fs}"] = float(fitted[(kind, fs)].predict_proba(X)[0, 1])
        if "M_X" not in pop[0]["scores"]:   # V9 frozen models lack X: fit with the frozen recipe on v9c train only
            tr = e.matched_complete(e.load("v9c", "train"))
            mx = {"features": FEATS["X"], **e.fit_logistic([[r["scores"][f] for f in FEATS["X"]] for r in tr], [r["label"] for r in tr])}
            for r in pop:
                r["scores"]["M_X"] = e.lin_score(mx, mx["features"], r["scores"])
        for r in pop:
            r["scores"]["edit_reversed"] = -r["scores"]["edit"]
        methods = [("edit_size_forward", "edit"), ("edit_size_reversed", "edit_reversed"), ("M_X_frozen_logistic", "M_X"), ("M_EX_frozen_logistic", "M_EX"),
                   ("M_X_tuned_logistic", "LR_X"), ("M_EX_tuned_logistic", "LR_EX"), ("RF_X_tuned", "RF_X"), ("RF_EX_tuned", "RF_EX"),
                   ("token_bag", "static_token"), ("structural_AST_distance", "static_ast"), ("SBG_V5_state_only", "sbg_state"), ("SBG_V5", "sbg_v5")]
        y = [r["label"] for r in pop]
        ref = e.vec(pop, "sbg_v5")
        tab = {}
        for label, p in methods:
            s, yy, cc = e.vec(pop, p)
            row = {"score_key": p, "auroc": round(auroc(s, yy), 6), "ci95": e.ci(s, yy, cc)}
            if p != "sbg_v5":
                d = e.delta(ref, (s, yy, cc)); row["sbg_v5_minus_this"] = {k: d[k] for k in ("delta", "ci_lower", "ci_upper", "p_two_sided")}
            tab[label] = row
            print(name, label, row["auroc"], row.get("sbg_v5_minus_this", {}).get("delta"), flush=True)
        out["datasets"][name] = {"n_pairs": len(pop), "n_programs": len({r["base_id"] for r in pop}), "n_changed": sum(y),
                                 "pair_id_sha256": hashlib.sha256("\n".join(sorted(r["pair_id"] for r in pop)).encode()).hexdigest(),
                                 "methods": tab, "SBG_V5_minus_RF_EX": tab["RF_EX_tuned"]["sbg_v5_minus_this"]}
    out["runtime_seconds"] = round(time.time() - t0)
    (REPO / "artifacts/readiness/P2_1_baselines.json").write_text(json.dumps(out, indent=2) + "\n")
    L = ["# P2.1 unified baselines (EXPLORATORY, not preregistered)", "",
         "Identical pairs per dataset; program-cluster bootstrap (seed 42, 2000). Delta = AUROC(SBG V5) minus method. Source: artifacts/readiness/P2_1_baselines.json.", ""]
    for name, d in out["datasets"].items():
        L += [f"## {name}: {d['n_pairs']} pairs, {d['n_programs']} programs", "", "| Method | AUROC | 95% CI | SBG V5 minus method [95% CI] | p |", "|---|---|---|---|---|"]
        for k, v in d["methods"].items():
            dd = v.get("sbg_v5_minus_this")
            L.append(f"| {k} | {v['auroc']:.4f} | [{v['ci95'][0]:.4f}, {v['ci95'][1]:.4f}] | " + (f"{dd['delta']:+.4f} [{dd['ci_lower']:+.4f}, {dd['ci_upper']:+.4f}] | {dd['p_two_sided']:.3f} |" if dd else "reference | |"))
        L.append("")
    (REPO / "reports/readiness/tables/P2_1_baselines.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
