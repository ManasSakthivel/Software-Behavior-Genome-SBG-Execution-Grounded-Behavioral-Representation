#!/usr/bin/env python3
"""Phase 2.9 -- EXPLORATORY power / minimum detectable effect for H4 on V10 with 19 program clusters.

H4 DEFINITION (V10, verbatim from experiments/final/evaluate_v10.py docstring, pinned by artifacts/final/FREEZE_V10.json):
    H4  AUROC(M_EX+V5) - AUROC(M_EX)      tested two-sided with the frozen paired program-cluster bootstrap
    (sbg.statistics.paired_cluster_bootstrap_delta, 2000 resamples, seed 42), Holm over H1..H6 (alpha 0.05).
    M_EX = logistic on [edit, exception_fraction, call_count, coverage_size]; M_EX+V5 adds sbg_v5; both frozen in V10_MODELS_FROZEN.json.
    (The V9 H4, AUROC(M_ESX)-AUROC(M_EX) on 11 val programs, is a different test; docs/current/PHASE2_PREREGISTRATION.md contains no H4.)

Methods (fixed before running):
 M1 ANALYTIC / location-shift: SE = standard deviation of the frozen paired cluster-bootstrap distribution of delta (replicating the frozen loop with
    seed 42; verified to reproduce the frozen delta and CI exactly).  Under a normal approximation with SE independent of the true delta,
    power(d) = Phi(d/SE - z) + Phi(-d/SE - z), z = z_{1-alpha/2};  MDE(power) = (z_{1-alpha/2} + z_power) * SE.  alpha in {0.05, 0.05/6 (Holm worst case, 6 tests)}.
 M2 SIMULATION (seed 42): a semi-parametric study generator that keeps V10's cluster/label/score structure.  A = frozen M_EX logit.
    Score B_a = A + a*Z, Z = standardised sbg_v5 (changed from the first draft's D, which cannot exceed ~0.01: scaling D only reweights an increment that
    is itself ~0 AUROC).  a is bisected on [0, argmax_a delta(a)] where delta(a) is increasing.  For each target true delta d, a is found by bisection so that AUROC(B_a) - AUROC(A) = d on the full V10 sample.  Each simulated
    study draws 19 programs with replacement from the 19 V10 programs, then runs the FROZEN paired cluster bootstrap test (inner 400 resamples, seed 42,
    p_two_sided); power = fraction of simulated studies with p < alpha.  Effects larger than the maximum of delta(a) are reported as unreachable.
    CAVEAT (found on running): the simulated sd of the delta estimate (~0.007-0.015 for d<=0.07) is 2-5x smaller than the OBSERVED H4 bootstrap SE (0.036)
    because the generator adds a homogeneous signal, whereas the observed H4 delta varies strongly across programs.  M2 is therefore an OPTIMISTIC lower bound on the MDE;
    M1 (SE taken from the observed H4 bootstrap) is the primary MDE.  Limitation: the generator inherits V10's own heterogeneity; the null (d=0) is degenerate (B=A) so type-I error is not simulated.
Writes artifacts/readiness/P2_9_POWER.json and reports/readiness/tables/P2_9_POWER.md.  Run: PYTHONHASHSEED=0 python3.13 -B experiments/readiness/p2_9_power.py
"""
import collections, json, math, pathlib, random, statistics, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from p2_5_edit_size import v10_population, e, REPO, sha, auroc            # noqa: E402
from sbg.statistics import paired_cluster_bootstrap_delta                  # noqa: E402

OUT = REPO / "artifacts" / "readiness" / "P2_9_POWER.json"
TAB = REPO / "reports" / "readiness" / "tables" / "P2_9_POWER.md"
ND = statistics.NormalDist()
SEED, NB = 42, 2000
N_SIM, INNER = 200, 400
TARGETS = [0.02, 0.03, 0.05, 0.07, 0.10, 0.12, 0.15]


