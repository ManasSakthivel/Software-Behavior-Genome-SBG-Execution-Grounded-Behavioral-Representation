#!/usr/bin/env python3
"""Phase 2.8 (EXPLORATORY): input sufficiency of inputs-only equivalence labels and SBG scores on V10.

Question: V10 labels are "equivalent / changed on the protocol's 11 inputs" (dynamic oracle,
benchmark/scripts/generate_v10_independent.py).  If only k < 11 of those inputs had been used,
(a) how many CHANGED labels would flip to "equivalent on the inputs seen", and
(b) how stable are the SBG AUROCs?

Nothing frozen is modified.  The frozen oracle (imported), frozen extraction (experiments/final/extraction.py,
PROTOCOL output_free_v8), frozen scorer (extraction.score_pair) and frozen statistics helpers
(sbg.statistics.auroc / cluster_bootstrap_ci, 2000 resamples, seed 42) are reused unchanged.  The only thing
varied is which of the 11 battery positions are traced.  Subsets are positional, drawn with
random.Random(f"42:{k}:{draw}"), and applied identically to base and variant.

Stages (all write only artifacts/readiness/P2_8_* ):
  oracle   full 11-input oracle for every V10 file (no SBG); label-flip analysis is derived from it
  score    re-trace + re-score every pair on each subset (<= 4 worker processes)
  analyze  label flips, AUROC mean/spread/cluster-bootstrap CI, tables

    PYTHONHASHSEED=0 python3.13 experiments/readiness/p2_8_input_sufficiency.py oracle
    PYTHONHASHSEED=0 python3.13 experiments/readiness/p2_8_input_sufficiency.py score
    PYTHONHASHSEED=0 python3.13 experiments/readiness/p2_8_input_sufficiency.py analyze
"""
from __future__ import annotations

import collections
import json
import math
import multiprocessing as mp
import pathlib
import random
import re
import statistics
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
ART = REPO / "artifacts" / "readiness"
TAB = REPO / "reports" / "readiness" / "tables"
V10 = REPO / "benchmark" / "datasets" / "v10_independent" / "pairs_test.jsonl"
FROZEN_SCORES = REPO / "artifacts" / "final" / "pairs_v10_test_v6exp.jsonl"
ORACLE_JSON = ART / "P2_8_oracle_full.json"
RAW_JSON = ART / "P2_8_raw_scores.json"
OUT_JSON = ART / "P2_8_input_sufficiency.json"

SEED, NBOOT = 42, 2000
BATTERY = 11
SIZES = [1, 2, 3, 5, 7, 9]
DRAWS = 5
WORKERS = 4
# Temporal genome is O(U^2 L^2) (sbg/v5/temporal_genome_v5.py:374-382).  A record whose call_count (frozen stats
# field, total call events over all traces) exceeds this skips the temporal component; the pair then has no
# sbg_v5 / sbg_temporal and is listed as excluded from the V5 tier.  Largest V10 base program: 5520 (0.6 s).
CALL_CAP = 6000
PREDICTORS_CHEAP = ["sbg_v3", "sbg_state", "exception_fraction", "call_count", "coverage_size"]
PREDICTORS_V5 = ["sbg_v5", "sbg_temporal"]


def jl(p):
    return [json.loads(x) for x in pathlib.Path(p).read_text().splitlines() if x.strip()]


def subset(k, d):
    if k >= BATTERY:
        return list(range(BATTERY))
    return sorted(random.Random(f"{SEED}:{k}:{d}").sample(range(BATTERY), k))


def configs():
    cs = [("full", BATTERY, 0)]
    cs += [(f"k{k}_d{d}", k, d) for k in SIZES for d in range(DRAWS)]
    return cs


# ------------------------------------------------------------------ oracle
def stage_oracle():
    import benchmark.scripts.generate_v10_independent as g          # frozen oracle, imported not copied
    meta = jl(V10)
    files = sorted({m["base_path"] for m in meta} | {m["variant_path"] for m in meta})
    out, t0 = {}, time.time()
    for f in files:
        o = g.oracle(REPO / f)
        out[f] = None if o is None else [list(x) for x in o]
    ART.mkdir(parents=True, exist_ok=True)
    ORACLE_JSON.write_text(json.dumps({"n_files": len(out), "oracle": out}) + "\n")
    print(f"oracle: {len(out)} files in {time.time() - t0:.1f}s; unusable={sum(v is None for v in out.values())}")


