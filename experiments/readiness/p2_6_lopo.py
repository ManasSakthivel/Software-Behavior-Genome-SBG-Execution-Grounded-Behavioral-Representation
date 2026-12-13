#!/usr/bin/env python3
"""Phase 2.6 -- EXPLORATORY leave-one-program-out (LOPO) stability of every FITTED choice in the frozen pipeline, plus a table of every frozen choice.
Stages (stdlib only, PYTHONHASHSEED=0 python3.13 -B):
  python3.13 -B experiments/readiness/p2_6_lopo.py fits 0   &   ... fits 1     # two processes; each writes artifacts/readiness/P2_6_fits_shard{0,1}.json (checkpointed, resumable)
  python3.13 -B experiments/readiness/p2_6_lopo.py report                       # merges shards -> artifacts/readiness/P2_6_LOPO.json, reports/readiness/tables/P2_6_LOPO.md
Rules obeyed: refits use the FROZEN procedures by import (evaluate_v9.fit_logistic/lin_score via fit_weights, fit_weights.valid_rows,
derive_threshold.valid_dev_rows/youden, evaluate_v4_dev.youden_threshold) on DEVELOPMENT data only: v9c TRAIN (46 programs; fits V10 combiners
and V10 thresholds), v6 TRAIN (28 programs; fit_weights M1/M2) and v6 DEV (9 programs; tau*; M0/M1/M2 selection).  V10 is never used to
fit anything: it is only SCORED by each leave-one-out refit.  No v6/v8 test split is read.  No frozen file is written.
Fold statistic notes: per-fold V10 deltas are POINT estimates (no per-fold bootstrap); CIs shown are frozen cluster-bootstrap (seed 42, 2000) on pooled out-of-fold scores.
"""
import collections, json, math, pathlib, sys, time
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from p2_5_edit_size import v10_population, e, v10, REPO, sha, auroc        # noqa: E402  (loader + frozen modules)
import evaluate_v4_dev as d4                                              # noqa: E402
import fit_weights as fw                                                  # noqa: E402
import derive_threshold as dt                                             # noqa: E402
from sbg.statistics import cluster_bootstrap_ci                           # noqa: E402

ART = REPO / "artifacts" / "readiness"
SHARD = lambda i: ART / f"P2_6_fits_shard{i}.json"                        # noqa: E731
OUT = ART / "P2_6_LOPO.json"
TAB = REPO / "reports" / "readiness" / "tables" / "P2_6_LOPO.md"
V9C_MODELS = ["E", "EX", "E+V5", "EX+V5"]           # H2 (E+V5 vs E) and H4 (EX+V5 vs EX) families only


def v9c_train():
    return d4.population("train")[1]


def tasks():
    tr = v9c_train()
    progs = sorted({r["base_id"] for r in tr})
    t = [("v9c", m, None) for m in V9C_MODELS] + [("v6", m, None) for m in ("M1", "M2")]
    t += [("v9c", m, p) for p in progs for m in V9C_MODELS]
    t += [("v6", m, p) for p in sorted({r["base_id"] for r in fw.valid_rows("train")}) for m in ("M1", "M2")]
    return t


def fit_task(kind, model, held, data):
    rows = data[kind]
    train = [r for r in rows if r["base_id"] != held]
    feats = d4.MODELS[model] if kind == "v9c" else fw.MODELS[model]
    y = [r["label"] for r in train]
    m = e.fit_logistic([[r["scores"][f] for f in feats] for r in train], y)
    res = {"kind": kind, "model": model, "held_out": held, "features": feats, "n_train": len(train), "n_train_programs": len({r["base_id"] for r in train}), "fit": m}
    sc = [e.lin_score(m, feats, r["scores"]) for r in train]
    if kind == "v9c":
        res["threshold_youden_train_fold"] = d4.youden_threshold(sc, y)
    ho = [r for r in rows if r["base_id"] == held]
    if ho:
        res["oof"] = [[r["label"], e.lin_score(m, feats, r["scores"])] for r in ho]
    return res


