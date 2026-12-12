#!/usr/bin/env python3
"""Phase 2.5 -- EXPLORATORY edit-size robustness on the frozen V10 population (638 pairs, 319 matched sets, 19 programs).
Run:  PYTHONHASHSEED=0 python3.13 -B experiments/readiness/p2_5_edit_size.py
Reads only frozen inputs (artifacts/final/pairs_v10_test_v6exp.jsonl, benchmark/datasets/v10_independent/pairs_test.jsonl,
artifacts/final/V10_MODELS_FROZEN.json); rebuilds the population exactly as experiments/final/evaluate_v10.py stage_run does and
asserts the frozen point estimates before computing anything new.  Writes only artifacts/readiness/P2_5_EDIT_SIZE.json and
reports/readiness/tables/P2_5_EDIT_SIZE.md.  Nothing here changes a threshold, weight, protocol or exclusion.

All resampling: program-cluster, seed 42, 2000 resamples.  Methods
 (a) STRATIFIED CI: e.strat (frozen exact-edit-size stratified AUROC, evaluate_v9.strat) inside a COPY of the loop of
     sbg.statistics.cluster_bootstrap_ci (sorted keys, rng.randrange, discard single-class resamples, same percentile indices).
     It is a copy, not a new method; only the statistic differs.
 (b) PAIR-LEVEL EDIT-BALANCED RESAMPLE (rule fixed before running): each replicate = resample programs with replacement (frozen loop);
     then, within each exact canonical edit value, the larger class is subsampled WITHOUT replacement to the size of the smaller class
     (random.Random(42) stream shared across replicates); strata with one class only are dropped.  AUROC of each predictor on the
     balanced sample.  The edit-size AUROC is 0.5 by construction (all within-stratum edit values tie); that is the check.
 (c) SECTION-6 BINS (STATISTICAL_PROTOCOL s6): bins from audit_recompute.EDIT_BINS; a bin is reported only if >=10 pairs and both
     labels; CI = frozen cluster_bootstrap_ci on the in-bin pairs; noise floor = frozen label_shuffle_noise_floor(n_shuffles=2000, seed 42).
 (d) LARGER-VARIANT FACT: per matched set compare edit(CHANGED partner) with edit(EQUIVALENT partner): strictly larger / equal / smaller;
     program-cluster bootstrap CI of each fraction.
"""

import collections, json, math, pathlib, random, sys, time
sys.dont_write_bytecode = True
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final"))
import evaluate_v9 as e                                                   # noqa: E402
import evaluate_v10 as v10                                                # noqa: E402
from edit_size_analysis import _edit_size                                 # noqa: E402
from static_baselines import token_multiset, ast_multiset, multiset_distance  # noqa: E402
from sbg.statistics import auroc, cluster_bootstrap_ci, label_shuffle_noise_floor   # noqa: E402
from audit_recompute import EDIT_BINS, _bin                                # noqa: E402
#                                        # noqa: E402

def sha(p): return e.sha(p)