# ------------------------------------------------------------------ score
def _worker(prog):
    from experiments.final import extraction as ex
    from experiments.final.entry_policy import select_entry_structural, EntryPointError

    gated = set()
    orig_t = ex.extract_temporal

    def gated_temporal(events, program_id=None):
        if sum(1 for e in events if e["event_type"] == "call") > CALL_CAP:
            gated.add(program_id)
            return None
        return orig_t(events, program_id=program_id)
    ex.extract_temporal = gated_temporal

    meta = [m for m in jl(V10) if m["base_id"] == prog]
    paths = sorted({m["base_path"] for m in meta} | {m["variant_path"] for m in meta})
    rows, t0 = [], time.time()

    def record(path, idx):
        re.purge()
        p = REPO / path
        module, kind, detail = ex._load_module(p)
        if module is None:
            return ex.ProgramRecord(path=path, ok=False, failure_kind=kind, failure_detail=detail)
        try:
            dec = select_entry_structural(p.read_text())
        except EntryPointError as exc:
            return ex.ProgramRecord(path=path, ok=False, failure_kind=exc.kind, failure_detail=str(exc))
        fn = getattr(module, dec.name, None)
        if not callable(fn):
            return ex.ProgramRecord(path=path, ok=False, failure_kind="no_entry_function")
        full = dec.inputs
        inputs = [full[i] for i in idx] if len(full) == BATTERY else None
        if inputs is None:
            return ex.ProgramRecord(path=path, ok=False, failure_kind="battery_size_not_11",
                                    failure_detail=str(len(full)))
        if inputs == [None] or (len(inputs) and inputs[0] is None):
            traced = lambda _i: fn()                                       # noqa: E731
        elif isinstance(inputs[0], tuple):
            traced = lambda a: fn(*a)                                      # noqa: E731
        else:
            traced = fn
        return ex._trace_and_record(path, {}, "output_free_v8", fn, f"structural:{dec.structural_id}",
                                    traced, inputs, entry_detail=dec.detail())

    for name, k, d in configs():
        idx = subset(k, d)
        recs = {}
        for path in paths:
            before = set(gated)
            recs[path] = record(path, idx)
            recs[path].stats["_temporal_gated"] = bool(gated - before) or (
                recs[path].ok and recs[path].stats.get("call_count", 0) > CALL_CAP)
        for m in meta:
            A, B = recs[m["base_path"]], recs[m["variant_path"]]
            row = {"pair_id": m["pair_id"], "config": name, "k": k, "draw": d, "idx": idx,
                   "base_call_count": A.stats.get("call_count"), "variant_call_count": B.stats.get("call_count")}
            sc = ex.score_pair(A, B)
            if sc is None:
                row.update(evaluated=False, failure=[A.failure_kind, B.failure_kind])
            else:
                gate = bool(A.stats.get("_temporal_gated") or B.stats.get("_temporal_gated"))
                v5 = bool(sc["v5_full"]) and not gate
                row.update(evaluated=True, v5_tier=v5, temporal_gated=gate,
                           scores={p: sc[p] for p in PREDICTORS_CHEAP},
                           sbg_v5=sc["sbg_v5"] if v5 else None, sbg_temporal=sc["sbg_temporal"] if v5 else None)
            rows.append(row)
    return prog, rows, time.time() - t0


def stage_score():
    progs = sorted({m["base_id"] for m in jl(V10)})
    # most expensive first (largest frozen base call_count), purely a scheduling order
    heavy = ["sort_stooge_sort", "sort_gravity_bead", "ds_union_find", "ds_min_heap_array", "sort_tree_sort"]
    progs = heavy + [p for p in progs if p not in heavy]
    allrows, times = [], {}
    t0 = time.time()
    with mp.get_context("spawn").Pool(WORKERS, maxtasksperchild=1) as pool:
        for prog, rows, dt in pool.imap_unordered(_worker, progs):
            allrows += rows
            times[prog] = round(dt, 1)
            print(f"  {prog}: {len(rows)} rows, {dt:.0f}s (elapsed {time.time() - t0:.0f}s)", flush=True)
    RAW_JSON.write_text(json.dumps({"call_cap": CALL_CAP, "program_seconds": times,
                                    "total_seconds": round(time.time() - t0, 1), "rows": allrows}) + "\n")
    print("score done", round(time.time() - t0), "s")


