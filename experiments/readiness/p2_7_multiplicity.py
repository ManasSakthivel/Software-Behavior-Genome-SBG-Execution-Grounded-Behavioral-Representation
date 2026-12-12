#!/usr/bin/env python3.13
"""Phase 2.7 EXPLORATORY: multiplicity audit of every Phase 2 analysis (P2_1 .. P2_10).

Reads artifacts/readiness/P2_*.json. For each family with hypothesis-style comparisons it applies Holm (frozen helper
sbg.statistics.holm_bonferroni, imported, not reimplemented) and Benjamini-Hochberg (written here, standard step-up) to
two-sided bootstrap p-values.  Where a p-value is stored in the artifact it is read from there.  The P2_3 ablation stored
only CIs (p2_3_ablation.py dropped p_two_sided), and bootstrap replicates are not stored anywhere; for that family the p-value
is RE-DERIVED by re-running the identical frozen paired bootstrap (evaluate_v9.delta, seed 42, 2000 resamples) on the same
populations, and the script asserts that delta and CI equal the stored P2_3 values before using the p-value.
Families with neither p-values nor a re-derivation route are labelled UNCORRECTED with the reason.
Frozen preregistered tests (H1-H6, Holm already applied in evaluate_v10.py) are referenced, never recomputed.

Run:  PYTHONHASHSEED=0 python3.13 experiments/readiness/p2_7_multiplicity.py   (about 15 s)
"""
from __future__ import annotations
import json, pathlib, sys, time, statistics
from statistics import NormalDist

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final")); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sbg.statistics import holm_bonferroni            # noqa: E402  (frozen helper, read-only import)
import evaluate_v9 as e                               # noqa: E402
import p2_3_ablation as p23                           # noqa: E402  (its helpers; main() is not run)

AR = REPO / "artifacts" / "readiness"
OUTJ = AR / "P2_7_multiplicity.json"
OUTM = REPO / "reports" / "readiness" / "tables" / "P2_7_multiplicity.md"
ALPHA = 0.05


def J(name):
    return json.loads((AR / name).read_text())


def bh(ps):
    """Benjamini-Hochberg adjusted p-values (step-up, monotone)."""
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj = [0.0] * m
    run = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        run = min(run, ps[i] * m / rank)
        adj[i] = min(1.0, run)
    return adj


def verdict(p, delta):
    if p is None:
        return "NOT TESTED"
    if p < ALPHA:
        return "SIGNIFICANT (" + ("+" if delta > 0 else "-") + ")"
    return "not significant"


