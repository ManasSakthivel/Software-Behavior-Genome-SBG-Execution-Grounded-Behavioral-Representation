#!/usr/bin/env python3.13
"""Phase 3.3d EXPLORATORY: simulation of the program-cluster percentile bootstrap (frozen sbg.statistics.cluster_bootstrap_ci, unchanged,
n_bootstrap=2000, per-simulation seed 42+sim_index) -- Type I error and coverage with the observed score structure.

Design (all choices fixed here, none tuned to reach a result)
  Clusters/sizes: DESIGN_k19 = the 19 V10 program sizes (pairs per program, from load_v10); DESIGN_k11 = the 11 V9c-val program sizes (load_val).
  A program with n pairs holds n/2 matched sets (one EQUIVALENT + one CHANGED member).
  Score of a pair: with prob p_zero(label) exactly 0, else lognormal: exp(delta*label + v_g + w_s + 1.0*Z), Z ~ N(0,1).
  Heterogeneity (documented, same in every scenario except 'null_homog'): cluster effect u_g ~ N(0, 0.75^2) on the zero-probability logit,
  v_g ~ N(0, 0.5^2) on the log scale; matched-set effect w_s ~ N(0, 0.5^2) shared by the two members of a set (matched pairing).
  Zero mass: observed on V10: 0.636 among EQUIVALENT, 0.056 among CHANGED, 0.346 overall (P2_16 population).  Scenario interpolation parameter t:
  p_zero(EQ) = 0.35 + 0.29 t, p_zero(CH) = 0.35 - 0.29 t (t=1 = the observed 0.64 / 0.06; t=0 = both 0.35).
  Scenarios:  null (t=0, delta=0, with heterogeneity; labels independent of scores; truth 0.5),
              null_homog (same, no cluster/set effects),
              A060 and A075 (delta=0, t calibrated so that the expected pooled AUROC is 0.60 / 0.75),
              A090 (t=1, delta calibrated so that the expected pooled AUROC is 0.90).
  Calibration: bisection on the mean pooled AUROC over 2000 calibration simulations; the reported 'true AUROC' is the mean pooled sample
  AUROC over 20000 fresh simulations of the calibrated scenario (estimand = expected pooled AUROC of this design; its MC SE is reported).
  Outputs per cell: P(CI excludes 0.5) (= Type I error under null, power otherwise), coverage of the true AUROC, mean CI width,
  Monte Carlo SE sqrt(p(1-p)/R).  R sims per cell = SIMS (3000) with 8 worker processes.
Run: PYTHONHASHSEED=0 python3.13 experiments/readiness/p3_3d_bootstrap_sim.py"""
from __future__ import annotations
import collections, json, math, multiprocessing as mp, pathlib, random, sys, time, platform
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final")); sys.path.insert(0, str(REPO / "experiments" / "readiness"))
from sbg.statistics import auroc, cluster_bootstrap_ci   # noqa: E402

SIMS, CAL_SIMS, TRUTH_SIMS, NBOOT, WORKERS, CHUNK, SEED = 3000, 2000, 20000, 2000, 8, 100, 20261214
SD_U, SD_V, SD_W = 0.75, 0.5, 0.5
LOGIT = lambda p: math.log(p / (1 - p))
EXPIT = lambda x: 1 / (1 + math.exp(-x))


def gen(rng, sizes, t, delta, hetero):
    s, y, c = [], [], []
    for g, n in enumerate(sizes):
        u = rng.gauss(0, SD_U) if hetero else 0.0
        v = rng.gauss(0, SD_V) if hetero else 0.0
        for _ in range(n // 2):
            w = rng.gauss(0, SD_W) if hetero else 0.0
            for lab, pz in ((0, 0.35 + 0.29 * t), (1, 0.35 - 0.29 * t)):
                z = rng.random() < EXPIT(LOGIT(pz) + u)
                s.append(0.0 if z else math.exp(delta * lab + v + w + rng.gauss(0, 1)))
                y.append(lab); c.append(f"g{g}")
    return s, y, c


def mean_auc(sizes, t, delta, hetero, n, seed):
    rng = random.Random(seed)
    a = []
    for _ in range(n):
        s, y, c = gen(rng, sizes, t, delta, hetero)
        a.append(auroc(s, y))
    m = sum(a) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in a) / (n - 1))
    return m, sd / math.sqrt(n)


def calibrate(sizes, target, kind):
    lo, hi = (0.0, 1.0) if kind == "t" else (0.0, 8.0)
    for _ in range(11):
        mid = (lo + hi) / 2
        m, _ = mean_auc(sizes, mid, 0.0, True, CAL_SIMS, SEED) if kind == "t" else mean_auc(sizes, 1.0, mid, True, CAL_SIMS, SEED)
        lo, hi = (mid, hi) if m < target else (lo, mid)
    return (lo + hi) / 2


def sim_chunk(task):
    cell, sizes, t, delta, hetero, i0, i1 = task
    out = []
    for i in range(i0, i1):
        rng = random.Random(f"{SEED}:{cell}:{i}")
        s, y, c = gen(rng, sizes, t, delta, hetero)
        lo, hi, ne = cluster_bootstrap_ci(s, y, c, n_bootstrap=NBOOT, seed=42 + i)
        out.append((auroc(s, y), lo, hi, ne))
    return cell, out