# ------------------------------------------------------------------ analyze
def sd(x):
    return statistics.pstdev(x) if len(x) > 1 else 0.0


def msd(x):
    return {"mean": round(statistics.fmean(x), 6), "sd": round(sd(x), 6), "min": round(min(x), 6), "max": round(max(x), 6)}


def stage_analyze():
    from sbg.statistics import auroc, cluster_bootstrap_ci
    meta = {m["pair_id"]: m for m in jl(V10)}
    frozen = {r["pair_id"]: r for r in jl(FROZEN_SCORES)}
    orc = json.loads(ORACLE_JSON.read_text())["oracle"]
    raw = json.loads(RAW_JSON.read_text())
    byc = collections.defaultdict(dict)
    for r in raw["rows"]:
        byc[r["config"]][r["pair_id"]] = r

    # frozen matched population (identical to experiments/final/evaluate_v10.py)
    grp = collections.defaultdict(list)
    for pid, m in meta.items():
        if frozen[pid]["evaluated"]:
            grp[m["pair_id"] if m["semantic_relation"] == "EQUIVALENT" else m["matched_pair_id"]].append(pid)
    pop = [p for g in grp.values() if len(g) == 2 and {meta[p]["semantic_relation"] for p in g} == {"EQUIVALENT", "CHANGED"} for p in g]
    y0 = {p: int(meta[p]["semantic_relation"] == "CHANGED") for p in pop}

    # ---- oracle diffs per pair
    diffs = {}
    unusable = []
    for p in pop:
        ob, ov = orc[meta[p]["base_path"]], orc[meta[p]["variant_path"]]
        if ob is None or ov is None:
            unusable.append(p)
            continue
        diffs[p] = [i for i in range(BATTERY) if ob[i] != ov[i]]
    ch = [p for p in pop if y0[p] == 1 and p in diffs]
    eq = [p for p in pop if y0[p] == 0 and p in diffs]
    consistency = {"n_pairs_in_population": len(pop), "oracle_unusable_pairs": unusable,
                   "EQ_pairs_with_any_diff_on_full_inputs": [p for p in eq if diffs[p]],
                   "CH_pairs_with_no_diff_on_full_inputs": [p for p in ch if not diffs[p]]}

    ndiff = {p: len(diffs[p]) for p in ch}
    hist = collections.Counter(ndiff.values())

    def exact_flip(k):                       # P(random k-subset misses every differing input), averaged over CH pairs
        return statistics.fmean(math.comb(BATTERY - m, k) / math.comb(BATTERY, k) for m in ndiff.values())

    label_flip = {}
    for k in SIZES:
        per_draw = []
        by_sc, by_prog = collections.defaultdict(list), collections.defaultdict(list)
        for d in range(DRAWS):
            S = set(subset(k, d))
            fl = {p: not (S & set(diffs[p])) for p in ch}
            per_draw.append(sum(fl.values()) / len(ch))
            for p in ch:
                by_sc[meta[p]["sc_type"]].append(fl[p])
                by_prog[meta[p]["base_id"]].append(fl[p])
        label_flip[str(k)] = {"flip_rate_CH_to_equivalent_per_draw": [round(v, 4) for v in per_draw], **msd(per_draw),
                              "exact_expected_flip_rate_all_subsets": round(exact_flip(k), 4),
                              "by_sc_type": {a: round(sum(v) / len(v), 4) for a, v in sorted(by_sc.items())},
                              "by_program": {a: round(sum(v) / len(v), 4) for a, v in sorted(by_prog.items())}}
    # fully-oracle-label check: EQ pairs never flip by construction (subset of an all-equal list)
    label_flip["EQ_flip_rate_all_sizes"] = 0.0 if not consistency["EQ_pairs_with_any_diff_on_full_inputs"] else None

    # ---- frozen reproduction at full inputs
    fcfg = byc["full"]
    rep = {}
    for pred in ("sbg_v5", "sbg_v3", "sbg_state", "sbg_temporal"):
        dif, n = [], 0
        for p in pop:
            r = fcfg[p]
            if not r["evaluated"]:
                continue
            new = r["scores"][pred] if pred in r["scores"] else r.get(pred)
            if new is None:
                continue
            n += 1
            dif.append(abs(new - frozen[p]["scores"][pred]))
        rep[pred] = {"n_compared": n, "max_abs_diff": max(dif) if dif else None, "n_exact": sum(1 for v in dif if v == 0)}
    tier_b = {p for p in pop if fcfg[p]["evaluated"] and fcfg[p]["v5_tier"]}
    excluded_v5 = {p: ("not evaluated" if not fcfg[p]["evaluated"] else
                       f"temporal skipped: call_count {fcfg[p]['base_call_count']}/{fcfg[p]['variant_call_count']} > {CALL_CAP}"
                       if fcfg[p]["temporal_gated"] else "v5_full false (frozen definition fallback)")
                   for p in pop if p not in tier_b}

    def score_of(r, pred):
        if pred in ("sbg_v5", "sbg_temporal"):
            return r.get(pred)
        return r["scores"][pred]

    def lab_subset(p, S):
        return int(bool(set(S) & set(diffs[p]))) if y0[p] == 1 else 0

    def auc_for(cfg, pred, scheme, with_ci):
        rows = byc[cfg]
        ps = [p for p in pop if p in diffs and rows[p]["evaluated"] and score_of(rows[p], pred) is not None
              and (pred not in PREDICTORS_V5 or p in tier_b)]
        S = rows[ps[0]]["idx"] if ps else []
        s = [score_of(rows[p], pred) for p in ps]
        y = [y0[p] if scheme == "full_labels" else lab_subset(p, S) for p in ps]
        c = [meta[p]["base_id"] for p in ps]
        if len(set(y)) < 2:
            return None
        out = {"n": len(ps), "n_pos": sum(y), "auroc": round(auroc(s, y), 6)}
        if with_ci:
            lo, hi, ne = cluster_bootstrap_ci(s, y, c, n_bootstrap=NBOOT, seed=SEED)
            out.update(ci_lo=lo, ci_hi=hi, ci_n_effective=ne)
        return out

    ci_preds = {"sbg_v5", "sbg_state"}
    all_preds = PREDICTORS_V5 + ["sbg_v3", "sbg_state", "exception_fraction", "call_count", "coverage_size"]
    auc = {}
    for scheme in ("full_labels", "subset_oracle_labels"):
        auc[scheme] = {}
        for pred in all_preds:
            auc[scheme][pred] = {}
            for name, k, d in configs():
                if name == "full" and scheme == "subset_oracle_labels":
                    continue
                auc[scheme][pred][name] = auc_for(name, pred, scheme, pred in ci_preds)
    summary = {}
    for scheme in auc:
        summary[scheme] = {}
        for pred in all_preds:
            summary[scheme][pred] = {}
            full = auc["full_labels"][pred]["full"]
            summary[scheme][pred]["full_inputs"] = full
            for k in SIZES:
                v = [auc[scheme][pred][f"k{k}_d{d}"] for d in range(DRAWS)]
                v = [x for x in v if x]
                if not v:
                    summary[scheme][pred][str(k)] = None
                    continue
                a = [x["auroc"] for x in v]
                e = {"n_draws": len(v), "auroc": msd(a), "mean_n": round(statistics.fmean(x["n"] for x in v), 1),
                     "auroc_minus_full_mean": round(statistics.fmean(a) - full["auroc"], 6)}
                if pred in ci_preds:
                    e["ci_lo_mean"] = round(statistics.fmean(x["ci_lo"] for x in v), 6)
                    e["ci_hi_mean"] = round(statistics.fmean(x["ci_hi"] for x in v), 6)
                    e["ci_width_mean"] = round(statistics.fmean(x["ci_hi"] - x["ci_lo"] for x in v), 6)
                    e["frac_draws_ci_excludes_0.5"] = round(sum(1 for x in v if x["ci_lo"] > 0.5) / len(v), 3)
                summary[scheme][pred][str(k)] = e

    # failures per config
    fail = {n: sum(1 for p in pop if not byc[n][p]["evaluated"]) for n in byc}
    res = {"artifact": "P2_8_INPUT_SUFFICIENCY", "status": "EXPLORATORY (not frozen, not confirmatory)",
           "dataset": "V10 independent test (benchmark/datasets/v10_independent), frozen matched population",
           "design": {"sizes": SIZES, "draws_per_size": DRAWS, "seed": SEED, "subset_rule": "random.Random('42:k:draw').sample(range(11),k), positional, same for base and variant",
                      "n_bootstrap": NBOOT, "call_cap_temporal": CALL_CAP, "ci": "sbg.statistics.cluster_bootstrap_ci, cluster=base program"},
           "population": {"n_pairs": len(pop), "n_programs": len({meta[p]['base_id'] for p in pop}),
                          "n_changed": sum(y0.values())},
           "oracle_consistency_full_inputs": consistency,
           "changed_pairs_by_number_of_differing_inputs_of_11": {str(k): v for k, v in sorted(hist.items())},
           "label_flip": label_flip, "frozen_reproduction_at_full_inputs": rep,
           "v5_tier": {"n_pairs_in_tier": len(tier_b), "n_pairs_excluded": len(excluded_v5), "excluded": excluded_v5},
           "unevaluated_pairs_per_config": fail,
           "auroc_summary": summary, "auroc_per_config": auc, "raw_scores_file": "artifacts/readiness/P2_8_raw_scores.json",
           "scoring_wall_seconds": raw["total_seconds"], "program_seconds": raw["program_seconds"]}
    OUT_JSON.write_text(json.dumps(res, indent=1) + "\n")
    write_tables(res)
    print("analyze done ->", OUT_JSON.relative_to(REPO))