# ---------------------------------------------------------------------------------------------- collect tests
def collect():
    T = []   # each: dict(id, family, dataset, comparison, delta, ci, p_raw, p_source, note)
    p1 = J("P2_1_baselines.json")
    for ds in ("V10", "V9c-val"):
        for name, m in p1["datasets"][ds]["methods"].items():
            s = m.get("sbg_v5_minus_this")
            if not s:
                continue
            T.append(dict(id=f"2.1/{ds}/{name}", family="F2.1 baseline comparison", section="2.1", dataset=ds,
                          comparison=f"SBG V5 minus {name}", delta=s["delta"], ci=[s["ci_lower"], s["ci_upper"]],
                          p_raw=s["p_two_sided"], p_source=f"stored P2_1 datasets.{ds}.methods.{name}.sbg_v5_minus_this.p_two_sided"))
        # duplicate of the RF row (do not double count)
        dup, rf = p1["datasets"][ds]["SBG_V5_minus_RF_EX"], p1["datasets"][ds]["methods"]["RF_EX_tuned"]["sbg_v5_minus_this"]
        assert dup["delta"] == rf["delta"] and dup["p_two_sided"] == rf["p_two_sided"]
    p2 = J("P2_2_output_diff.json")
    s = p2["datasets"]["V9c-val"]["out_diff_minus_sbg_v5"]
    T.append(dict(id="2.2/V9c-val/out_diff", family="F2.2 output differential", section="2.2", dataset="V9c-val",
                  comparison="output-differential oracle minus SBG V5", delta=s["delta"], ci=[s["ci_lower"], s["ci_upper"]],
                  p_raw=s["p_two_sided"], p_source="stored P2_2 datasets.V9c-val.out_diff_minus_sbg_v5.p_two_sided"))
    # P2_3: re-derived p
    p3 = J("P2_3_COMPONENT_ABLATION.json")
    pops = {"V9c-val": p23.load_val(), "V10": p23.load_v10()}
    cfg = {"single_v3": "sbg_v3", "single_temporal": "sbg_temporal", "single_state": "sbg_state",
           "loo_drop_v3(temporal+state)": "x_loo_no_v3", "loo_drop_temporal(v3+state)": "x_loo_no_temporal",
           "loo_drop_state(v3+temporal)": "x_loo_no_state"}
    W = p23.W
    for ds, pop in pops.items():
        for r in pop:
            sc = r["scores"]
            sc["x_loo_no_v3"] = 0.25 * sc["sbg_temporal"] + 0.25 * sc["sbg_state"]
            sc["x_loo_no_temporal"] = 0.50 * sc["sbg_v3"] + 0.25 * sc["sbg_state"]
            sc["x_loo_no_state"] = 0.50 * sc["sbg_v3"] + 0.25 * sc["sbg_temporal"]
        for k, key in cfg.items():
            d = e.delta(e.vec(pop, key), e.vec(pop, "sbg_v5"))
            st = p3[ds]["configs"][k]["delta_vs_full_sbg_v5"]
            assert d["delta"] == st["delta"] and d["ci_lower"] == st["ci_lower"] and d["ci_upper"] == st["ci_upper"], (ds, k, d, st)
            T.append(dict(id=f"2.3/{ds}/{k}", family="F2.3 component ablation", section="2.3", dataset=ds,
                          comparison=f"{k} minus full SBG V5", delta=d["delta"], ci=[d["ci_lower"], d["ci_upper"]],
                          p_raw=d["p_two_sided"],
                          p_source="RE-DERIVED: frozen evaluate_v9.delta rerun, delta and CI asserted equal to stored P2_3 values"))
    p6 = J("P2_6_LOPO.json")["A_v9c_train_out_of_fold_pooled"]
    for k in ("H2_analogue_E+V5_minus_E", "H4_analogue_EX+V5_minus_EX"):
        s = p6[k]
        T.append(dict(id=f"2.6/{k}", family="F2.6 LOPO refit analogues", section="2.6", dataset="v9c-train out-of-fold (46 programs)",
                      comparison=k, delta=s["delta"], ci=[s["ci_lower"], s["ci_upper"]], p_raw=s["p_two_sided"],
                      p_source=f"stored P2_6 A_v9c_train_out_of_fold_pooled.{k}.p_two_sided"))
    return T


def correct(T):
    fams = {}
    for t in T:
        fams.setdefault(t["family"], []).append(t)
    for fam, ts in fams.items():
        h = holm_bonferroni({t["id"]: t["p_raw"] for t in ts}, ALPHA)
        b = bh([t["p_raw"] for t in ts])
        for t, bb in zip(ts, b):
            t["m_family"] = len(ts)
            t["p_holm_family"] = h[t["id"]]["p_adjusted"]
            t["p_bh_family"] = round(bb, 6)
    # secondary view (declared after the pooled family was fixed): Holm within (family, dataset)
    bydf = {}
    for t in T:
        bydf.setdefault((t["family"], t["dataset"]), []).append(t)
    for ts in bydf.values():
        h = holm_bonferroni({t["id"]: t["p_raw"] for t in ts}, ALPHA)
        for t in ts:
            t["m_family_dataset"] = len(ts)
            t["p_holm_family_dataset"] = h[t["id"]]["p_adjusted"]
            t["holm_family_dataset_verdict"] = verdict(h[t["id"]]["p_adjusted"], t["delta"])
    hg = holm_bonferroni({t["id"]: t["p_raw"] for t in T}, ALPHA)
    bg = bh([t["p_raw"] for t in T])
    for t, bb in zip(T, bg):
        t["m_global"] = len(T)
        t["p_holm_global"] = hg[t["id"]]["p_adjusted"]
        t["p_bh_global"] = round(bb, 6)
        t["raw_verdict"] = verdict(t["p_raw"], t["delta"])
        t["holm_family_verdict"] = verdict(t["p_holm_family"], t["delta"])
        t["bh_family_verdict"] = verdict(t["p_bh_family"], t["delta"])
        t["holm_global_verdict"] = verdict(t["p_holm_global"], t["delta"])
        t["bh_global_verdict"] = verdict(t["p_bh_global"], t["delta"])
        t["ci_excludes_zero"] = not (t["ci"][0] <= 0 <= t["ci"][1])
        t["verdict_changed_by_family_holm"] = t["raw_verdict"] != t["holm_family_verdict"]
        t["verdict_changed_by_global_holm"] = t["raw_verdict"] != t["holm_global_verdict"]
        t["raw_p_vs_ci_disagree"] = (t["p_raw"] < ALPHA) != t["ci_excludes_zero"]
    return T