def truth_chunk(task):
    sizes, t, delta, hetero, k, n = task
    return mean_auc(sizes, t, delta, hetero, n, f"{SEED}:truth:{k}")[0:1] + (n,)


def main():
    import evaluate_v9 as e
    from p2_3_ablation import load_v10, load_val
    designs = {"k19_V10_sizes": sorted(collections.Counter(r["base_id"] for r in load_v10()).values()),
               "k11_V9c_val_sizes": sorted(collections.Counter(r["base_id"] for r in load_val()).values())}
    t0 = time.time()
    res = {"label": "EXPLORATORY simulation", "python": sys.version, "platform": platform.platform(), "sims_per_cell": SIMS, "n_bootstrap": NBOOT,
           "calibration_sims": CAL_SIMS, "truth_sims": TRUTH_SIMS, "workers": WORKERS, "seed": SEED, "bootstrap_seed_rule": "42 + simulation index",
           "heterogeneity_sd": {"zero_logit_cluster": SD_U, "log_scale_cluster": SD_V, "log_scale_matched_set": SD_W},
           "designs": designs, "cells": []}
    with mp.get_context("spawn").Pool(WORKERS) as pool:
        for dname, sizes in designs.items():
            cal = {"A060": ("t", calibrate(sizes, 0.60, "t")), "A075": ("t", calibrate(sizes, 0.75, "t")), "A090": ("delta", calibrate(sizes, 0.90, "delta"))}
            print(dname, "calibration", cal, round(time.time() - t0), "s", flush=True)
            scen = {"null": (0.0, 0.0, True), "null_homog": (0.0, 0.0, False)}
            for k, (kind, v) in cal.items():
                scen[k] = (v, 0.0, True) if kind == "t" else (1.0, v, True)
            for sname, (t, delta, het) in scen.items():
                # truth: 20000 sims split over the pool
                parts = pool.map(truth_chunk, [(sizes, t, delta, het, k, TRUTH_SIMS // WORKERS) for k in range(WORKERS)])
                truth = sum(p[0] for p in parts) / len(parts)
                tasks = [(f"{dname}:{sname}", sizes, t, delta, het, i, min(i + CHUNK, SIMS)) for i in range(0, SIMS, CHUNK)]
                rows = [r for _, rr in pool.imap_unordered(sim_chunk, tasks) for r in rr]
                R = len(rows)
                excl = sum(1 for a, lo, hi, ne in rows if lo > 0.5 or hi < 0.5) / R
                below = sum(1 for a, lo, hi, ne in rows if hi < 0.5) / R
                above = sum(1 for a, lo, hi, ne in rows if lo > 0.5) / R
                cov = sum(1 for a, lo, hi, ne in rows if lo <= truth <= hi) / R
                pa = [a for a, *_ in rows]
                ma = sum(pa) / R
                cell = {"design": dname, "n_clusters": len(sizes), "scenario": sname, "t_zero_mass": t, "delta": delta, "heterogeneity": het,
                        "true_auroc_expected_pooled": round(truth, 5),
                        "mean_pooled_auroc_in_sims": round(ma, 5), "sd_pooled_auroc_across_sims": round(math.sqrt(sum((x - ma) ** 2 for x in pa) / (R - 1)), 5),
                        "p_ci_excludes_0.5": round(excl, 4), "mc_se_excl": round(math.sqrt(excl * (1 - excl) / R), 4),
                        "p_ci_entirely_above_0.5": round(above, 4), "p_ci_entirely_below_0.5": round(below, 4),
                        "coverage_of_true_auroc": round(cov, 4), "mc_se_cov": round(math.sqrt(cov * (1 - cov) / R), 4),
                        "mean_ci_width": round(sum(hi - lo for a, lo, hi, ne in rows) / R, 4),
                        "min_n_effective_resamples": min(ne for *_, ne in rows), "n_sims": R}
                res["cells"].append(cell)
                print(json.dumps(cell), round(time.time() - t0), "s", flush=True)
    res["wall_seconds"] = round(time.time() - t0)
    (REPO / "artifacts/readiness/P3_3d_bootstrap_sim.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# P3.3d cluster-bootstrap simulation (EXPLORATORY)", "",
         f"Script experiments/readiness/p3_3d_bootstrap_sim.py; artifact artifacts/readiness/P3_3d_bootstrap_sim.json. {SIMS} simulations per cell, {NBOOT} bootstrap resamples each (frozen cluster_bootstrap_ci), 95% percentile CI. MC SE in parentheses.", "",
         "| design | scenario | true AUROC | P(CI excludes 0.5) | coverage of true AUROC | mean CI width |", "|---|---|---:|---:|---:|---:|"]
    for c in res["cells"]:
        L.append(f"| {c['design']} | {c['scenario']} | {c['true_auroc_expected_pooled']:.3f} | {c['p_ci_excludes_0.5']:.3f} ({c['mc_se_excl']:.3f}) | {c['coverage_of_true_auroc']:.3f} ({c['mc_se_cov']:.3f}) | {c['mean_ci_width']:.3f} |")
    (REPO / "reports/readiness/tables/P3_3d_bootstrap_sim.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