def stage_fits(i):
    data = {"v9c": v9c_train(), "v6": fw.valid_rows("train")}
    allt = tasks()
    mine = [t for k, t in enumerate(allt) if k % 2 == i]
    done = json.loads(SHARD(i).read_text()) if SHARD(i).exists() else {}
    t0 = time.time()
    for t in mine:
        key = "|".join(str(x) for x in t)
        if key in done:
            continue
        done[key] = fit_task(*t, data)
        SHARD(i).write_text(json.dumps(done))
        print(f"shard{i} {len(done)}/{len(mine)} {key} {time.time()-t0:.0f}s", flush=True)


def rng_range(v):
    return {"min": round(min(v), 6), "max": round(max(v), 6), "mean": round(sum(v) / len(v), 6), "n": len(v)}


def main_report():
    t0 = time.time()
    fits = {}
    for i in (0, 1):
        fits.update(json.loads(SHARD(i).read_text()))
    assert len(fits) == len(tasks()), (len(fits), len(tasks()))
    F = lambda kind, model, held: fits[f"{kind}|{model}|{held}"]        # noqa: E731
    frozen_v10 = json.loads(v10.MODELS.read_text())
    frozen_w = json.loads((REPO / "artifacts/final/WEIGHT_FITTING.json").read_text())
    out = {"artifact": "P2_6_LOPO", "status": "EXPLORATORY (post-hoc sensitivity; refits only inside this script; no frozen weight/threshold altered)", "seed": 42}
    # ---- reproduction of frozen fits (full data) ----
    rep = {}
    for m in V9C_MODELS:
        a, b = F("v9c", m, None)["fit"], frozen_v10["models"][m]
        rep[f"V10_MODELS_FROZEN.{m}"] = all(a[k] == b[k] for k in a)
    for m in ("M1", "M2"):
        a, b = F("v6", m, None)["fit"], frozen_w["models"][m]
        rep[f"WEIGHT_FITTING.{m}"] = all(a[k] == b[k] for k in a)
    out["reproduction_of_frozen_fits_full_data_exact_match"] = rep
    assert all(rep.values()), rep
    # ---- A. v9c-train LOPO (V10 combiners, thresholds) scored on V10 ----
    pop, models, thr = v10_population()
    tr = v9c_train()
    progs = sorted({r["base_id"] for r in tr})
    y10 = [r["label"] for r in pop]
    cl10 = [r["base_id"] for r in pop]
    feats = d4.MODELS
    def v10_scores(model, fitd):
        return [e.lin_score(fitd, feats[model], r["scores"]) for r in pop]
    full = {m: auroc(v10_scores(m, F("v9c", m, None)["fit"]), y10) for m in V9C_MODELS}
    folds = []
    for p in progs:
        sc = {m: v10_scores(m, F("v9c", m, p)["fit"]) for m in V9C_MODELS}
        au = {m: auroc(sc[m], y10) for m in V9C_MODELS}
        sen_spe = {}
        for m in ("EX", "EX+V5"):
            t = F("v9c", m, p)["threshold_youden_train_fold"]
            sen_spe[m] = d4.sens_spec(sc[m], y10, t) + (t,)
        folds.append({"held_out": p, "auroc_v10": {m: round(v, 6) for m, v in au.items()},
                      "H2_point_delta": round(au["E+V5"] - au["E"], 6), "H4_point_delta": round(au["EX+V5"] - au["EX"], 6),
                      "v10_sens_spec_at_fold_threshold": {m: {"sens": v[0], "spec": v[1], "thr": v[2]} for m, v in sen_spe.items()}})
    # sbg_v5 Youden threshold per held-out program (train distances only), applied to V10
    sv = [r["scores"]["sbg_v5"] for r in tr]; ly = [r["label"] for r in tr]
    thr_v5 = []
    for p in progs:
        idx = [k for k, r in enumerate(tr) if r["base_id"] != p]
        t = d4.youden_threshold([sv[k] for k in idx], [ly[k] for k in idx])
        s10 = [r["scores"]["sbg_v5"] for r in pop]
        thr_v5.append({"held_out": p, "threshold": t, "v10_sens_spec": dict(zip(("sens", "spec"), d4.sens_spec(s10, y10, t)))})
    full_thr = frozen_v10["thresholds_youden_train"]["sbg_v5"]
    out["A_v9c_train_LOPO_scored_on_V10"] = {
        "what": "46 folds: drop one v9c-train program, refit the 4 logistic combiners (frozen procedure), score V10 (638 pairs, 19 programs). V10 never fitted.",
        "full_fit_V10_auroc": {m: round(v, 6) for m, v in full.items()},
        "full_fit_H4_point_delta": round(full["EX+V5"] - full["EX"], 6), "frozen_H4_delta_in_V10_JSON": 0.006299,
        "per_fold": folds,
        "V10_auroc_range_over_folds": {m: rng_range([f["auroc_v10"][m] for f in folds]) for m in V9C_MODELS},
        "H2_point_delta_range": rng_range([f["H2_point_delta"] for f in folds]),
        "H4_point_delta_range": rng_range([f["H4_point_delta"] for f in folds]),
        "H4_folds_with_positive_delta": sum(1 for f in folds if f["H4_point_delta"] > 0),
        "sbg_v5_youden_threshold": {"frozen_full_train": full_thr, "frozen_matches_recomputed": d4.youden_threshold(sv, ly) == full_thr,
                                    "per_fold": thr_v5, "range": rng_range([x["threshold"] for x in thr_v5]),
                                    "v10_sens_range": rng_range([x["v10_sens_spec"]["sens"] for x in thr_v5]), "v10_spec_range": rng_range([x["v10_sens_spec"]["spec"] for x in thr_v5])}}
    # out-of-fold pooled (held-out v9c-train programs) -> dev-side analogue of H2/H4
    oof = {m: [] for m in V9C_MODELS}
    for p in progs:
        for m in V9C_MODELS:
            for k, (lab, s) in enumerate(F("v9c", m, p)["oof"]):
                oof[m].append((p, lab, s))
    ya = [x[1] for x in oof["E"]]; ca = [x[0] for x in oof["E"]]
    oo = {}
    for m in V9C_MODELS:
        s = [x[2] for x in oof[m]]
        lo, hi, _ = cluster_bootstrap_ci(s, ya, ca, n_bootstrap=2000, seed=42)
        oo[m] = {"auroc": round(auroc(s, ya), 6), "ci95": [lo, hi]}
    dl = lambda a, b: e.delta(([x[2] for x in oof[a]], ya, ca), ([x[2] for x in oof[b]], ya, ca))   # noqa: E731
    out["A_v9c_train_out_of_fold_pooled"] = {"n_pairs": len(ya), "n_programs": len(progs), "auroc": oo, "H2_analogue_E+V5_minus_E": dl("E+V5", "E"), "H4_analogue_EX+V5_minus_EX": dl("EX+V5", "EX"),
        "caveat": "pooled logits come from 46 different refits; pooled AUROC mixes fold calibration"}
    # ---- B. v6 train LOPO: M1/M2 weights, selection on dev ----
    v6tr, v6dev = fw.valid_rows("train"), fw.valid_rows("dev")
    p6 = sorted({r["base_id"] for r in v6tr})
    ydev = [r["label"] for r in v6dev]
    m0dev = auroc([r["scores"]["sbg_v5"] for r in v6dev], ydev)
    B = []
    for p in p6:
        ent = {"held_out": p, "dev_auroc": {"M0": round(m0dev, 6)}}
        for m in ("M1", "M2"):
            f = F("v6", m, p)
            ent["dev_auroc"][m] = round(auroc([e.lin_score(f["fit"], fw.MODELS[m], r["scores"]) for r in v6dev], ydev), 6)
            ent[f"weights_{m}"] = f["fit"]["weights_standardised"]
        ent["chosen_on_dev"] = max(("M0", "M1", "M2"), key=lambda m: (ent["dev_auroc"][m], -("M0", "M1", "M2").index(m)))
        B.append(ent)
    fullw = {m: F("v6", m, None)["fit"]["weights_standardised"] for m in ("M1", "M2")}
    wr = {m: [{"feature": fw.MODELS[m][j], "full_fit": fullw[m][j], "lopo_min": round(min(b[f"weights_{m}"][j] for b in B), 6), "lopo_max": round(max(b[f"weights_{m}"][j] for b in B), 6),
               "sign_changes_in_any_fold": any((b[f"weights_{m}"][j] > 0) != (fullw[m][j] > 0) for b in B)} for j in range(len(fw.MODELS[m]))] for m in ("M1", "M2")}
    o6 = {}
    ytr = [r["label"] for r in v6tr]; ctr = [r["base_id"] for r in v6tr]
    sc0 = [r["scores"]["sbg_v5"] for r in v6tr]
    lo, hi, _ = cluster_bootstrap_ci(sc0, ytr, ctr, n_bootstrap=2000, seed=42)
    o6["M0"] = {"auroc": round(auroc(sc0, ytr), 6), "ci95": [lo, hi]}
    for m in ("M1", "M2"):
        pr = {p: [] for p in p6}
        rows_o = []
        for p in p6:
            for (lab, s), r in zip(F("v6", m, p)["oof"], [r for r in v6tr if r["base_id"] == p]):
                rows_o.append((p, lab, s))
        s = [x[2] for x in rows_o]; yy = [x[1] for x in rows_o]; cc = [x[0] for x in rows_o]
        lo, hi, _ = cluster_bootstrap_ci(s, yy, cc, n_bootstrap=2000, seed=42)
        o6[m] = {"auroc": round(auroc(s, yy), 6), "ci95": [lo, hi]}
    out["B_v6_train_LOPO_weights_M1_M2"] = {
        "what": "28 folds on v6 TRAIN valid pairs (1033 pairs); refit M1 (3 features) and M2 (9 features) with fit_weights.fit_logistic; evaluate on v6 DEV (345 pairs, 9 programs); apply the frozen dev-selection rule. M0 = fixed V5 weights (0.50/0.25/0.25), never fitted.",
        "frozen_chosen_on_dev": frozen_w["chosen_on_dev"], "frozen_dev_auroc": {m: frozen_w["models"][m]["dev_auroc"] for m in ("M0", "M1", "M2")},
        "weights_full_fit_vs_lopo_range": wr,
        "dev_auroc_range": {m: rng_range([b["dev_auroc"][m] for b in B]) for m in ("M0", "M1", "M2")},
        "chosen_on_dev_counts": dict(collections.Counter(b["chosen_on_dev"] for b in B)), "per_fold": B,
        "train_out_of_fold_pooled_auroc": o6,
        "note": "V10 is not scored by M1/M2: V10 uses sbg_v5 (fixed weights) and the v9c-train combiners in section A."}
    # ---- C. tau* LOPO on v6 dev ----
    devrows = dt.valid_dev_rows()
    pts = [(r["scores"]["sbg_v5"], r["label"], r["base_id"]) for r in devrows]
    tau_full = dt.youden([(d, y) for d, y, _ in pts])
    frozen_tau = json.loads((REPO / "artifacts/final/THRESHOLD_FROZEN.json").read_text())
    dprogs = sorted({b for _, _, b in pts})
    s10 = [r["scores"]["sbg_v5"] for r in pop]
    C, tp = [], [0, 0, 0, 0]
    for p in dprogs:
        tau, j, tpr, fpr = dt.youden([(d, y) for d, y, b in pts if b != p])
        ho = [(d, y) for d, y, b in pts if b == p]
        P_ = sum(y for _, y in ho); N_ = len(ho) - P_
        hp = sum(1 for d, y in ho if y and d > tau); hn = sum(1 for d, y in ho if not y and d > tau)
        tp[0] += hp; tp[1] += P_; tp[2] += hn; tp[3] += N_
        sens = sum(1 for s, y in zip(s10, y10) if y and s > tau) / sum(y10); fpr10 = sum(1 for s, y in zip(s10, y10) if not y and s > tau) / (len(y10) - sum(y10))
        C.append({"held_out": p, "tau": round(tau, 6), "train_J": round(j, 6), "heldout_n": len(ho), "heldout_tpr": None if not P_ else round(hp / P_, 4), "heldout_fpr": None if not N_ else round(hn / N_, 4),
                  "v10_tpr": round(sens, 4), "v10_fpr": round(fpr10, 4)})
    tf = frozen_tau["tau_star"]
    out["C_tau_star_LOPO_v6_dev"] = {
        "what": "9 folds: re-run derive_threshold.youden on v6 DEV valid pairs leaving one program out (detected iff d > tau). tau applied to V10 sbg_v5 for context only (protocol differs: v7 dev vs v8 V10 scoring).",
        "frozen_tau_star": tf, "recomputed_full_dev_tau": round(tau_full[0], 6), "recomputed_matches_frozen": round(tau_full[0], 6) == tf,
        "frozen_bootstrap_diag_p2_5_p97_5": [frozen_tau["stability_diagnostic_not_used_for_selection"]["tau_p2_5"], frozen_tau["stability_diagnostic_not_used_for_selection"]["tau_p97_5"]],
        "per_fold": C, "tau_range": rng_range([c["tau"] for c in C]),
        "pooled_heldout_tpr": round(tp[0] / tp[1], 4), "pooled_heldout_fpr": round(tp[2] / tp[3], 4), "in_sample_tpr_fpr": [frozen_tau["dev_operating_point"]["tpr"], frozen_tau["dev_operating_point"]["fpr"]],
        "v10_tpr_range": rng_range([c["v10_tpr"] for c in C]), "v10_fpr_range": rng_range([c["v10_fpr"] for c in C]),
        "v10_tpr_fpr_at_frozen_tau": [round(sum(1 for s, y in zip(s10, y10) if y and s > tf) / sum(y10), 4), round(sum(1 for s, y in zip(s10, y10) if not y and s > tf) / (len(y10) - sum(y10)), 4)]}
    # ---- D. no-refit leave-one-cluster-out on V10 (STATISTICAL_PROTOCOL s3) ----
    D = []
    for p in sorted(set(cl10)):
        sub = [r for r in pop if r["base_id"] != p]
        ys = [r["label"] for r in sub]
        a = {k: auroc([r["scores"][k] for r in sub], ys) for k in ("sbg_v5", "edit", "M_EX", "M_EX+V5", "M_E", "M_E+V5")}
        D.append({"left_out": p, **{k: round(v, 6) for k, v in a.items()}, "H4_point_delta": round(a["M_EX+V5"] - a["M_EX"], 6)})
    out["D_V10_leave_one_cluster_out_no_refit"] = {"per_fold": D, **{f"{k}_range": rng_range([d[k] for d in D]) for k in ("sbg_v5", "edit", "M_EX", "M_EX+V5", "H4_point_delta")}}
    out["E_frozen_choices"] = frozen_choices_table(frozen_v10, frozen_w, frozen_tau)
    out["runtime_seconds_report_stage"] = round(time.time() - t0, 1)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    write_table(out)
    print(json.dumps({k: v for k, v in out.items() if k in ("reproduction_of_frozen_fits_full_data_exact_match",)}, indent=1))
    A = out["A_v9c_train_LOPO_scored_on_V10"]
    print("H4 range", A["H4_point_delta_range"], "full", A["full_fit_H4_point_delta"]); print("tau", out["C_tau_star_LOPO_v6_dev"]["tau_range"]); print("B chosen", out["B_v6_train_LOPO_weights_M1_M2"]["chosen_on_dev_counts"])


