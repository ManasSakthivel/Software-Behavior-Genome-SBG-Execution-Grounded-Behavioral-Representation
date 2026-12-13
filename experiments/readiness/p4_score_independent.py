#!/usr/bin/env python3
"""Phase 4 scoring + evaluation harness for the independent evaluation set (docs/current/EVALUATION_PLAN_INDEPENDENT.md).

THE FROZEN SCORING RUN IS SINGLE-USE AND IS NOT TO BE RUN BY ANYONE EXCEPT THE LEAD.  Modes:

  --dry-run-v10          read-only reproduction check on EXISTING v10_independent data (benchmark/datasets/v10_independent +
                         artifacts/final/pairs_v10_test_v6exp.jsonl + V10_MODELS_FROZEN.json).  Nothing is traced or scored; the
                         evaluation code path is executed on the already-frozen V10 scores and compared with
                         artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json.  Writes artifacts/readiness/P4_harness_dryrun_v10.json.
  --verify-manifest      verify benchmark/independent/FREEZE_MANIFEST.json (exit 1 on mismatch).
  --rehearsal            runs the FULL --score pipeline (same code path: tracing workers, scoring, evaluation, extras, run record) on a fixture of 5 V10
                         programs (benchmark/independent/REHEARSAL_FIXTURE.json), writing ONLY into a separate directory
                         (default artifacts/readiness/rehearsal/run).  It cannot write into artifacts/independent (every write is guarded).
                         The numbers it produces are NOT results (V10 is same-author data already analysed).
  --write-fixture        one-off: writes REHEARSAL_FIXTURE.json from the stated rule (refuses to overwrite).
  --score --confirm-frozen-run
                         verify the manifest (REFUSES on any mismatch), then trace/score every pair of benchmark/independent/pairs.jsonl with the
                         frozen extraction (output_free_v8 protocol, V5 + experimental V6 arms on the same traces, as score_v6_experimental.py),
                         write artifacts/independent/pairs_independent_v6exp.jsonl and artifacts/independent/INDEPENDENT_EVALUATION.json
                         (same output schema as evaluate_v10.py plus the pre-registered additions and the Amendment-1 comparators), then RUN_RECORD.json.  Refuses to overwrite.
                         CRASH RULE: if it fails before any file is written into artifacts/independent, fix and rerun is allowed and must be logged; if any
                         file was written, no rerun is allowed and the partial output is reported as is (RUN_ERROR.json is then written next to it).
                         Programs are executed by the tracer, therefore the run must happen inside the container (--allow-host to override).

Single command for the frozen run (see reports/readiness/PHASE_4_REPORT.md):
  podman run --rm --network none --memory 6g --cpus 4 -v $PWD:/repo:ro -v $PWD/artifacts/independent:/repo/artifacts/independent:rw \
      -e PYTHONHASHSEED=0 -w /repo localhost/sbg-repro:local python -B experiments/readiness/p4_score_independent.py --score --confirm-frozen-run
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import hashlib
import json
import os
import pathlib
import platform
import random
import re
import subprocess
import sys
import traceback

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "experiments" / "final"))
sys.path.insert(0, str(REPO / "experiments" / "readiness"))
import evaluate_v9 as e                                                                   # noqa: E402
import evaluate_v4_dev as d4                                                              # noqa: E402
from edit_size_analysis import _edit_size                                                 # noqa: E402
from static_baselines import token_multiset, ast_multiset, multiset_distance              # noqa: E402
from sbg.statistics import auroc, cluster_permutation_p, holm_bonferroni                  # noqa: E402
import p4_freeze_manifest as fm                                                           # noqa: E402
import p4_forest_predict as fp                                                            # noqa: E402

IND = REPO / "benchmark" / "independent"
OUTDIR = REPO / "artifacts" / "independent"
FROZEN_OUTDIR = OUTDIR                              # the only directory the frozen run may write; rehearsal must never touch it
FOREST = IND / "FOREST_RF.json"
FIXTURE = IND / "REHEARSAL_FIXTURE.json"
REHEARSAL_DEFAULT = REPO / "artifacts" / "readiness" / "rehearsal" / "run"
V10_POSTHOC = REPO / "artifacts" / "paper_evidence" / "V10_POSTHOC_SUPPLEMENT.json"
P21 = REPO / "artifacts" / "readiness" / "P2_1_baselines.json"
MODELS = REPO / "artifacts" / "final" / "V10_MODELS_FROZEN.json"
V10_META = REPO / "benchmark" / "datasets" / "v10_independent" / "pairs_test.jsonl"
V10_SCORED = REPO / "artifacts" / "final" / "pairs_v10_test_v6exp.jsonl"
V10_FROZEN_EVAL = REPO / "artifacts" / "paper_evidence" / "V10_INDEPENDENT_EVALUATION.json"
DRYRUN_OUT = REPO / "artifacts" / "readiness" / "P4_harness_dryrun_v10.json"
W_V3, W_T, W_S = 0.50, 0.25, 0.25
SEED, NBOOT = e.SEED, e.NBOOT                       # 42, 2000 (frozen in evaluate_v9)
assert (SEED, NBOOT) == (42, 2000)


def jl(p):
    return [json.loads(l) for l in pathlib.Path(p).read_text().splitlines() if l.strip()]


# ---------------------------------------------------------------------------------------------------------------------
# tie / zero reporting (pre-registered section 8)
# ---------------------------------------------------------------------------------------------------------------------
def auroc_ties(scores, labels, mode):
    """mode: 'pessimistic' ties count 0, 'average' ties count 0.5 (= sbg.statistics.auroc), 'optimistic' ties count 1."""
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg:
        return None
    w = {"pessimistic": 0.0, "average": 0.5, "optimistic": 1.0}[mode]
    num = sum((1.0 if a > b else w if a == b else 0.0) for a in pos for b in neg)
    return round(num / (len(pos) * len(neg)), 6)


def tie_report(pop, pred):
    s, y, c = e.vec(pop, pred)
    out = {k: auroc_ties(s, y, k) for k in ("pessimistic", "average", "optimistic")}
    out["n_cross_label_pairs_tied"] = sum(1 for a, ya in zip(s, y) if ya == 1 for b, yb in zip(s, y) if yb == 0 and a == b)
    keep = [i for i, v in enumerate(s) if v != 0]
    ss, yy, cc = [s[i] for i in keep], [y[i] for i in keep], [c[i] for i in keep]
    if 0 < sum(yy) < len(yy):
        out["excluding_exact_zero_scores"] = {"n": len(keep), "n_changed": sum(yy), "n_equivalent": len(yy) - sum(yy),
                                              "auroc_average": round(auroc(ss, yy), 6), "ci95_cluster_bootstrap": e.ci(ss, yy, cc),
                                              **{k: auroc_ties(ss, yy, k) for k in ("pessimistic", "optimistic")}}
    else:
        out["excluding_exact_zero_scores"] = {"n": len(keep), "note": "one class empty after exclusion"}
    out["n_excluded_exact_zero"] = len(s) - len(keep)
    return out


# ---------------------------------------------------------------------------------------------------------------------
# evaluation (evaluate_v10.stage_run logic, parameterised by population)
# ---------------------------------------------------------------------------------------------------------------------
def load_forest():
    return json.loads(FOREST.read_text())


def build_rows(meta, scored, forest=None):
    rows, cache = [], {}
    for pid, m in meta.items():
        r = scored.get(pid)
        if r is None or not r["evaluated"]:
            rows.append({"pair_id": pid, "evaluated": False, "base_id": m["base_id"], "failure": (r or {}).get("failure", "missing")})
            continue
        sc = dict(r["scores"])
        sc["sbg_v6"], sc["sbg_state_v6"] = r["sbg_v6"], r["sbg_state_v6"]
        sc["edit"] = float(_edit_size(m["base_path"], m["variant_path"]))
        for pth in (m["base_path"], m["variant_path"]):
            if pth not in cache:
                src = (REPO / pth).read_text()
                cache[pth] = (token_multiset(src), ast_multiset(src))
        sc["static_token"] = multiset_distance(cache[m["base_path"]][0], cache[m["variant_path"]][0])
        sc["static_ast"] = multiset_distance(cache[m["base_path"]][1], cache[m["variant_path"]][1])
        if forest is not None:                                 # Amendment 1 (c): pure-Python tuned random forests (development-only fit)
            for n, fo in forest["forests"].items():
                sc[n] = fp.forest_p1(fo, [sc[k] for k in fo["feature_order_csv"].split(",")])
        th = r.get("trace_hash")                               # Amendment 1 (b): trace-hash inequality (binary)
        if th is not None:
            sc["trace_hash_differs"] = float(th["base"]["raw"] != th["variant"]["raw"])
            sc["trace_hash_alpha_differs"] = float(th["base"]["alpha"] != th["variant"]["alpha"])
        rows.append({"pair_id": pid, "evaluated": True, "base_id": m["base_id"], "label": int(m["semantic_relation"] == "CHANGED"),
                     "group": m["pair_id"] if m["semantic_relation"] == "EQUIVALENT" else (m.get("matched_pair_id") or m["pair_id"]),
                     "transformation_type": m["transformation_type"], "stratum": m.get("stratum", "S1"), "_edit": int(sc["edit"]), "scores": sc})
    return rows


def matched_population(rows):
    ok = collections.defaultdict(list)
    for r in rows:
        if r["evaluated"]:
            ok[r["group"]].append(r)
    return [x for g in ok.values() if len(g) == 2 and {y["label"] for y in g} == {0, 1} for x in g]


def attach(pop, models):
    for r in pop:
        r["scores"]["edit_reversed"] = -r["scores"]["edit"]
        for n, m in models.items():
            r["scores"][f"M_{n}"] = e.lin_score(m, m["features"], r["scores"])


def conc_delta(pop, a, b):
    """Paired matched-set concordance difference conc(a) - conc(b); program-cluster bootstrap (seed 42, 2000), percentile indices as posthoc_v10_supplement.py."""
    sets = collections.defaultdict(dict)
    for r in pop:
        sets[r["group"]][r["label"]] = r
    def conc(p, s_):
        return 1.0 if s_[1]["scores"][p] > s_[0]["scores"][p] else .5 if s_[1]["scores"][p] == s_[0]["scores"][p] else 0.0
    by = collections.defaultdict(list)
    for s_ in sets.values():
        if 0 in s_ and 1 in s_:
            by[s_[1]["base_id"]].append(conc(a, s_) - conc(b, s_))
    ks, rng, vals = sorted(by), random.Random(SEED), []
    for _ in range(NBOOT):
        x = [c for k in (rng.choice(ks) for _ in ks) for c in by[k]]
        vals.append(sum(x) / len(x))
    vals.sort()
    allv = [c for v in by.values() for c in v]
    return {"delta": round(sum(allv) / len(allv), 6), "ci95": [round(vals[int(.025 * NBOOT)], 6), round(vals[int(.975 * NBOOT) - 1], 6)], "n_matched_sets": len(allv)}


def amendment1_block(pop, new):
    """Amendment 1 (EVALUATION_PLAN_INDEPENDENT.md): co-primary matched-set concordance, trace-hash and tuned-forest comparators. No new Holm test."""
    cp = ["sbg_v5", "sbg_v6", "edit", "exception_fraction", "M_EX"] + list(new)
    out = {"co_primary_matched_concordance": {p: e.matched_concordance(pop, p) for p in cp},
           "paired_concordance_deltas": {"edit_minus_sbg_v5": conc_delta(pop, "edit", "sbg_v5"), **{f"sbg_v5_minus_{k}": conc_delta(pop, "sbg_v5", k) for k in new}},
           "pooled_auroc_deltas_not_in_holm_family": {f"V5_minus_{k}": e.delta(e.vec(pop, "sbg_v5"), e.vec(pop, k)) for k in new}}
    return out


def evaluate_primary(rows, mf, status, freeze_sha=None, extra_tie_preds=("sbg_v5", "sbg_v6", "edit", "exception_fraction")):
    """Exact re-implementation of experiments/final/evaluate_v10.py stage_run on the matched-complete population."""
    models, thr = mf["models"], mf["thresholds_youden_train"]
    pop = matched_population(rows)
    attach(pop, models)
    y = [r["label"] for r in pop]
    new = [k for k in ("RF_X", "RF_EX", "trace_hash_differs", "trace_hash_alpha_differs") if pop and all(k in r["scores"] for r in pop)]
    preds = d4.SINGLE + ["edit_reversed"] + [f"M_{n}" for n in models] + new
    res = {"artifact": "INDEPENDENT_EVALUATION", "status": status, "freeze_sha256": freeze_sha, "n_pairs_in_dataset": len(rows),
           "n_unevaluated": sum(1 for r in rows if not r["evaluated"]), "n_pairs": len(pop), "n_matched_sets": len(pop) // 2,
           "n_programs": len({r["base_id"] for r in pop}), "n_changed": sum(y), "n_equivalent": len(y) - sum(y),
           "per_program_counts": {p: sum(1 for r in pop if r["base_id"] == p) for p in sorted({r["base_id"] for r in pop})},
           "mean_edit": {n: round(sum(r["_edit"] for r in pop if r["label"] == l) / sum(1 for r in pop if r["label"] == l), 3) for n, l in (("CHANGED", 1), ("EQUIVALENT", 0))}}
    P = {}
    for p in preds:
        s, yy, cc = e.vec(pop, p)
        sen, spe = d4.sens_spec(s, yy, thr[p]) if p in thr else (None, None)
        P[p] = {"auroc": round(auroc(s, yy), 6), "ci95_cluster_bootstrap": e.ci(s, yy, cc), "pr_auc": round(d4.pr_auc(s, yy), 6),
                "train_threshold": thr.get(p), "sensitivity": sen, "specificity": spe,
                "exact_zero_rate": round(sum(1 for v in s if v == 0) / len(s), 4),
                "exact_zero_rate_changed": round(sum(1 for r in pop if r["label"] == 1 and r["scores"][p] == 0) / sum(y), 4),
                "exact_zero_rate_equivalent": round(sum(1 for r in pop if r["label"] == 0 and r["scores"][p] == 0) / (len(y) - sum(y)), 4)}
    sv = e.vec(pop, "sbg_v5")
    P["sbg_v5"]["permutation_p_one_sided_vs_0.5"] = round(cluster_permutation_p(sv[0], sv[1], sv[2], n_permutations=NBOOT, seed=SEED), 6)
    res["predictors"] = P
    D = lambda a, b: e.delta(e.vec(pop, a), e.vec(pop, b))                                # noqa: E731
    dl = {"H2_E+V5_minus_E": D("M_E+V5", "M_E"), "H3_V5_minus_edit_forward": D("sbg_v5", "edit"), "H4_EX+V5_minus_EX": D("M_EX+V5", "M_EX"),
          "H5_V6_minus_V5": D("sbg_v6", "sbg_v5"), "H6_EX+V6_minus_EX": D("M_EX+V6", "M_EX")}
    ps = {"H1_sbg_v5_above_chance": P["sbg_v5"]["permutation_p_one_sided_vs_0.5"], **{k: v["p_two_sided"] for k, v in dl.items()}}
    res["pre_declared_tests"] = {"deltas": dl, "holm": holm_bonferroni(ps)}
    res["supplementary_deltas_not_in_holm_family"] = {k: D(*v) for k, v in {
        "V5_minus_edit_reversed": ("sbg_v5", "edit_reversed"), "V5_minus_exception_fraction": ("sbg_v5", "exception_fraction"),
        "V5_minus_static_ast": ("sbg_v5", "static_ast"), "V5_minus_static_token": ("sbg_v5", "static_token"),
        "EX_minus_E": ("M_EX", "M_E"), "state_V6_minus_state_V5": ("sbg_state_v6", "sbg_state"), "E+V6_minus_E": ("M_E+V6", "M_E"),
        "EX+V6_minus_EX+V5": ("M_EX+V6", "M_EX+V5")}.items()}
    res["edit_size_exact_stratified"] = {p: dict(zip(("auroc", "n_cross_label_comparisons"), e.strat(pop, p))) for p in ("sbg_v5", "sbg_v6", "edit")}
    res["matched_set_concordance"] = {p: e.matched_concordance(pop, p) for p in ("sbg_v5", "sbg_v6", "edit", "exception_fraction")}
    res["amendment1_pre_stated"] = amendment1_block(pop, new)
    per = {}
    for p in sorted({r["base_id"] for r in pop}):
        ps_ = [r for r in pop if r["base_id"] == p]
        yy = [r["label"] for r in ps_]
        per[p] = {"n": len(ps_), **{k: round(auroc([r["scores"][k] for r in ps_], yy), 4) for k in ("sbg_v5", "sbg_v6", "edit", "M_EX")}}
    res["per_program_auroc"] = per
    fam = collections.defaultdict(list)
    for r in pop:
        if r["label"] == 1:
            fam[r["transformation_type"].split("+")[0]].append(r)
    res["changed_zero_rate_by_sc_family"] = {k: {"n": len(v), "sbg_v5": round(sum(1 for r in v if r["scores"]["sbg_v5"] == 0) / len(v), 4),
                                                 "sbg_v6": round(sum(1 for r in v if r["scores"]["sbg_v6"] == 0) / len(v), 4)} for k, v in sorted(fam.items())}
    eq = collections.defaultdict(list)
    for r in pop:
        if r["label"] == 0:
            eq[r["transformation_type"]].append(r)
    res["equivalent_zero_rate_by_sp_family"] = {k: {"n": len(v), "sbg_v5": round(sum(1 for r in v if r["scores"]["sbg_v5"] == 0) / len(v), 4),
                                                    "median_sbg_v5": sorted(r["scores"]["sbg_v5"] for r in v)[len(v) // 2]} for k, v in sorted(eq.items())}
    # ---- pre-registered additions (EVALUATION_PLAN_INDEPENDENT.md section 8); these do not alter any number above ------------------
    res["ties_and_exact_zeros"] = {p: tie_report(pop, p) for p in tuple(extra_tie_preds) + tuple(new)}
    return res, pop


def evaluate_extras(rows, mf, pop, meta):
    """Pre-registered secondary analyses: leave-one-source-repo-out, S2 (NF) stratum, unevaluated-pessimistic bound, edit-size strata."""
    out = {}
    src = lambda b: b.split("__")[0]                                                       # noqa: E731
    by_src = {}
    for s_ in sorted({src(r["base_id"]) for r in pop}):
        sub = [r for r in pop if src(r["base_id"]) == s_]
        yy = [r["label"] for r in sub]
        if 0 < sum(yy) < len(yy):
            sc_, y_, c_ = e.vec(sub, "sbg_v5")
            by_src[s_] = {"n_pairs": len(sub), "n_programs": len({r["base_id"] for r in sub}), "sbg_v5_auroc": round(auroc(sc_, y_), 6), "ci95_cluster_bootstrap": e.ci(sc_, y_, c_)}
    out["by_source_repository_EXPLORATORY"] = by_src
    # S2: NF stratum (labels from the oracle only); descriptive pooled AUROC, EXPLORATORY
    s2 = [r for r in rows if r["evaluated"] and r["stratum"] == "S2"]
    attach(s2, mf["models"])
    yy = [r["label"] for r in s2]
    if s2 and 0 < sum(yy) < len(yy):
        blk = {}
        for p in ("sbg_v5", "sbg_v6", "edit", "exception_fraction", "M_EX"):
            s_, y_, c_ = e.vec(s2, p)
            blk[p] = {"auroc": round(auroc(s_, y_), 6), "ci95_cluster_bootstrap": e.ci(s_, y_, c_), "ties": {k: auroc_ties(s_, y_, k) for k in ("pessimistic", "optimistic")}}
        out["S2_nf_stratum_EXPLORATORY"] = {"n_pairs": len(s2), "n_changed": sum(yy), "n_equivalent": len(yy) - sum(yy), "n_programs": len({r["base_id"] for r in s2}),
                                            "predictors": blk, "by_nf_type": {k: {"n": len(v), "changed": sum(r["label"] for r in v)}
                                                                              for k, v in sorted(_group(s2, lambda r: r["transformation_type"]).items())}}
    else:
        out["S2_nf_stratum_EXPLORATORY"] = {"n_pairs": len(s2), "note": "a class is empty; no AUROC defined"}
    # worst-case for unevaluated S1 pairs (pessimistic for SBG): unevaluated CHANGED -> score 0, unevaluated EQUIVALENT -> score 1.0 (above any sbg_v5)
    s1 = [m for m in meta.values() if m.get("stratum", "S1") == "S1"]
    ev = {r["pair_id"]: r for r in pop}
    sc_, y_, c_ = [], [], []
    for m in s1:
        r = ev.get(m["pair_id"])
        lab = int(m["semantic_relation"] == "CHANGED")
        sc_.append(r["scores"]["sbg_v5"] if r else (0.0 if lab else 1.0)); y_.append(lab); c_.append(m["base_id"])
    out["sbg_v5_unevaluated_worst_case"] = {"n_s1_pairs_in_dataset": len(s1), "n_in_primary_population": len(ev), "auroc_average_ties": round(auroc(sc_, y_), 6),
                                            "ci95_cluster_bootstrap": e.ci(sc_, y_, c_)}
    return out


def _group(rows, key):
    d = collections.defaultdict(list)
    for r in rows:
        d[key(r)].append(r)
    return d


# ---------------------------------------------------------------------------------------------------------------------
# dry run on existing V10 data
# ---------------------------------------------------------------------------------------------------------------------
def dry_run_v10():
    mf = json.loads(MODELS.read_text())
    meta = {m["pair_id"]: m for m in jl(V10_META)}
    scored = {r["pair_id"]: r for r in jl(V10_SCORED)}
    rows = build_rows(meta, scored, load_forest())
    res, pop = evaluate_primary(rows, mf, "DRY RUN on frozen V10 data (reproduction check of the harness; not a result on the independent set)")
    frozen = json.loads(V10_FROZEN_EVAL.read_text())
    res = json.loads(json.dumps(res, default=str))          # normalise tuples/lists exactly as the frozen artifact was serialised
    cmp_ = {"n_pairs": (res["n_pairs"], frozen["n_pairs"]), "n_programs": (res["n_programs"], frozen["n_programs"])}
    mism = [k for k, (a, b) in cmp_.items() if a != b]
    for p, b in frozen["predictors"].items():
        for k in ("auroc", "ci95_cluster_bootstrap", "pr_auc", "exact_zero_rate", "sensitivity", "specificity"):
            if res["predictors"][p][k] != b[k]:
                mism.append(f"{p}.{k}: {res['predictors'][p][k]} vs {b[k]}")
    if res["predictors"]["sbg_v5"]["permutation_p_one_sided_vs_0.5"] != frozen["predictors"]["sbg_v5"]["permutation_p_one_sided_vs_0.5"]:
        mism.append("permutation_p")
    for k, v in frozen["pre_declared_tests"]["deltas"].items():
        for kk in ("delta", "ci_lower", "ci_upper", "p_two_sided"):
            if res["pre_declared_tests"]["deltas"][k][kk] != v[kk]:
                mism.append(f"delta {k}.{kk}")
    # Amendment-1 reproduction checks on frozen V10 numbers (forest AUROC vs P2_1; concordance vs the frozen V10 evaluation and the post-hoc supplement)
    p21 = json.loads(P21.read_text())["datasets"]["V10"]["methods"]
    for k, key in (("RF_X", "RF_X_tuned"), ("RF_EX", "RF_EX_tuned")):
        if res["predictors"][k]["auroc"] != p21[key]["auroc"]:
            mism.append(f"{k} auroc {res['predictors'][k]['auroc']} vs P2_1 {p21[key]['auroc']}")
    for p, b in frozen["matched_set_concordance"].items():
        if res["matched_set_concordance"][p] != b:
            mism.append(f"matched_set_concordance {p}")
    ph = json.loads(V10_POSTHOC.read_text())["matched_concordance_edit_minus_sbg_v5"]
    got = res["amendment1_pre_stated"]["paired_concordance_deltas"]["edit_minus_sbg_v5"]
    if got["delta"] != ph["delta"] or got["ci95"] != ph["ci95"]:
        mism.append(f"edit_minus_sbg_v5 concordance delta {got} vs {ph}")
    res["dry_run_check"] = {"compared_with": str(V10_FROZEN_EVAL.relative_to(REPO)), "mismatches": mism,
                            "sbg_v5_auroc_rounded_4dp": round(res["predictors"]["sbg_v5"]["auroc"], 4), "frozen_value_in_artifact": frozen["predictors"]["sbg_v5"]["auroc"],
                            "reproduces_frozen_0.897_at_3dp": round(res["predictors"]["sbg_v5"]["auroc"], 3) == 0.897 and not mism,
                            "reproduces_frozen_artifact_exactly": not mism,
                            "python": platform.python_version(), "no_tracer_invoked": True}
    DRYRUN_OUT.parent.mkdir(parents=True, exist_ok=True)
    DRYRUN_OUT.write_text(json.dumps(res, indent=2, default=str) + "\n")
    print("dry-run V10: sbg_v5 AUROC", res["predictors"]["sbg_v5"]["auroc"], "n_pairs", res["n_pairs"], "mismatches", len(mism), "->", DRYRUN_OUT)
    return res


# ---------------------------------------------------------------------------------------------------------------------
# trace hash (Amendment 1 (b)): sha256 over the flattened event sequence the frozen extraction hands to extract_temporal (all runs, all inputs, in order).
# raw   = (event_type, function_name, depth) per event;  alpha = same with function names replaced by the index of first appearance.
# Captured by wrapping extraction.extract_temporal in the worker process (no frozen file is edited).
# ---------------------------------------------------------------------------------------------------------------------
def event_hashes(events):
    raw, alpha, names = hashlib.sha256(), hashlib.sha256(), {}
    for ev in events:
        n = str(ev["function_name"])
        raw.update(f'{ev["event_type"]}|{n}|{ev["depth"]}\n'.encode())
        alpha.update(f'{ev["event_type"]}|{names.setdefault(n, len(names))}|{ev["depth"]}\n'.encode())
    return {"raw": raw.hexdigest(), "alpha": alpha.hexdigest(), "n_events": len(events)}


# ---------------------------------------------------------------------------------------------------------------------
# frozen scoring run (copied from experiments/final/score_v6_experimental.py; the frozen extraction is imported unchanged)
# ---------------------------------------------------------------------------------------------------------------------
def _worker(prog, only=None, pairs_file=None):
    from experiments.final import extraction as ex
    from score_v6_experimental import DualGenome
    ex._state_genome = DualGenome()
    cap, hashes = {}, {}
    orig_temporal = ex.extract_temporal

    def wrapped(events, *a, **k):
        cap["h"] = event_hashes(events)
        return orig_temporal(events, *a, **k)
    ex.extract_temporal = wrapped

    def record(path, cache):
        cap.clear()
        rec = ex.extract_program(str(REPO / path), cache, "output_free_v8")
        if "h" in cap:
            hashes[path] = cap["h"]
        return rec
    pairs = [p for p in jl(pairs_file or IND / "pairs.jsonl") if p["base_id"] == prog and (only is None or p["pair_id"] == only)]
    cache, rows = {}, []
    for p in pairs:
        re.purge()
        A = record(p["base_path"], cache)
        B = record(p["variant_path"], cache)
        row = {"pair_id": p["pair_id"], "base_id": p["base_id"], "split": "test", "evaluated": False}
        sc = ex.score_pair(A, B)
        if sc is not None:
            d6 = ex._state_genome.b.distance(A.state.g6, B.state.g6)
            d3, dt = sc["sbg_v3"], sc["sbg_temporal"]
            row.update(evaluated=True, scores=sc, sbg_state_v6=round(d6, 9), sbg_v6=round(min(1.0, max(0.0, W_V3 * d3 + W_T * dt + W_S * d6)), 9),
                       trace_hash={"base": hashes.get(p["base_path"]) or {"raw": None, "alpha": None}, "variant": hashes.get(p["variant_path"]) or {"raw": None, "alpha": None}})
        else:
            row["failure"] = (A.failure_kind or B.failure_kind)
        rows.append(row)
    print("@@" + json.dumps(rows))


def _score_all(workers, pairs_file, scored_path):
    allp = jl(pairs_file)
    progs = sorted({p["base_id"] for p in allp})
    env = dict(os.environ, PYTHONHASHSEED="0", P4_FROZEN_WORKER="1")

    def attempt(pr, only, timeout):
        cmd = [sys.executable, "-B", __file__, "--worker", pr, "--pairs", str(pairs_file)] + (["--only", only] if only else [])
        try:
            o = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return None
        line = [l for l in o.stdout.splitlines() if l.startswith("@@")]
        return json.loads(line[-1][2:]) if line else None

    def run(pr):
        got = attempt(pr, None, 900)
        if got is not None:
            return pr, got
        got = []                                         # mechanical fallback, score-independent (as score_v6_experimental.py)
        for p in [q for q in allp if q["base_id"] == pr]:
            r = attempt(pr, p["pair_id"], 120)
            got += r if r else [{"pair_id": p["pair_id"], "base_id": pr, "split": "test", "evaluated": False, "failure": "harness_timeout"}]
        return pr, got
    rows = {}
    with concurrent.futures.ThreadPoolExecutor(workers) as ex_:
        for pr, got in ex_.map(run, progs):
            print(pr, len(got), flush=True)
            for r in got:
                rows[r["pair_id"]] = r
    order = [p["pair_id"] for p in allp]
    guarded_write(scored_path, "".join(json.dumps(rows[i]) + "\n" for i in order if i in rows))


# ---------------------------------------------------------------------------------------------------------------------
# write guard: the frozen run may write only inside FROZEN_OUTDIR; a rehearsal may write anywhere EXCEPT inside (or at) FROZEN_OUTDIR
# ---------------------------------------------------------------------------------------------------------------------
_MODE = {"rehearsal": False}


def inside(path, root):
    path, root = pathlib.Path(path).resolve(), pathlib.Path(root).resolve()
    return path == root or root in path.parents


def check_writable(path, rehearsal):
    """Raise SystemExit when `path` is not an allowed write target for the current mode."""
    if rehearsal and inside(path, FROZEN_OUTDIR):
        raise SystemExit(f"REFUSED: the rehearsal may never write into artifacts/independent ({path})")
    if not rehearsal and not inside(path, FROZEN_OUTDIR):
        raise SystemExit(f"REFUSED: the frozen run writes only into artifacts/independent ({path})")


def guarded_write(path, text):
    check_writable(path, _MODE["rehearsal"])
    pathlib.Path(path).write_text(text)


def run_pipeline(outdir, pairs_file, status, workers, in_container, rehearsal):
    """Trace + score every pair of `pairs_file`, evaluate, write three files into `outdir`.  The ONE code path of both the frozen run and the rehearsal."""
    _MODE["rehearsal"] = rehearsal
    scored_p, eval_p, rec_p = outdir / "pairs_independent_v6exp.jsonl", outdir / "INDEPENDENT_EVALUATION.json", outdir / "RUN_RECORD.json"
    for q in (scored_p, eval_p, rec_p):
        check_writable(q, rehearsal)
    _score_all(workers, pairs_file, scored_p)
    mf = json.loads(MODELS.read_text())
    forest = load_forest()
    meta = {m["pair_id"]: m for m in jl(pairs_file)}
    scored = {r["pair_id"]: r for r in jl(scored_p)}
    rows = build_rows(meta, scored, forest)
    res, pop = evaluate_primary(rows, mf, status, freeze_sha() if fm.MANIFEST.exists() else None)
    res["extras"] = evaluate_extras(rows, mf, pop, meta)
    guarded_write(eval_p, json.dumps(res, indent=2, default=str) + "\n")
    guarded_write(rec_p, json.dumps({"python": platform.python_version(), "platform": platform.platform(), "scored_file_sha256": fm.sha(scored_p),
                                     "manifest_sha256": fm.sha(fm.MANIFEST) if fm.MANIFEST.exists() else None, "evaluation_sha256": fm.sha(eval_p),
                                     "forest_sha256": fm.sha(FOREST), "in_container": in_container, "rehearsal": rehearsal,
                                     "pythonhashseed": os.environ.get("PYTHONHASHSEED")}, indent=1) + "\n")
    print(("REHEARSAL " if rehearsal else "independent: ") + f"n_pairs {res['n_pairs']} sets {res['n_matched_sets']} programs {res['n_programs']} unevaluated {res['n_unevaluated']}")
    for p in ("sbg_v5", "sbg_v6", "edit", "exception_fraction", "M_EX", "RF_X", "RF_EX", "trace_hash_differs"):
        b = res["predictors"].get(p)
        if b:
            print(f"  {p:22s} AUROC {b['auroc']:.4f} {b['ci95_cluster_bootstrap']}")
    return res, pop, rows, scored


FROZEN_STATUS = ("PREREGISTERED SINGLE RUN of the pre-declared hypotheses H1-H6 on stratum S1 (plan with Amendment 1 timestamped by its git commit and an annotated tag; "
                 "dataset, models, forests, scorer and harness frozen in benchmark/independent/FREEZE_MANIFEST.json before any pair was scored). "
                 "V6 arm is EXPERIMENTAL. Amendment-1 comparators (matched-set concordance, trace-hash inequality, tuned execution-statistics forests) are pre-stated, "
                 "outside the Holm family. Programs are written by third parties but the variants are synthetic and labels are dynamic-oracle labels on declared inputs only.")


def frozen_run(args):
    if not args.confirm_frozen_run:
        raise SystemExit("REFUSED: --score is the single frozen scoring run; pass --confirm-frozen-run (lead only)")
    in_container = pathlib.Path("/run/.containerenv").exists() or pathlib.Path("/.dockerenv").exists()
    if not in_container and not args.allow_host:
        raise SystemExit("REFUSED: programs under test are executed by the tracer; run inside the container (or pass --allow-host knowingly)")
    bad = fm.verify(quiet=True)
    if bad:
        raise SystemExit("REFUSED: FREEZE_MANIFEST hash mismatch:\n  " + "\n  ".join(bad[:25]))
    want_py = json.loads(fm.MANIFEST.read_text()).get("environment", {}).get("interpreter_version")
    if want_py != platform.python_version():
        raise SystemExit(f"REFUSED: interpreter {platform.python_version()} differs from the manifest's {want_py}")
    _MODE["rehearsal"] = False
    FROZEN_OUTDIR.mkdir(parents=True, exist_ok=True)
    existing = [p for p in FROZEN_OUTDIR.iterdir() if p.name != ".gitkeep"]
    if existing:
        raise SystemExit("REFUSED: artifacts/independent is not empty (single-run rule): " + ", ".join(p.name for p in existing))
    try:
        run_pipeline(FROZEN_OUTDIR, IND / "pairs.jsonl", FROZEN_STATUS, args.workers, in_container, rehearsal=False)
    except BaseException as exc:                                                       # noqa: BLE001  (crash rule, plan Amendment 1)
        if [p for p in FROZEN_OUTDIR.iterdir() if p.name != ".gitkeep"]:
            guarded_write(FROZEN_OUTDIR / "RUN_ERROR.json", json.dumps({"error": repr(exc), "traceback": traceback.format_exc(),
                                                                          "rule": "a score file was written: NO rerun is allowed; report the partial output as is"}, indent=1) + "\n")
            print("CRASH AFTER A SCORE FILE WAS WRITTEN: no rerun allowed; partial output stays as is (RUN_ERROR.json)", file=sys.stderr)
        else:
            print("CRASH BEFORE ANY SCORE FILE WAS WRITTEN: fix and rerun is allowed; log the failure and the fix in reports/readiness/PHASE_4_REPORT.md", file=sys.stderr)
        raise


def freeze_sha():
    return fm.sha(fm.MANIFEST)


# ---------------------------------------------------------------------------------------------------------------------
# rehearsal on a V10 fixture
# ---------------------------------------------------------------------------------------------------------------------
FIXTURE_RULE = ("From benchmark/datasets/v10_independent/pairs_test.jsonl and artifacts/final/pairs_v10_test_v6exp.jsonl, take the matched-complete evaluated population "
                "(as evaluate_v10); sort base programs by base_id; choose the first 5 programs whose matched-complete pairs contain both classes (CHANGED and EQUIVALENT); "
                "the fixture is ALL pairs of those programs in pairs_test.jsonl.")


def fixture_from_rule():
    meta = {m["pair_id"]: m for m in jl(V10_META)}
    scored = {r["pair_id"]: r for r in jl(V10_SCORED)}
    pop = matched_population(build_rows(meta, scored))
    by = collections.defaultdict(set)
    for r in pop:
        by[r["base_id"]].add(r["label"])
    chosen = [b for b in sorted(by) if by[b] == {0, 1}][:5]
    return {"artifact": "P4_REHEARSAL_FIXTURE", "rule": FIXTURE_RULE, "source": "benchmark/datasets/v10_independent/pairs_test.jsonl", "base_ids": chosen,
            "pair_ids": [pid for pid, m in meta.items() if m["base_id"] in chosen]}


def write_fixture():
    if FIXTURE.exists():
        raise SystemExit("REFUSED: fixture already exists")
    FIXTURE.write_text(json.dumps(fixture_from_rule(), indent=1) + "\n")
    print("wrote", FIXTURE)


def rehearsal(args):
    outdir = pathlib.Path(args.rehearsal_dir) if args.rehearsal_dir else REHEARSAL_DEFAULT
    check_writable(outdir, True)                                                       # refuses artifacts/independent and anything inside it
    fx = json.loads(FIXTURE.read_text())
    if fx != fixture_from_rule():
        raise SystemExit("REFUSED: REHEARSAL_FIXTURE.json does not match its stated rule")
    if outdir.exists() and any(outdir.iterdir()):
        raise SystemExit(f"REFUSED: rehearsal directory is not empty ({outdir})")
    outdir.mkdir(parents=True, exist_ok=True)
    meta = {m["pair_id"]: m for m in jl(V10_META)}
    pairs_file = outdir / "fixture_pairs.jsonl"
    _MODE["rehearsal"] = True
    guarded_write(pairs_file, "".join(json.dumps(meta[i]) + "\n" for i in fx["pair_ids"]))
    in_container = pathlib.Path("/run/.containerenv").exists() or pathlib.Path("/.dockerenv").exists()
    status = "REHEARSAL on 5 V10 fixture programs (same pipeline as the frozen run); NOT a result; V10 is same-author data already analysed"
    res, pop, rows, scored = run_pipeline(outdir, pairs_file, status, args.workers, in_container, rehearsal=True)
    # determinism check against the frozen V10 scores of the same pairs (report only; not an assertion)
    frozen = {r["pair_id"]: r for r in jl(V10_SCORED)}
    cmp_ = {k: {"n_compared": 0, "n_equal": 0, "max_abs_diff": 0.0} for k in ("sbg_v5", "sbg_v6", "exception_fraction", "call_count", "coverage_size")}
    n_eval_mismatch = 0
    for pid, r in scored.items():
        f = frozen[pid]
        if bool(r["evaluated"]) != bool(f["evaluated"]):
            n_eval_mismatch += 1
        if r["evaluated"] and f["evaluated"]:
            for k, c in cmp_.items():
                a = r["sbg_v6"] if k == "sbg_v6" else r["scores"][k]
                b = f["sbg_v6"] if k == "sbg_v6" else f["scores"][k]
                c["n_compared"] += 1
                c["n_equal"] += int(a == b)
                c["max_abs_diff"] = max(c["max_abs_diff"], abs(a - b))
    th = [r["trace_hash"] for r in scored.values() if r.get("trace_hash")]
    bad = fm.verify(quiet=True)
    rec = {"python": platform.python_version(), "in_container": in_container, "fixture_base_ids": fx["base_ids"], "n_fixture_pairs": len(fx["pair_ids"]),
           "n_evaluated": sum(1 for r in scored.values() if r["evaluated"]), "evaluated_flag_mismatches_vs_frozen_v10": n_eval_mismatch, "scores_vs_frozen_v10_scored_file": cmp_,
           "trace_hash_missing_on_evaluated_rows": sum(1 for t in th if None in (t["base"]["raw"], t["variant"]["raw"])),
           "trace_hash_differs_fraction": round(sum(1 for t in th if t["base"]["raw"] != t["variant"]["raw"]) / max(1, len(th)), 4),
           "manifest_verify_mismatches": len(bad), "artifacts_independent_exists_after": FROZEN_OUTDIR.exists(),
           "n_matched_sets": res["n_matched_sets"], "n_programs": res["n_programs"], "has_amendment1_block": "amendment1_pre_stated" in res,
           "predictors_present": sorted(res["predictors"])}
    guarded_write(outdir / "REHEARSAL_RECORD.json", json.dumps(rec, indent=1) + "\n")
    print("rehearsal record:", outdir / "REHEARSAL_RECORD.json")
    if FROZEN_OUTDIR.exists() and any(FROZEN_OUTDIR.iterdir()):
        raise SystemExit("REHEARSAL INVARIANT VIOLATED: artifacts/independent is not empty")
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run-v10", action="store_true")
    ap.add_argument("--verify-manifest", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--confirm-frozen-run", action="store_true")
    ap.add_argument("--allow-host", action="store_true")
    ap.add_argument("--rehearsal", action="store_true")
    ap.add_argument("--rehearsal-dir")
    ap.add_argument("--write-fixture", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--worker")
    ap.add_argument("--only")
    ap.add_argument("--pairs")
    a = ap.parse_args(argv)
    if a.worker:
        if os.environ.get("P4_FROZEN_WORKER") != "1":
            raise SystemExit("REFUSED: --worker is internal to the frozen scoring run")
        _worker(a.worker, a.only, pathlib.Path(a.pairs) if a.pairs else None)
    elif a.dry_run_v10:
        dry_run_v10()
    elif a.verify_manifest:
        raise SystemExit(1 if fm.verify() else 0)
    elif a.write_fixture:
        write_fixture()
    elif a.rehearsal:
        if a.score or a.confirm_frozen_run:
            raise SystemExit("REFUSED: --rehearsal cannot be combined with --score/--confirm-frozen-run")
        rehearsal(a)
    elif a.score:
        frozen_run(a)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