def boot_deltas(a, b, y, cl, n=NB, seed=SEED):
    """Replicates the loop of sbg.statistics.paired_cluster_bootstrap_delta and returns the raw delta list."""
    by = collections.defaultdict(list)
    for i, k in enumerate(cl):
        by[k].append(i)
    keys = sorted(by); rng = random.Random(seed); out = []
    for _ in range(n):
        idx = []
        for _ in keys:
            idx.extend(by[keys[rng.randrange(len(keys))]])
        yy = [y[i] for i in idx]
        if 0 < sum(yy) < len(yy):
            out.append(auroc([a[i] for i in idx], yy) - auroc([b[i] for i in idx], yy))
    return out


def q(vals, p):
    return vals[min(len(vals) - 1, max(0, int(p * len(vals))))]


def power_normal(d, se, alpha):
    z = ND.inv_cdf(1 - alpha / 2)
    return ND.cdf(d / se - z) + ND.cdf(-d / se - z)


def main():
    t0 = time.time()
    pop, models, thr = v10_population()
    frozen = json.loads((e.EV / "V10_INDEPENDENT_EVALUATION.json").read_text())["pre_declared_tests"]["deltas"]["H4_EX+V5_minus_EX"]
    y = [r["label"] for r in pop]; cl = [r["base_id"] for r in pop]
    A = [r["scores"]["M_EX"] for r in pop]; Bv = [r["scores"]["M_EX+V5"] for r in pop]
    d_obs = auroc(Bv, y) - auroc(A, y)
    ds = sorted(boot_deltas(Bv, A, y, cl))
    lo, hi = round(q(ds, 0.025), 6), round(ds[min(len(ds) - 1, int(math.ceil(0.975 * len(ds))) - 1)], 6)
    assert round(d_obs, 6) == frozen["delta"] and (lo, hi) == (frozen["ci_lower"], frozen["ci_upper"]), (d_obs, lo, hi, frozen)
    se = statistics.pstdev(ds); n_prog = len(set(cl))
    alphas = {"alpha_0.05": 0.05, "alpha_0.05_over_6_holm_worst_case": 0.05 / 6}
    out = {"artifact": "P2_9_POWER", "status": "EXPLORATORY", "seed": SEED,
           "H4_definition": "AUROC(M_EX+V5) - AUROC(M_EX) on V10 matched sets, two-sided paired program-cluster bootstrap (2000, seed 42), Holm over H1-H6; evaluate_v10.py docstring; FREEZE_V10.json pins the script",
           "n_programs": n_prog, "n_pairs": len(pop), "observed": {"delta": frozen["delta"], "ci95": [frozen["ci_lower"], frozen["ci_upper"]], "p_two_sided": frozen["p_two_sided"], "reproduced_exactly": True},
           "bootstrap_se_of_delta": round(se, 6), "bootstrap_delta_percentiles": {"0.4%": round(q(ds, 0.00417), 6), "2.5%": lo, "97.5%": hi, "99.6%": round(q(ds, 0.99583), 6)}}
    # M1 analytic
    M1 = {}
    for name, a in alphas.items():
        z = ND.inv_cdf(1 - a / 2)
        M1[name] = {"alpha": round(a, 6), "mde_power80": round((z + ND.inv_cdf(0.8)) * se, 4), "mde_power90": round((z + ND.inv_cdf(0.9)) * se, 4),
                    "power_at": {str(d): round(power_normal(d, se, a), 3) for d in (0.006299, 0.02, 0.03, 0.05, 0.07, 0.10)}}
    out["M1_analytic_normal"] = M1
    # exclusions (what the observed interval rules out)
    lo_h, hi_h = round(q(ds, 0.5 * 0.05 / 6), 6), round(ds[min(len(ds) - 1, int(math.ceil((1 - 0.5 * 0.05 / 6) * len(ds))) - 1)], 6)
    excl = {"ci95": [lo, hi], "ci_holm_worst_case_1-0.05/6": [lo_h, hi_h],
            "excludes_true_delta_ge": round(hi, 4), "excludes_true_delta_le": round(lo, 4),
            "holm_level_excludes_true_delta_ge": round(hi_h, 4), "holm_level_excludes_true_delta_le": round(lo_h, 4),
            "effect_sizes_checked": {str(d): {"excluded_by_95_ci": not (lo <= d <= hi), "excluded_by_holm_level_ci": not (lo_h <= d <= hi_h)} for d in (0.006299, 0.019, 0.021, 0.03, 0.05, 0.07, 0.10)},
            "context": {"V9_dev_H4": 0.019, "V9c_val_H4": 0.021, "note": "those values are inside the observed interval, so they are NOT excluded"},
            "interval_is_not_equivalence_test": "no equivalence margin was pre-declared; exclusion statements are descriptive of the percentile interval"}
    out["observed_interval_exclusions"] = excl
    # M2 simulation
    sv = [r["scores"]["sbg_v5"] for r in pop]; mu = sum(sv) / len(sv); sd = statistics.pstdev(sv)
    D = [(x - mu) / sd for x in sv]          # standardised sbg_v5 (the signal whose added value is tested)
    def delta_of(a, sub=None):
        s = [x + a * d for x, d in zip(A, D)]
        return auroc(s, y) - auroc(A, y)
    grid = [0.01 * 1.1 ** k for k in range(120)]           # a from 0.01 to ~850; delta(a) rises then falls toward AUROC(sbg_v5)-AUROC(A)
    amax = max(grid, key=delta_of)
    reach = delta_of(amax)
    sims = {}
    by = collections.defaultdict(list)
    for i, c in enumerate(cl):
        by[c].append(i)
    keys = sorted(by); rng = random.Random(SEED)
    for d in TARGETS:
        if reach < d:
            sims[str(d)] = {"reachable": False, "max_reachable_delta": round(reach, 4)}; continue
        lo_a, hi_a = 0.0, amax
        for _ in range(60):
            mid = (lo_a + hi_a) / 2
            if delta_of(mid) < d: lo_a = mid
            else: hi_a = mid
        a = (lo_a + hi_a) / 2
        B2 = [x + a * dd for x, dd in zip(A, D)]
        rej05 = rejH = 0; ests = []
        for s_ in range(N_SIM):
            idx, cc = [], []
            for k, g in enumerate(rng.randrange(len(keys)) for _ in keys):
                for i in by[keys[g]]:
                    idx.append(i); cc.append(f"{keys[g]}#{k}")
            ys = [y[i] for i in idx]
            if not (0 < sum(ys) < len(ys)):
                continue
            r = paired_cluster_bootstrap_delta([B2[i] for i in idx], [A[i] for i in idx], ys, cc, n_bootstrap=INNER, seed=SEED)
            ests.append(r["delta"])
            if r["p_two_sided"] is not None:
                rej05 += r["p_two_sided"] < 0.05; rejH += r["p_two_sided"] < 0.05 / 6
        sims[str(d)] = {"reachable": True, "scale_a": round(a, 4), "n_sims": len(ests), "power_alpha_0.05": round(rej05 / len(ests), 3), "power_holm_worst_case": round(rejH / len(ests), 3),
                        "mean_estimated_delta": round(sum(ests) / len(ests), 4), "sd_estimated_delta": round(statistics.pstdev(ests), 4)}
        print(d, sims[str(d)], f"{time.time()-t0:.0f}s", flush=True)
    out["M2_simulation"] = {"n_sims_per_effect": N_SIM, "inner_bootstrap": INNER, "targets": TARGETS, "results": sims, "max_reachable_delta": round(reach, 4)}
    pw = [(float(k), v["power_alpha_0.05"]) for k, v in sims.items() if v.get("reachable")]
    out["M2_simulation"]["smallest_target_with_power_ge_0.8_at_alpha_0.05"] = next((d for d, p in pw if p >= 0.8), None)
    out["M2_simulation"]["smallest_target_with_power_ge_0.8_holm_worst_case"] = next((float(k) for k, v in sims.items() if v.get("reachable") and v["power_holm_worst_case"] >= 0.8), None)
    out["interpretation"] = {"primary_mde": "M1 analytic, SE from the observed H4 paired bootstrap: ~0.10 (alpha 0.05, 80% power), ~0.12 (Holm worst case)",
        "M2_is_optimistic": "simulated estimator sd is far below the observed bootstrap SE (homogeneous injected signal); its high power at small d does not describe H4's real between-program heterogeneity"}
    out["runtime_seconds"] = round(time.time() - t0, 1)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    write_table(out)