def frozen_choices_table(fv10, fw_, ftau):
    def S(p): return sha(REPO / p)
    t8 = json.loads((REPO / "artifacts/final/THRESHOLD_V8_FROZEN.json").read_text())
    return [
        {"choice": "SBG V5 combiner weights 0.50 / 0.25 / 0.25 (v3 / temporal / state)", "value": "0.50, 0.25, 0.25", "fitted_on": "NONE (hand-set constants, never fitted)",
         "where": "sbg/v5/distance_v5.py lines 32-34 (V3_WEIGHT, TEMPORAL_WEIGHT, STATE_WEIGHT)", "evidence": "fit_weights.py M0 'V5 with its fixed weights'; WEIGHT_FITTING.json models.M0 (no weights field)", "lopo_applicable": "no"},
        {"choice": "Learned alternatives M1 (3-feat) / M2 (9-feat) logistic weights", "value": f"M1 {fw_['models']['M1']['weights_standardised']}; M2 (9 weights) in file", "fitted_on": "v6 TRAIN valid pairs (28 programs, 1033 pairs), protocol output_free_v7",
         "where": "artifacts/final/WEIGHT_FITTING.json models.M1/M2 (weights_standardised, bias, feature_means, feature_stds); inputs.train_pairs", "evidence": f"sha256 {S('artifacts/final/WEIGHT_FITTING.json')[:16]}", "lopo_applicable": "yes (section B)"},
        {"choice": "Model selection among M0/M1/M2", "value": f"chosen_on_dev = {fw_['chosen_on_dev']} (dev AUROC M0 {fw_['models']['M0']['dev_auroc']}, M1 {fw_['models']['M1']['dev_auroc']}, M2 {fw_['models']['M2']['dev_auroc']})", "fitted_on": "v6 DEV valid pairs (9 programs, 345 pairs)",
         "where": "artifacts/final/WEIGHT_FITTING.json chosen_on_dev", "evidence": "the `test` key is null in artifacts/final/WEIGHT_FITTING.json and absent in artifacts/paper_evidence/WEIGHT_FITTING.json: the test-stage claim_model (which would record whether M2 beat M0 under Holm) is NOT recorded in either copy; all headline numbers use M0/sbg_v5", "lopo_applicable": "yes (section B)"},
        {"choice": "tau* (v7 operating point) for SBG V5", "value": ftau["tau_star"], "fitted_on": f"v6 DEV valid pairs ({ftau['derived_on']['n_programs']} programs, {ftau['derived_on']['n_valid_pairs']} pairs), Youden J",
         "where": "artifacts/final/THRESHOLD_FROZEN.json tau_star; derive_threshold.py", "evidence": f"sha256 {S('artifacts/final/THRESHOLD_FROZEN.json')[:16]}; dev J {ftau['dev_operating_point']['youden_j']}", "lopo_applicable": "yes (section C)"},
        {"choice": "tau_v8 (v8 operating point)", "value": t8["tau_star"], "fitted_on": f"v8 DEV valid pairs ({t8['derived_on']['n_programs']} programs, {t8['derived_on']['n_valid_pairs']} pairs)",
         "where": "artifacts/final/THRESHOLD_V8_FROZEN.json tau_star; experiments/final/evaluate_v8.py", "evidence": t8["note"], "lopo_applicable": "not run (operating point only; not used by V10)"},
        {"choice": "V10 combiners M_E, M_X, M_ST, M_EX, M_EST, M_E+V5, M_E+V6, M_EX+V5, M_EX+V6, M_EX+V5+V6 (logistic, L2=1)", "value": "weights in file", "fitted_on": f"v9c TRAIN matched-complete ({fv10['fitted_on']['n_programs']} programs, {fv10['fitted_on']['n_pairs']} pairs)",
         "where": "artifacts/final/V10_MODELS_FROZEN.json models.*; evaluate_v10.py stage_fit", "evidence": f"sha256 {S('artifacts/final/V10_MODELS_FROZEN.json')[:16]}; pinned in FREEZE_V10.json", "lopo_applicable": "yes, E/EX/E+V5/EX+V5 (section A)"},
        {"choice": "Per-predictor Youden thresholds used for V10 sensitivity/specificity (e.g. sbg_v5)", "value": f"sbg_v5 {fv10['thresholds_youden_train']['sbg_v5']}, M_EX+V5 {fv10['thresholds_youden_train']['M_EX+V5']}", "fitted_on": "v9c TRAIN matched-complete",
         "where": "artifacts/final/V10_MODELS_FROZEN.json thresholds_youden_train", "evidence": "evaluate_v4_dev.youden_threshold (>= rule)", "lopo_applicable": "yes (section A, sbg_v5 only)"},
        {"choice": "Combiner family and feature sets (E, EX, ES, ESX ...)", "value": "pre-declared lists", "fitted_on": "n/a (design choice, declared in EVALUATION_PLAN_V9 section 5 before val/V10 scoring)",
         "where": "experiments/final/evaluate_v9.py MODELS; evaluate_v4_dev.py MODELS", "evidence": "docs/current/EVALUATION_PLAN_V9.md section 5", "lopo_applicable": "no"},
        {"choice": "Legacy tau = 0.08 (hard-negative / regression / external pilots)", "value": 0.08, "fitted_on": "UNKNOWN (no derivation artifact)", "where": "docs/current/THRESHOLD_PROVENANCE.md", "evidence": "provenance unverified", "lopo_applicable": "no"}]