def v10_population(with_models=True):
    """Return (pop, models, thresholds). pop rows: label, base_id, group, _edit, scores (incl. M_* logits from the FROZEN models)."""
    mf = json.loads(v10.MODELS.read_text())
    models, thr = mf["models"], mf["thresholds_youden_train"]
    meta = {m["pair_id"]: m for m in e.jl(v10.V10 / "pairs_test.jsonl")}
    scored = {r["pair_id"]: r for r in e.jl(v10.SCORED)}
    rows, cache = [], {}
    for pid, m in meta.items():
        r = scored[pid]
        if not r["evaluated"]:
            continue
        sc = dict(r["scores"]); sc["sbg_v6"], sc["sbg_state_v6"] = r["sbg_v6"], r["sbg_state_v6"]
        sc["edit"] = float(_edit_size(m["base_path"], m["variant_path"]))
        for pth in (m["base_path"], m["variant_path"]):
            if pth not in cache:
                src = (REPO / pth).read_text(); cache[pth] = (token_multiset(src), ast_multiset(src))
        sc["static_token"] = multiset_distance(cache[m["base_path"]][0], cache[m["variant_path"]][0])
        sc["static_ast"] = multiset_distance(cache[m["base_path"]][1], cache[m["variant_path"]][1])
        rows.append({"pair_id": pid, "base_id": m["base_id"], "label": int(m["semantic_relation"] == "CHANGED"),
                     "group": m["pair_id"] if m["semantic_relation"] == "EQUIVALENT" else m["matched_pair_id"],
                     "transformation_type": m["transformation_type"], "_edit": int(sc["edit"]), "scores": sc})
    ok = collections.defaultdict(list)
    for r in rows: ok[r["group"]].append(r)
    pop = [x for g in ok.values() if len(g) == 2 and {y["label"] for y in g} == {0, 1} for x in g]
    for r in pop:
        r["scores"]["edit_reversed"] = -r["scores"]["edit"]
        for n, m in models.items():
            r["scores"][f"M_{n}"] = e.lin_score(m, m["features"], r["scores"])
    return pop, models, thr


SEED, NB = 42, 2000
PREDS = ["sbg_v5", "sbg_v6", "sbg_state", "exception_fraction", "call_count", "coverage_size", "static_ast", "static_token", "edit"]
OUT = REPO / "artifacts" / "readiness" / "P2_5_EDIT_SIZE.json"
TAB = REPO / "reports" / "readiness" / "tables" / "P2_5_EDIT_SIZE.md"


def pctl(vals):
    """Same percentile indices as sbg.statistics.cluster_bootstrap_ci (alpha 0.05)."""
    vals = sorted(vals)
    return [round(vals[max(0, int(math.floor(0.025 * len(vals))))], 6), round(vals[min(len(vals) - 1, int(math.ceil(0.975 * len(vals))) - 1)], 6)]


def cluster_boot(pop, stat, n=NB, seed=SEED):
    """COPY of the sbg.statistics.cluster_bootstrap_ci loop with an arbitrary statistic stat(rows)->float|None."""
    by = collections.defaultdict(list)
    for i, r in enumerate(pop):
        by[r["base_id"]].append(i)
    keys = sorted(by)
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        idx = []
        for _ in keys:
            idx.extend(by[keys[rng.randrange(len(keys))]])
        sample = [pop[i] for i in idx]
        if 0 < sum(r["label"] for r in sample) < len(sample):
            v = stat(sample)
            if v is not None:
                out.append(v)
    return out


def strat_stat(pred):
    return lambda rows: e.strat(rows, pred)[0]


def balanced_resample(pop, preds, n=NB, seed=SEED):
    by = collections.defaultdict(list)
    for i, r in enumerate(pop):
        by[r["base_id"]].append(i)
    keys = sorted(by)
    rng = random.Random(seed)
    res = {p: [] for p in preds}
    kept_pairs, kept_prog = [], []
    for _ in range(n):
        idx = []
        for _ in keys:
            idx.extend(by[keys[rng.randrange(len(keys))]])
        strata = collections.defaultdict(lambda: ([], []))
        for i in idx:
            strata[pop[i]["_edit"]][pop[i]["label"]].append(i)
        sel = []
        for ed in sorted(strata):
            neg, pos = strata[ed]
            k = min(len(neg), len(pos))
            if k:
                sel += rng.sample(neg, k) + rng.sample(pos, k)
        if not sel:
            continue
        y = [pop[i]["label"] for i in sel]
        kept_pairs.append(len(sel)); kept_prog.append(len({pop[i]["base_id"] for i in sel}))
        for p in preds:
            res[p].append(auroc([pop[i]["scores"][p] for i in sel], y))
    return res, kept_pairs, kept_prog