# ---------------------------------------------------------------------------------------------- uncorrected families
def uncorrected():
    U = []
    p5 = J("P2_5_EDIT_SIZE.json")
    flags = {}
    for b, v in p5["section6_bins"].items():
        if not v.get("reported"):
            continue
        for pred, r in v["predictors"].items():
            flags[(b, pred)] = r["above_noise_floor_p95"]
    n_sbg = sum(1 for (b, p), f in flags.items() if p == "sbg_v5" and f)
    n_edit = sum(1 for (b, p), f in flags.items() if p == "edit" and f)
    min_margin = min(v["predictors"]["sbg_v5"]["auroc"] - v["predictors"]["sbg_v5"]["noise_floor_p95"]
                     for v in p5["section6_bins"].values() if v.get("reported"))
    U.append(dict(section="2.5", family="F2.5 edit-size bins vs noise floor", n_comparisons=len(flags), status="UNCORRECTED",
                  reason="each flag is a 'point AUROC above the 95th percentile of a noise distribution' check; no p-value and no replicates are stored in P2_5, "
                         "and the null distribution is not stored, so no p-value can be derived without re-running a permutation analysis not specified here",
                  raw_result=f"SBG V5 above its noise floor in {n_sbg} of 4 reported bins; forward edit size above its noise floor in {n_edit} of 4",
                  smallest_sbg_v5_margin_over_floor=round(min_margin, 3),
                  conclusion_at_risk="none for SBG V5 (smallest margin over the floor is given in smallest_sbg_v5_margin_over_floor); edit-size flags are descriptive"))
    # 2.5 stratified / balanced: CIs only, no test
    p8 = J("P2_8_input_sufficiency.json")
    z_all, n_cmp = [], 0
    nd = NormalDist()
    for scheme in ("full_labels", "subset_oracle_labels"):
        for cfgname, r in p8["auroc_per_config"][scheme]["sbg_v5"].items():
            if cfgname == "full":
                continue
            n_cmp += 1
            se = (r["ci_hi"] - r["ci_lo"]) / (2 * 1.959964)
            z_all.append((r["auroc"] - 0.5) / se)
    zmin = min(z_all)
    z_bonf = nd.inv_cdf(1 - ALPHA / (2 * n_cmp))
    U.append(dict(section="2.8", family="F2.8 AUROC vs k, CI excludes 0.5", n_comparisons=n_cmp, status="UNCORRECTED",
                  reason="only per-draw 95% CIs are stored (P2_8 auroc_per_config); no p-value and no bootstrap replicates are stored, and the script does not re-derive them; "
                         "label-flip rates and AUROC-vs-k are descriptive curves, not tests",
                  raw_result=f"SBG V5 CI excludes 0.5 in every one of {n_cmp} draw-configurations (both label schemes)",
                  approx_sensitivity=dict(method="APPROXIMATE normal score from the stored 95% CI, z=(AUROC-0.5)/((hi-lo)/3.92); not a bootstrap p-value",
                                          min_z=round(zmin, 3), bonferroni_z_threshold=round(z_bonf, 3), n=n_cmp,
                                          all_exceed_bonferroni=bool(zmin > z_bonf)),
                  conclusion_at_risk="none: CI-based screening says the above-chance statement survives Bonferroni over all draws if the approximation is acceptable"))
    for sec, fam, why in (
            ("2.4", "F2.4 tie / zero sensitivity", "descriptive recomputations of the headline under pessimistic / optimistic tie rules and zero exclusion; no hypothesis test, no p-value"),
            ("2.9", "F2.9 power / minimum detectable effect", "no new test: the only p-value in P2_9 is the frozen H4 test (claims A8p, A8h; Holm over H1-H6 already applied in evaluate_v10.py), referenced not recomputed"),
            ("2.10", "F2.10 runtime scaling", "descriptive timings and log-log fits (R^2); no hypothesis test"),
            ("2.6", "F2.6b LOPO ranges (tau*, weights, H4 refit range, leave-one-cluster-out)", "ranges of refits; descriptive stability checks, no p-value (the two pooled out-of-fold p-values are in family F2.6)")):
        U.append(dict(section=sec, family=fam, n_comparisons=0, status="DESCRIPTIVE (no tests)", reason=why))
    return U