def write_table(o):
    m1 = o["M1_analytic_normal"]; ex = o["observed_interval_exclusions"]; s = o["M2_simulation"]
    L = ["# P2.9 power and minimum detectable effect for H4 (V10, 19 programs) -- EXPLORATORY", "",
         f"H4: {o['H4_definition']}.", "", f"Observed: delta {o['observed']['delta']} [{o['observed']['ci95'][0]}, {o['observed']['ci95'][1]}], p {o['observed']['p_two_sided']} (reproduced exactly). Bootstrap SE of delta {o['bootstrap_se_of_delta']}, {o['n_programs']} clusters.", "",
         "## Analytic MDE (normal approximation, SE fixed)", "", "| alpha | MDE at 80% power | MDE at 90% power |", "|---|---|---|"]
    for k, v in m1.items():
        L.append(f"| {v['alpha']} ({k}) | {v['mde_power80']} | {v['mde_power90']} |")
    L += ["", "Power at selected true effects (alpha 0.05 / Holm worst case): " + "; ".join(f"d={d}: {m1['alpha_0.05']['power_at'][d]} / {m1['alpha_0.05_over_6_holm_worst_case']['power_at'][d]}" for d in m1["alpha_0.05"]["power_at"]), "",
          f"## Simulation ({s['n_sims_per_effect']} studies per effect, inner bootstrap {s['inner_bootstrap']}, seed 42)", "", "| true delta | power (alpha 0.05) | power (alpha 0.05/6) | mean est. | sd est. |", "|---|---|---|---|---|"]
    for k, v in s["results"].items():
        L.append(f"| {k} | " + (f"{v['power_alpha_0.05']} | {v['power_holm_worst_case']} | {v['mean_estimated_delta']} | {v['sd_estimated_delta']} |" if v.get("reachable") else f"unreachable (max {v['max_reachable_delta']}) | | | |"))
    L += ["", "CAVEAT: the simulated sd of the estimate is far below the observed bootstrap SE (" + str(o["bootstrap_se_of_delta"]) + ") because the generator injects a homogeneous signal; the simulation is an OPTIMISTIC lower bound. The primary MDE is the analytic one (SE from the observed H4 bootstrap).", "", f"Smallest simulated target with power >= 0.8: {s['smallest_target_with_power_ge_0.8_at_alpha_0.05']} (alpha 0.05), {s['smallest_target_with_power_ge_0.8_holm_worst_case']} (Holm worst case).", "",
          "## What the observed interval excludes", "", f"95% CI {ex['ci95']} excludes true delta >= {ex['excludes_true_delta_ge']} and <= {ex['excludes_true_delta_le']}. Holm-worst-case-level interval {ex['ci_holm_worst_case_1-0.05/6']} excludes >= {ex['holm_level_excludes_true_delta_ge']} and <= {ex['holm_level_excludes_true_delta_le']}.", "",
          "| effect | excluded by 95% CI | excluded by Holm-level CI |", "|---|---|---|"]
    for d, v in ex["effect_sizes_checked"].items():
        L.append(f"| {d} | {v['excluded_by_95_ci']} | {v['excluded_by_holm_level_ci']} |")
    L += ["", ex["context"]["note"] + " " + ex["interval_is_not_equivalence_test"] + "."]
    TAB.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