def write_tables(res):
    L = ["# P2.8 input sufficiency (V10, EXPLORATORY)", "",
         f"Population: {res['population']['n_pairs']} pairs ({res['population']['n_changed']} CHANGED), "
         f"{res['population']['n_programs']} programs. {res['design']['draws_per_size']} random positional subsets per size, seed 42.", "",
         "## Label flip (CHANGED pair no longer differs from base on the k inputs seen)", "",
         "| k inputs | flip rate mean | sd | min | max | exact expectation |", "|---:|---:|---:|---:|---:|---:|"]
    for k in SIZES:
        f = res["label_flip"][str(k)]
        L.append(f"| {k} | {f['mean']:.3f} | {f['sd']:.3f} | {f['min']:.3f} | {f['max']:.3f} | {f['exact_expected_flip_rate_all_subsets']:.3f} |")
    L += ["", "EQUIVALENT labels never flip (a subset of an all-equal input list is all-equal).", "",
          "CHANGED pairs by number of the 11 inputs on which the oracle differs: "
          + ", ".join(f"{k}: {v}" for k, v in res["changed_pairs_by_number_of_differing_inputs_of_11"].items()), ""]
    for scheme, title in (("full_labels", "A. full-input labels, subset-input scores"),
                          ("subset_oracle_labels", "B. subset-oracle labels, subset-input scores")):
        L += [f"## AUROC: {title}", "",
              "| predictor | k | mean | sd | min | max | mean CI (cluster bootstrap) | CI excludes 0.5 |", "|---|---:|---:|---:|---:|---:|---|---:|"]
        for pred, d in res["auroc_summary"][scheme].items():
            fu = d["full_inputs"]
            ci = f"[{fu['ci_lo']:.3f}, {fu['ci_hi']:.3f}]" if "ci_lo" in fu else ""
            L.append(f"| {pred} | 11 (full) | {fu['auroc']:.4f} | | | | {ci} | |")
            for k in SIZES:
                e = d[str(k)]
                if e is None:
                    continue
                ci = f"[{e['ci_lo_mean']:.3f}, {e['ci_hi_mean']:.3f}]" if "ci_lo_mean" in e else ""
                ex_ = f"{e['frac_draws_ci_excludes_0.5']:.1f}" if "ci_lo_mean" in e else ""
                L.append(f"| {pred} | {k} | {e['auroc']['mean']:.4f} | {e['auroc']['sd']:.4f} | {e['auroc']['min']:.4f} | {e['auroc']['max']:.4f} | {ci} | {ex_} |")
        L.append("")
    (TAB / "P2_8_input_sufficiency.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    {"oracle": stage_oracle, "score": stage_score, "analyze": stage_analyze}[sys.argv[1]]()