def main():
    t0 = time.time()
    pop, models, thr = v10_population()
    frozen = json.loads((e.EV / "V10_INDEPENDENT_EVALUATION.json").read_text())
    sup = json.loads((e.EV / "V10_POSTHOC_SUPPLEMENT.json").read_text())
    out = {"artifact": "P2_5_EDIT_SIZE", "status": "EXPLORATORY (post-hoc on the frozen V10 population; no frozen artifact modified)",
           "seed": SEED, "n_resamples": NB, "n_pairs": len(pop), "n_programs": len({r["base_id"] for r in pop}), "n_matched_sets": len(pop) // 2,
           "inputs": {"scored": str(v10.SCORED.relative_to(REPO)), "scored_sha256": sha(v10.SCORED), "models": str(v10.MODELS.relative_to(REPO)),
                      "models_sha256": sha(v10.MODELS), "frozen_eval": "artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json"}}
    chk = {}
    for p in ("sbg_v5", "edit"):
        v = e.strat(pop, p)[0]
        want = frozen["edit_size_exact_stratified"][p]["auroc"]
        chk[f"strat_{p}"] = {"recomputed": v, "frozen": want, "match": abs(v - want) < 1e-9}
    s, y, c = e.vec(pop, "edit")
    chk["edit_auroc"] = {"recomputed": round(auroc(s, y), 6), "frozen": frozen["predictors"]["edit"]["auroc"], "match": round(auroc(s, y), 6) == frozen["predictors"]["edit"]["auroc"]}
    out["reproduction_check"] = chk
    assert all(v["match"] for v in chk.values()), chk
    A = {}
    for p in PREDS:
        pt, den = e.strat(pop, p)
        boot = cluster_boot(pop, strat_stat(p))
        A[p] = {"stratified_auroc": pt, "n_cross_label_comparisons": den, "ci95_cluster_bootstrap": pctl(boot), "n_effective": len(boot)}
    out["exact_stratified"] = A
    res, kp, kg = balanced_resample(pop, PREDS)
    B = {p: {"mean_auroc": round(sum(v) / len(v), 6), "ci95": pctl(v), "n_effective": len(v)} for p, v in res.items()}
    cnt = collections.defaultdict(set)
    for r in pop:
        cnt[r["_edit"]].add(r["label"])
    out["edit_balanced_resample"] = {"rule": "program-cluster resample, then per exact edit value subsample larger class to smaller class size (no replacement); seed 42, 2000",
                                     "mean_pairs_kept": round(sum(kp) / len(kp), 1), "min_pairs_kept": min(kp), "mean_programs_kept": round(sum(kg) / len(kg), 2),
                                     "unresampled_pairs_in_strata_with_both_labels": sum(1 for r in pop if len(cnt[r["_edit"]]) == 2),
                                     "predictors": B}
    bins = {}
    for i, (lo, hi) in enumerate(EDIT_BINS):
        rows = [r for r in pop if _bin(r["_edit"]) == i]
        npos = sum(r["label"] for r in rows); nneg = len(rows) - npos
        ent = {"range": [lo, hi if hi < 10 ** 9 else None], "n": len(rows), "n_changed": npos, "n_equivalent": nneg, "n_programs": len({r["base_id"] for r in rows}),
               "reported": bool(len(rows) >= 10 and npos and nneg)}
        if ent["reported"]:
            ent["predictors"] = {}
            for p in ("sbg_v5", "edit", "coverage_size", "exception_fraction"):
                s_, y_, c_ = e.vec(rows, p)
                lo_, hi_, ne = cluster_bootstrap_ci(s_, y_, c_, n_bootstrap=NB, seed=SEED)
                nf = label_shuffle_noise_floor(s_, y_, c_, n_shuffles=NB, seed=SEED)
                ent["predictors"][p] = {"auroc": round(auroc(s_, y_), 6), "ci95": [lo_, hi_], "n_boot_effective": ne, "noise_floor_p95": nf["p95"],
                                        "above_noise_floor_p95": bool(auroc(s_, y_) > nf["p95"])}
        bins[str(i)] = ent
    out["section6_bins"] = bins
    sets = collections.defaultdict(dict)
    for r in pop:
        sets[r["group"]][r["label"]] = r
    eq_groups = {g for g, v in sets.items() if v[1]["_edit"] == v[0]["_edit"]}
    sub = [r for r in pop if r["group"] in eq_groups]
    s_, y_, c_ = e.vec(sub, "sbg_v5")
    lo_, hi_, ne = cluster_bootstrap_ci(s_, y_, c_, n_bootstrap=NB, seed=SEED)
    conc = [1.0 if v[1]["scores"]["sbg_v5"] > v[0]["scores"]["sbg_v5"] else .5 if v[1]["scores"]["sbg_v5"] == v[0]["scores"]["sbg_v5"] else 0.0 for g, v in sets.items() if g in eq_groups]
    out["equal_edit_matched_sets_only"] = {"n_sets": len(eq_groups), "n_programs": len({r["base_id"] for r in sub}), "auroc_sbg_v5_pooled": round(auroc(s_, y_), 6),
                                           "ci95_cluster_bootstrap": [lo_, hi_], "n_boot_effective": ne,
                                           "within_set_concordance_sbg_v5": round(sum(conc) / len(conc), 6), "note": "small n; wide interval expected"}
    sl = [(v[1]["base_id"], v[1]["_edit"] - v[0]["_edit"]) for v in sets.values()]
    n = len(sl)
    by = collections.defaultdict(list)
    for b, d in sl:
        by[b].append(d)
    keys = sorted(by); rng = random.Random(SEED)
    boots = {"gt": [], "eq": []}
    for _ in range(NB):
        smp = [x for k in (keys[rng.randrange(len(keys))] for _ in keys) for x in by[k]]
        boots["gt"].append(sum(1 for d in smp if d > 0) / len(smp)); boots["eq"].append(sum(1 for d in smp if d == 0) / len(smp))
    gt, eqn, lt = sum(1 for _, d in sl if d > 0), sum(1 for _, d in sl if d == 0), sum(1 for _, d in sl if d < 0)
    diffs = collections.Counter(d for _, d in sl)
    out["larger_variant_fact"] = {"n_matched_sets": n, "changed_edit_strictly_larger": gt, "equal": eqn, "changed_edit_strictly_smaller": lt,
        "fraction_strictly_larger": round(gt / n, 4), "ci95_strictly_larger": pctl(boots["gt"]),
        "fraction_equal": round(eqn / n, 4), "ci95_equal": pctl(boots["eq"]), "fraction_strictly_smaller": round(lt / n, 4),
        "concordance_ties_half": round((gt + 0.5 * eqn) / n, 6),
        "frozen_fraction_sets_changed_edit_gt_equivalent_edit": sup["fraction_sets_changed_edit_gt_equivalent_edit"],
        "frozen_edit_concordance": frozen["matched_set_concordance"]["edit"]["concordance"],
        "mean_edit_difference_changed_minus_equivalent": round(sum(d for _, d in sl) / n, 3), "median_difference": sorted(d for _, d in sl)[n // 2],
        "difference_histogram": {str(k): diffs[k] for k in sorted(diffs)},
        "claims_ledger_check": {"A7_M1_value": 91.5, "recomputed_percent_1dp": round(100 * gt / n, 1),
                                "agrees_at_ledger_precision": round(100 * gt / n, 1) == 91.5,
                                "matrix_92pct_is_integer_rounding_of": round(100 * gt / n, 2)}}
    out["runtime_seconds"] = round(time.time() - t0, 1)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    write_table(out)
    print(json.dumps({k: out[k] for k in ("reproduction_check", "larger_variant_fact")}, indent=1)); print("runtime", out["runtime_seconds"])


def write_table(o):
    L = ["# P2.5 edit-size robustness on V10 (EXPLORATORY)", "",
         f"Source: `artifacts/readiness/P2_5_EDIT_SIZE.json` (script `experiments/readiness/p2_5_edit_size.py`). {o['n_pairs']} pairs, {o['n_matched_sets']} matched sets, {o['n_programs']} programs; program-cluster bootstrap, seed 42, 2000 resamples.", "",
         "## Exact edit-size-stratified AUROC with 95% cluster CI (the frozen output has the point estimate only)", "", "| predictor | stratified AUROC | 95% CI | comparisons |", "|---|---|---|---|"]
    for p, v in o["exact_stratified"].items():
        L.append(f"| {p} | {v['stratified_auroc']:.4f} | [{v['ci95_cluster_bootstrap'][0]:.4f}, {v['ci95_cluster_bootstrap'][1]:.4f}] | {int(v['n_cross_label_comparisons'])} |")
    b = o["edit_balanced_resample"]
    L += ["", "## Pair-level edit-size-balanced resample", "", f"Rule: {b['rule']}. Mean pairs kept per replicate {b['mean_pairs_kept']} (min {b['min_pairs_kept']}), mean programs {b['mean_programs_kept']}.", "",
          "| predictor | mean AUROC | 95% interval |", "|---|---|---|"]
    for p, v in b["predictors"].items():
        L.append(f"| {p} | {v['mean_auroc']:.4f} | [{v['ci95'][0]:.4f}, {v['ci95'][1]:.4f}] |")
    L += ["", "## Section-6 edit-size bins (>=10 pairs, both labels)", "", "| bin | range | n (CH/EQ) | programs | SBG V5 AUROC [95% CI] | noise p95 | above floor | edit AUROC |", "|---|---|---|---|---|---|---|---|"]
    for i, v in o["section6_bins"].items():
        rg = f"{v['range'][0]}-{v['range'][1] if v['range'][1] is not None else 'inf'}"
        if v["reported"]:
            q = v["predictors"]["sbg_v5"]; ed = v["predictors"]["edit"]
            L.append(f"| {i} | {rg} | {v['n']} ({v['n_changed']}/{v['n_equivalent']}) | {v['n_programs']} | {q['auroc']:.4f} [{q['ci95'][0]:.4f}, {q['ci95'][1]:.4f}] | {q['noise_floor_p95']:.4f} | {q['above_noise_floor_p95']} | {ed['auroc']:.4f} |")
        else:
            L.append(f"| {i} | {rg} | {v['n']} ({v['n_changed']}/{v['n_equivalent']}) | {v['n_programs']} | not reported | | | |")
    q = o["equal_edit_matched_sets_only"]
    L += ["", "## Matched sets with equal edit size", "", f"{q['n_sets']} sets, {q['n_programs']} programs; SBG V5 pooled AUROC {q['auroc_sbg_v5_pooled']:.4f} [{q['ci95_cluster_bootstrap'][0]:.4f}, {q['ci95_cluster_bootstrap'][1]:.4f}]; within-set concordance {q['within_set_concordance_sbg_v5']:.4f}. Small n.", ""]
    f = o["larger_variant_fact"]
    L += ["## Larger-variant fact (ledger A7 / M1)", "",
          f"Of {f['n_matched_sets']} matched sets the CHANGED variant has a strictly larger canonical edit in {f['changed_edit_strictly_larger']} ({100*f['fraction_strictly_larger']:.1f}%, 95% CI [{100*f['ci95_strictly_larger'][0]:.1f}, {100*f['ci95_strictly_larger'][1]:.1f}]), an equal edit in {f['equal']} ({100*f['fraction_equal']:.1f}%), a smaller edit in {f['changed_edit_strictly_smaller']}. Ties-as-half concordance {f['concordance_ties_half']:.4f} (frozen {f['frozen_edit_concordance']}). Mean edit difference {f['mean_edit_difference_changed_minus_equivalent']}.", "",
          f"The ledger value 91.5% (frozen `fraction_sets_changed_edit_gt_equivalent_edit` = {f['frozen_fraction_sets_changed_edit_gt_equivalent_edit']}) is reproduced; the matrix '92%' is the integer rounding of the same fraction ({100*f['fraction_strictly_larger']:.2f}%)."]
    TAB.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