def write_table(o):
    A, B, C, D = (o[k] for k in ("A_v9c_train_LOPO_scored_on_V10", "B_v6_train_LOPO_weights_M1_M2", "C_tau_star_LOPO_v6_dev", "D_V10_leave_one_cluster_out_no_refit"))
    L = ["# P2.6 leave-one-program-out and frozen-choice table (EXPLORATORY)", "", "Source: `artifacts/readiness/P2_6_LOPO.json`; script `experiments/readiness/p2_6_lopo.py`. Refits use the frozen procedures on development data only; V10 is only scored.", "",
         "## Every frozen choice and the split that fitted it", "", "| choice | value | fitted on | file / field | evidence | LOPO |", "|---|---|---|---|---|---|"]
    for r in o["E_frozen_choices"]:
        L.append(f"| {r['choice']} | {r['value']} | {r['fitted_on']} | {r['where']} | {r['evidence']} | {r['lopo_applicable']} |")
    L += ["", "## A. v9c-train LOPO (46 refits of the V10 combiners) scored on V10", "",
          f"Full-fit H4 point delta {A['full_fit_H4_point_delta']} (frozen JSON {A['frozen_H4_delta_in_V10_JSON']}). Across 46 leave-one-program-out refits: H4 delta (M_EX+V5 minus M_EX) min {A['H4_point_delta_range']['min']}, mean {A['H4_point_delta_range']['mean']}, max {A['H4_point_delta_range']['max']}; positive in {A['H4_folds_with_positive_delta']}/46. H2 delta range [{A['H2_point_delta_range']['min']}, {A['H2_point_delta_range']['max']}].", "",
          "| model | full-fit V10 AUROC | LOPO min | LOPO mean | LOPO max |", "|---|---|---|---|---|"]
    for m, r in A["V10_auroc_range_over_folds"].items():
        L.append(f"| M_{m} | {A['full_fit_V10_auroc'][m]:.4f} | {r['min']:.4f} | {r['mean']:.4f} | {r['max']:.4f} |")
    t = A["sbg_v5_youden_threshold"]
    L += ["", f"sbg_v5 Youden threshold (v9c train): frozen {t['frozen_full_train']} (recomputed match: {t['frozen_matches_recomputed']}); LOPO range [{t['range']['min']}, {t['range']['max']}]; V10 sensitivity [{t['v10_sens_range']['min']}, {t['v10_sens_range']['max']}], specificity [{t['v10_spec_range']['min']}, {t['v10_spec_range']['max']}].", ""]
    oo = o["A_v9c_train_out_of_fold_pooled"]
    L += [f"Out-of-fold pooled on v9c train ({oo['n_pairs']} pairs, {oo['n_programs']} programs): " + "; ".join(f"M_{m} {v['auroc']:.4f} [{v['ci95'][0]:.4f}, {v['ci95'][1]:.4f}]" for m, v in oo["auroc"].items()) +
          f". H4 analogue {oo['H4_analogue_EX+V5_minus_EX']['delta']:+.4f} [{oo['H4_analogue_EX+V5_minus_EX']['ci_lower']:+.4f}, {oo['H4_analogue_EX+V5_minus_EX']['ci_upper']:+.4f}]; H2 analogue {oo['H2_analogue_E+V5_minus_E']['delta']:+.4f} [{oo['H2_analogue_E+V5_minus_E']['ci_lower']:+.4f}, {oo['H2_analogue_E+V5_minus_E']['ci_upper']:+.4f}].", "",
          "## B. v6-train LOPO of M1/M2 weights (28 folds), selection on v6 dev", "", f"Frozen: chosen_on_dev = {B['frozen_chosen_on_dev']}; dev AUROC {B['frozen_dev_auroc']}. LOPO chosen_on_dev counts: {B['chosen_on_dev_counts']}. Dev AUROC ranges: " +
          "; ".join(f"{m} [{r['min']}, {r['max']}]" for m, r in B["dev_auroc_range"].items()) + ".", "", "| model | feature | full-fit weight | LOPO min | LOPO max | sign flips |", "|---|---|---|---|---|---|"]
    for m, rows in B["weights_full_fit_vs_lopo_range"].items():
        for r in rows:
            L.append(f"| {m} | {r['feature']} | {r['full_fit']:.4f} | {r['lopo_min']:.4f} | {r['lopo_max']:.4f} | {r['sign_changes_in_any_fold']} |")
    L += ["", "Out-of-fold pooled train AUROC: " + "; ".join(f"{m} {v['auroc']:.4f} [{v['ci95'][0]:.4f}, {v['ci95'][1]:.4f}]" for m, v in B["train_out_of_fold_pooled_auroc"].items()) + ".", "",
          "## C. tau* LOPO on v6 dev (9 folds)", "", f"Frozen tau* {C['frozen_tau_star']} (recomputed {C['recomputed_full_dev_tau']}, match {C['recomputed_matches_frozen']}). LOPO tau range [{C['tau_range']['min']}, {C['tau_range']['max']}], mean {C['tau_range']['mean']}. Frozen bootstrap diagnostic 2.5-97.5%: {C['frozen_bootstrap_diag_p2_5_p97_5']}.",
          f"Pooled held-out TPR {C['pooled_heldout_tpr']} / FPR {C['pooled_heldout_fpr']} versus in-sample {C['in_sample_tpr_fpr']}. On V10 (context only): TPR range [{C['v10_tpr_range']['min']}, {C['v10_tpr_range']['max']}], FPR range [{C['v10_fpr_range']['min']}, {C['v10_fpr_range']['max']}]; at the frozen tau* TPR/FPR {C['v10_tpr_fpr_at_frozen_tau']}.", "",
          "| held-out program | tau | held-out TPR | held-out FPR | V10 TPR | V10 FPR |", "|---|---|---|---|---|---|"]
    for c in C["per_fold"]:
        L.append(f"| {c['held_out']} | {c['tau']} | {c['heldout_tpr']} | {c['heldout_fpr']} | {c['v10_tpr']} | {c['v10_fpr']} |")
    L += ["", "## D. V10 leave-one-cluster-out, no refit (protocol section 3 sensitivity)", "", "| quantity | min | mean | max |", "|---|---|---|---|"]
    for k in ("sbg_v5", "edit", "M_EX", "M_EX+V5", "H4_point_delta"):
        r = D[f"{k}_range"]
        L.append(f"| {k} | {r['min']} | {r['mean']} | {r['max']} |")
    TAB.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    {"fits": lambda: stage_fits(int(sys.argv[2])), "report": main_report}[sys.argv[1]]()