def inventory():
    return [
        dict(section="2.1", artifact="P2_1_baselines.json", analyses="11 baselines x 2 datasets (SBG V5 minus method, paired cluster bootstrap)", inferential=22, treatment="Holm + BH over all 22 (F2.1); per-dataset view secondary"),
        dict(section="2.2", artifact="P2_2_output_diff.json", analyses="output-differential oracle minus SBG V5 on V9c-val and V10", inferential=1, treatment="F2.2 contains V9c-val only; V10 delta is circular (the oracle defines the labels), listed but excluded from correction"),
        dict(section="2.3", artifact="P2_3_COMPONENT_ABLATION.json", analyses="3 single components + 3 leave-one-out x 2 datasets, each minus full V5", inferential=12, treatment="Holm + BH over 12 (F2.3) with RE-DERIVED p"),
        dict(section="2.4", artifact="P2_4_METRIC_ROBUSTNESS.json", analyses="tie handling, zero-score decomposition, zero exclusion, AUPRC, concordance for 4 scores x 2 datasets", inferential=0, treatment="descriptive; no tests"),
        dict(section="2.5", artifact="P2_5_EDIT_SIZE.json", analyses="exact edit-size stratification, balanced resample, section-6 bins vs noise floor, larger-variant fraction", inferential=0, treatment="CIs only; noise-floor flags UNCORRECTED (no p stored)"),
        dict(section="2.6", artifact="P2_6_LOPO.json", analyses="LOPO refits of combiners / weights / tau*, leave-one-cluster-out, 2 pooled out-of-fold paired deltas", inferential=2, treatment="Holm + BH over the 2 p-values (F2.6); ranges descriptive"),
        dict(section="2.8", artifact="P2_8_input_sufficiency.json", analyses="label flip vs k, AUROC vs k (two label schemes) x 5 draws", inferential=0, treatment="descriptive curves; CI-vs-0.5 screening UNCORRECTED (CIs only)"),
        dict(section="2.9", artifact="P2_9_POWER.json", analyses="minimum detectable effect, interval exclusions, simulation for the frozen H4 test", inferential=0, treatment="no new test; frozen H4 p referenced (A8p, A8h)"),
        dict(section="2.10", artifact="P2_10_*.json", analyses="runtime harvest, synthetic grid, sampled programs, interpreter follow-up, log-log fits", inferential=0, treatment="descriptive"),
        dict(section="frozen", artifact="V10_INDEPENDENT_EVALUATION.json / V9_VAL_EVALUATION.json", analyses="H1-H6 (preregistered)", inferential=6, treatment="Holm already applied in evaluate_v10.py; referenced only (A1h, A3h, A4h, A8h, A11h)"),
    ]


def fmt(p):
    return f"{p:.4f}" if p >= 0.0001 else f"{p:.1e}"


