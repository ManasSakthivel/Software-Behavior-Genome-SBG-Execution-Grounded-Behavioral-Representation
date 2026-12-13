#!/usr/bin/env python3
"""Phase 4 Amendment 1: fit the development-only tuned random forests NOW, export them to stdlib-only JSON, verify bit-for-bit agreement with scikit-learn on V10.

Run (Mac, needs scikit-learn):  PYTHONHASHSEED=0 experiments/readiness/.venv_rf/bin/python experiments/readiness/p4_export_forest.py
Training set, folds, grid, tuning rule and seeds are those of experiments/readiness/p2_1_baselines.py (imported, not copied): v9c train+dev matched-complete pairs,
leave-program-group-out 5-fold CV (fold = sorted program index % 5), 6-config grid, 300 trees, random_state 42.  Nothing from V10 or benchmark/independent is used for fitting
or selection; V10 is used only to check that the exported forest predicts identically to the scikit-learn model.
Outputs: benchmark/independent/FOREST_RF.json (trees; no predictor-score keys) and artifacts/readiness/P4_FOREST_EXPORT.json (verification record).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import platform
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "experiments" / "readiness"))
sys.path.insert(0, str(REPO / "experiments" / "final"))
sys.path.insert(0, str(REPO))
import p2_1_baselines as B                        # noqa: E402  (tuning code reused unchanged)
import p4_forest_predict as fp                    # noqa: E402
import sprint_common as C                         # noqa: E402
import evaluate_v9 as e                           # noqa: E402
import sklearn                                    # noqa: E402
from sbg.statistics import auroc                  # noqa: E402

OUT = REPO / "benchmark" / "independent" / "FOREST_RF.json"
REC = REPO / "artifacts" / "readiness" / "P4_FOREST_EXPORT.json"


def export_tree(est) -> dict:
    t = est.tree_
    v = t.value[:, 0, :]
    p1 = [float(v[i, 1] / v[i].sum()) for i in range(t.node_count)]          # same division as sklearn predict_proba
    return {"left": [int(x) for x in t.children_left], "right": [int(x) for x in t.children_right],
            "feature": [int(x) for x in t.feature], "threshold": [float(x) for x in t.threshold], "p1": p1}


def main():
    dev = []
    for sp in ("train", "dev"):
        dev += e.matched_complete(e.load("v9c", sp))
    progs = sorted({r["base_id"] for r in dev})
    pidx = {p: i for i, p in enumerate(progs)}
    folds = [pidx[r["base_id"]] % 5 for r in dev]
    doc = {"artifact": "P4_FOREST_RF", "note": "stdlib-only export of scikit-learn RandomForestClassifier (class-1 leaf fraction); evaluate with p4_forest_predict.forest_p1",
           "sklearn": sklearn.__version__, "n_dev_pairs": len(dev), "n_dev_programs": len(progs), "forests": {}}
    rec = {"artifact": "P4_FOREST_EXPORT", "python": platform.python_version(), "sklearn": sklearn.__version__, "training_pool": f"v9c train+dev matched-complete: {len(dev)} pairs, {len(progs)} programs",
           "forests": {}}
    p21 = json.loads((REPO / "artifacts/readiness/P2_1_baselines.json").read_text())["tuning"]
    v10 = C.load_v10_population()[0]
    for fs in ("X", "EX"):
        f = B.FEATS[fs]
        res = [(B.cv_auroc("RF", hp, dev, f, folds), hp) for hp in B.RF_GRID]
        best = max(range(len(res)), key=lambda i: (round(res[i][0], 12), -i))
        X, y = B.XY(dev, f)
        m = B.mk("RF", res[best][1]).fit(X, y)
        assert list(m.classes_) == [0, 1]
        forest = {"feature_order_csv": ",".join(f), "chosen_hyperparameters": res[best][1], "n_estimators": len(m.estimators_), "trees": [export_tree(t) for t in m.estimators_]}
        doc["forests"][f"RF_{fs}"] = forest
        # verification on V10 (sklearn vs pure python)
        Xv = B.XY(v10, f)[0]
        sk = m.predict_proba(Xv)[:, 1]
        py = [fp.forest_p1(forest, list(map(float, row))) for row in Xv]
        maxdiff = max(abs(float(a) - b) for a, b in zip(sk, py))
        exact = sum(1 for a, b in zip(sk, py) if float(a) == b)
        yy = [r["label"] for r in v10]
        rec["forests"][f"RF_{fs}"] = {
            "features": f, "chosen": res[best][1], "p2_1_chosen": p21[f"RF_{fs}"]["chosen"], "chosen_matches_p2_1": res[best][1] == p21[f"RF_{fs}"]["chosen"],
            "grid_cv_auroc": [{"hp": h, "cv_auroc": round(a, 6)} for a, h in res], "n_v10_pairs_checked": len(py), "max_abs_diff_proba": maxdiff,
            "n_bitwise_identical": exact, "auroc_sklearn_v10": round(auroc([float(v) for v in sk], yy), 6), "auroc_pure_python_v10": round(auroc(py, yy), 6),
            "identical_rank_order": all((float(sk[i]) < float(sk[j])) == (py[i] < py[j]) and (float(sk[i]) == float(sk[j])) == (py[i] == py[j])
                                        for i in range(0, len(py), 7) for j in range(0, len(py), 11))}
        print(fs, rec["forests"][f"RF_{fs}"]["chosen"], "maxdiff", maxdiff, "bitwise", exact, "/", len(py), flush=True)
    OUT.write_text(json.dumps(doc, separators=(",", ":")) + "\n")
    rec["forest_json_sha256"] = hashlib.sha256(OUT.read_bytes()).hexdigest()
    rec["forest_json_bytes"] = OUT.stat().st_size
    REC.write_text(json.dumps(rec, indent=1) + "\n")
    print("wrote", OUT, rec["forest_json_sha256"])


if __name__ == "__main__":
    main()