def main():
    t0 = time.time()
    T = correct(collect())
    U = uncorrected()
    p2 = J("P2_2_output_diff.json")["datasets"]["V10"]["out_diff_minus_sbg_v5"]
    out = dict(artifact="P2_7_multiplicity", status="EXPLORATORY (post hoc; multiplicity audit of Phase 2)", alpha=ALPHA,
               method=__doc__.strip(), seed=42,
               p_resolution_note="bootstrap two-sided p = 2*min(n_le+1, n_ge+1)/(m+1) with m=2000, so the smallest attainable p is about 0.001 and the smallest Holm-adjusted p is about m_family*0.001",
               frozen_h1_h6_reference="not recomputed; Holm already applied in evaluate_v10.py (claims A1h, A3h, A4h, A8p, A8h, A11p, A11h)",
               inventory=inventory(), tests=T, uncorrected_families=U,
               circular_not_tested=dict(id="2.2/V10/out_diff", reason="V10 labels are defined by the same oracle; AUROC 1.0 is the ceiling of the construction", delta=p2["delta"], p_raw_shown_only_for_transparency=p2["p_two_sided"]))
    # summary
    fams = {}
    for t in T:
        fams.setdefault(t["family"], []).append(t)
    S = {}
    for f, ts in fams.items():
        S[f] = dict(m=len(ts),
                    raw_significant=sum(t["raw_verdict"].startswith("SIG") for t in ts),
                    holm_significant=sum(t["holm_family_verdict"].startswith("SIG") for t in ts),
                    bh_significant=sum(t["bh_family_verdict"].startswith("SIG") for t in ts),
                    changed_by_holm=[t["id"] for t in ts if t["verdict_changed_by_family_holm"]],
                    changed_by_bh=[t["id"] for t in ts if t["raw_verdict"] != t["bh_family_verdict"]],
                    changed_by_holm_within_dataset=[t["id"] for t in ts if t["raw_verdict"] != t["holm_family_dataset_verdict"]])
    S["GLOBAL"] = dict(m=len(T), raw_significant=sum(t["raw_verdict"].startswith("SIG") for t in T),
                       holm_significant=sum(t["holm_global_verdict"].startswith("SIG") for t in T),
                       bh_significant=sum(t["bh_global_verdict"].startswith("SIG") for t in T),
                       changed_by_holm=[t["id"] for t in T if t["verdict_changed_by_global_holm"]],
                       changed_by_bh=[t["id"] for t in T if t["raw_verdict"] != t["bh_global_verdict"]])
    out["summary"] = S
    out["raw_p_vs_ci_disagreements"] = [t["id"] for t in T if t["raw_p_vs_ci_disagree"]]
    out["runtime_seconds"] = round(time.time() - t0, 1)
    OUTJ.write_text(json.dumps(out, indent=1) + "\n")

    L = ["# P2.7 Multiplicity audit (EXPLORATORY)", "",
         "Two-sided paired program-cluster bootstrap p-values (seed 42, 2000 resamples; floor about 0.001). Holm via the frozen `sbg.statistics.holm_bonferroni`; BH step-up written in the script. "
         "Verdicts at alpha 0.05. `family` = within-section family; `global` = Holm / BH over all tests listed below. Frozen H1-H6 are not recomputed (Holm already applied in `evaluate_v10.py`).", "",
         "## Inventory", "", "| section | artifact | analyses | inferential tests | treatment |", "|---|---|---|---|---|"]
    for r in out["inventory"]:
        L.append(f"| {r['section']} | `{r['artifact']}` | {r['analyses']} | {r['inferential']} | {r['treatment']} |")
    L += ["", "## Per-comparison verdicts (raw vs Holm-family vs BH-family vs Holm-global)", "",
          "| comparison | dataset | delta | 95% CI | p raw | p Holm (fam) | p Holm (fam, within dataset) | p BH (fam) | p Holm (glob) | raw verdict | Holm family | BH family | Holm global | p source |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in T:
        L.append(f"| {t['id']} | {t['dataset']} | {t['delta']:+.4f} | [{t['ci'][0]:+.4f}, {t['ci'][1]:+.4f}] | {fmt(t['p_raw'])} | {fmt(t['p_holm_family'])} | {fmt(t['p_holm_family_dataset'])} | {fmt(t['p_bh_family'])} | "
                 f"{fmt(t['p_holm_global'])} | {t['raw_verdict']} | {t['holm_family_verdict']}{' **CHANGED**' if t['verdict_changed_by_family_holm'] else ''} | "
                 f"{t['bh_family_verdict']} | {t['holm_global_verdict']}{' **CHANGED**' if t['verdict_changed_by_global_holm'] else ''} | {t['p_source'].split(':')[0].split(' ')[0]} |")
    L += ["", "## Family summary", "", "| family | m | raw significant | Holm significant | BH significant | changed by Holm (pooled family) | changed by Holm within dataset only |", "|---|---|---|---|---|---|---|"]
    for f, s in S.items():
        L.append(f"| {f} | {s['m']} | {s['raw_significant']} | {s['holm_significant']} | {s['bh_significant']} | {', '.join(s['changed_by_holm']) or 'none'} | {', '.join(s.get('changed_by_holm_within_dataset', [])) or 'none'} |")
    L += ["", "## Not corrected", "", "| family | status | comparisons | reason | result |", "|---|---|---|---|---|"]
    for u in U:
        L.append(f"| {u['family']} | {u['status']} | {u['n_comparisons']} | {u['reason']} | {u.get('raw_result', '')} |")
    L += ["", f"Excluded as circular: 2.2 V10 output-differential minus SBG V5 (delta {p2['delta']:+.4f}); labels are defined by the same oracle.",
          f"Raw p versus CI-excludes-zero disagreements: {', '.join(out['raw_p_vs_ci_disagreements']) or 'none'}.", ""]
    OUTM.write_text("\n".join(L) + "\n")
    print(json.dumps(S, indent=1))
    print("disagree", out["raw_p_vs_ci_disagreements"])
    print("runtime", out["runtime_seconds"])


if __name__ == "__main__":
    main()
