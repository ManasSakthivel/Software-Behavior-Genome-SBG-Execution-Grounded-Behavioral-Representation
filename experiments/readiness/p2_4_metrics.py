#!/usr/bin/env python3.13
"""Phase 2.4 EXPLORATORY: metric robustness / zero-score and tie dependence of SBG V5 AUROC (V10 headline A1 = 0.8968; V9c-val A2).

Reuses frozen helpers: sbg.statistics.auroc / cluster_bootstrap_ci (via evaluate_v9.ci), evaluate_v4_dev.pr_auc,
evaluate_v9.matched_concordance.  Tie handling variants are obtained by passing tuple keys (score, +/-label) to the SAME frozen
auroc / concordance code:  pessimistic key=(s,-label) puts positives below tied negatives; optimistic key=(s,label) above.
Program-cluster bootstrap, seed 42, 2000 resamples.  All variants EXPLORATORY.
"""
from __future__ import annotations
import json, pathlib, sys, time, collections

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final")); sys.path.insert(0, str(REPO / "experiments" / "readiness"))
import evaluate_v9 as e                    # noqa: E402
import evaluate_v4_dev as d4               # noqa: E402
from sbg.statistics import auroc           # noqa: E402
from p2_3_ablation import load_val, load_v10   # noqa: E402

OUTJ = REPO / "artifacts" / "readiness" / "P2_4_METRIC_ROBUSTNESS.json"
OUTM = REPO / "reports" / "readiness" / "tables" / "P2_4_METRIC_ROBUSTNESS.md"
rnd = lambda x: round(x, 6)


def aci(s, y, c):
    return rnd(auroc(s, y)), e.ci(s, y, c)


def metrics(pop, p):
    s, y, c = e.vec(pop, p)
    out = {"n_pairs": len(pop), "n_changed": sum(y), "n_equivalent": len(y) - sum(y)}
    a, ci = aci(s, y, c)
    out["pooled_auroc_average_rank_ties(frozen)"] = {"auroc": a, "ci": ci}
    out["auprc_frozen_pr_auc"] = {"value": rnd(d4.pr_auc(s, y)), "chance_prevalence": rnd(sum(y) / len(y))}
    # tie handling on pooled
    sp = [(v, -l) for v, l in zip(s, y)]; so = [(v, l) for v, l in zip(s, y)]
    out["tie_handling"] = {"average": {"auroc": a, "ci": ci}}
    for nm, k in (("pessimistic_ties_count_0", sp), ("optimistic_ties_count_1", so)):
        aa, cc_ = aci(k, y, c)
        out["tie_handling"][nm] = {"auroc": aa, "ci": cc_}
    # tie mass among cross-label pairs
    P = [v for v, l in zip(s, y) if l]; N = [v for v, l in zip(s, y) if not l]
    tot = len(P) * len(N)
    both0 = sum(1 for a_ in P if a_ == 0 for b_ in N if b_ == 0)
    ties_all = sum(1 for a_ in P for b_ in N if a_ == b_)
    win = sum(1 for a_ in P for b_ in N if a_ > b_)
    # decomposition of AUROC contribution (units of AUROC) by zero status
    cat = collections.OrderedDict((k, [0, 0]) for k in ("pos>0_vs_neg=0", "pos=0_vs_neg>0", "both_zero", "both_nonzero"))
    for a_ in P:
        for b_ in N:
            k = "both_zero" if a_ == 0 and b_ == 0 else "pos>0_vs_neg=0" if b_ == 0 else "pos=0_vs_neg>0" if a_ == 0 else "both_nonzero"
            cat[k][0] += 1
            cat[k][1] += 1.0 if a_ > b_ else .5 if a_ == b_ else 0.0
    out["cross_label_pair_decomposition"] = {
        "n_cross_label_pairs": tot, "tie_fraction": rnd(ties_all / tot), "both_zero_tie_fraction": rnd(both0 / tot),
        "strict_win_fraction": rnd(win / tot),
        "by_zero_status": {k: {"n": n, "share_of_pairs": rnd(n / tot), "auroc_contribution": rnd(v / tot), "category_auroc": rnd(v / n) if n else None}
                           for k, (n, v) in cat.items()},
        "note": "auroc_contribution values sum to the pooled AUROC; category_auroc is the win+0.5tie rate inside the category."}
    out["exact_zero_rate"] = {"all": rnd(sum(1 for v in s if v == 0) / len(s)), "changed": rnd(sum(1 for v in P if v == 0) / len(P)), "equivalent": rnd(sum(1 for v in N if v == 0) / len(N))}
    # exclude exact-zero pairs (pair-level)
    nz = [r for r in pop if r["scores"][p] != 0]
    s2, y2, c2 = e.vec(nz, p)
    a2, ci2 = aci(s2, y2, c2)
    out["auroc_excluding_exact_zero_pairs"] = {"n_pairs": len(nz), "n_changed": sum(y2), "n_equivalent": len(y2) - sum(y2), "n_programs": len(set(c2)), "auroc": a2, "ci": ci2,
                                               "WARNING": "conditioning on score>0 removes 64% of EQUIVALENT but ~6% of CHANGED pairs; prevalence shifts; descriptive only"}
    # exclude matched sets with a zero in either member
    g = collections.defaultdict(list)
    for r in pop:
        g[r["group"]].append(r)
    both_nz = [r for v in g.values() if all(x["scores"][p] != 0 for x in v) for r in v]
    s3, y3, c3 = e.vec(both_nz, p)
    a3, ci3 = aci(s3, y3, c3)
    out["auroc_matched_sets_with_both_members_nonzero"] = {"n_sets": len(both_nz) // 2, "n_programs": len(set(c3)), "auroc": a3, "ci": ci3}
    # matched-set concordance (frozen function) + tie variants + sets without zeros
    out["matched_set_concordance"] = {"average(frozen)": e.matched_concordance(pop, p)}
    for r in pop:
        r["scores"]["_pess"] = (r["scores"][p], -r["label"]); r["scores"]["_opt"] = (r["scores"][p], r["label"])
    out["matched_set_concordance"]["pessimistic"] = e.matched_concordance(pop, "_pess")
    out["matched_set_concordance"]["optimistic"] = e.matched_concordance(pop, "_opt")
    sets = collections.defaultdict(dict)
    for r in pop:
        sets[r["group"]][r["label"]] = r["scores"][p]
    pat = collections.Counter(("EQ=0" if v[0] == 0 else "EQ>0") + "/" + ("CH=0" if v[1] == 0 else "CH>0") for v in sets.values())
    out["matched_set_zero_patterns"] = {k: pat.get(k, 0) for k in ("EQ=0/CH>0", "EQ=0/CH=0", "EQ>0/CH>0", "EQ>0/CH=0")}
    out["matched_set_tie_fraction"] = rnd(sum(1 for v in sets.values() if v[0] == v[1]) / len(sets))
    # zero-rate-matched null: AUROC if ALL zero-score pairs were tied (already), and counterfactual treating zeros as unobserved
    for r in pop:
        del r["scores"]["_pess"], r["scores"]["_opt"]
    return out


def main():
    t0 = time.time()
    val, v10 = load_val(), load_v10()
    fz10 = json.loads((REPO / "artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json").read_text())
    fzv = json.loads((REPO / "artifacts/paper_evidence/V9_VAL_EVALUATION.json").read_text())["v9c_matched"]
    claims = {c["id"]: c for c in json.loads((REPO / "claims.yaml").read_text())["claims"]}
    # ---- reproduce frozen headline numbers BEFORE anything new
    repro = {}
    s, y, c = e.vec(v10, "sbg_v5")
    a1 = claims["A1"]
    assert (rnd(auroc(s, y)), e.ci(s, y, c)) == (a1["value"], a1["ci"]) == (fz10["predictors"]["sbg_v5"]["auroc"], fz10["predictors"]["sbg_v5"]["ci95_cluster_bootstrap"])
    assert rnd(d4.pr_auc(s, y)) == fz10["predictors"]["sbg_v5"]["pr_auc"]
    assert round(sum(1 for v in s if v == 0) / len(s), 4) == fz10["predictors"]["sbg_v5"]["exact_zero_rate"]
    mc = e.matched_concordance(v10, "sbg_v5")
    assert mc == fz10["matched_set_concordance"]["sbg_v5"] and mc["concordance"] == claims["M2"]["value"] and mc["ci95_cluster_bootstrap"] == claims["M2"]["ci"], (mc, claims["M2"])
    repro["V10_A1"] = {"auroc": a1["value"], "ci": a1["ci"]}; repro["V10_M2"] = mc
    s, y, c = e.vec(val, "sbg_v5"); a2 = claims["A2"]
    assert (rnd(auroc(s, y)), e.ci(s, y, c)) == (a2["value"], a2["ci"]) == (fzv["predictors"]["sbg_v5"]["auroc"], fzv["predictors"]["sbg_v5"]["ci95_cluster_bootstrap"])
    assert e.matched_concordance(val, "sbg_v5") == fzv["matched_set_concordance"]["sbg_v5"]
    assert round(sum(1 for v in s if v == 0) / len(s), 4) == fzv["fraction_sbg_v5_exactly_zero"]
    repro["V9c-val_A2"] = {"auroc": a2["value"], "ci": a2["ci"]}
    res = {"artifact": "P2_4_METRIC_ROBUSTNESS", "status": "EXPLORATORY (Phase 2; post hoc)", "method": __doc__.strip(),
           "headline_claim_ids": {"V10": "A1 (0.896768)", "V9c-val": "A2 (0.751372)"},
           "frozen_reproduction_asserts_passed": repro}
    for nm, pop in (("V10", v10), ("V9c-val", val)):
        res[nm] = {p: metrics(pop, p) for p in ("sbg_v5", "sbg_v3", "sbg_temporal", "sbg_state")}
    res["runtime_seconds"] = round(time.time() - t0, 1)
    OUTJ.write_text(json.dumps(res, indent=2) + "\n")
    L = ["# P2.4 Metric robustness (EXPLORATORY)", "", "Frozen headline reproduced first (asserts): V10 A1 AUROC 0.896768 [0.862918, 0.921553]; M2 concordance 0.931034; V9c-val A2 0.751372. Program-cluster bootstrap, seed 42, 2000.", ""]
    for nm in ("V10", "V9c-val"):
        for p in ("sbg_v5", "sbg_state"):
            m = res[nm][p]; th = m["tie_handling"]; d = m["cross_label_pair_decomposition"]; mc_ = m["matched_set_concordance"]
            L += [f"## {nm} / {p}", "",
                  "| metric | value | 95% CI |", "|---|---|---|",
                  f"| pooled AUROC (average ranks, frozen) | {th['average']['auroc']:.4f} | [{th['average']['ci'][0]:.4f}, {th['average']['ci'][1]:.4f}] |",
                  f"| pooled AUROC, ties pessimistic (count 0) | {th['pessimistic_ties_count_0']['auroc']:.4f} | [{th['pessimistic_ties_count_0']['ci'][0]:.4f}, {th['pessimistic_ties_count_0']['ci'][1]:.4f}] |",
                  f"| pooled AUROC, ties optimistic (count 1) | {th['optimistic_ties_count_1']['auroc']:.4f} | [{th['optimistic_ties_count_1']['ci'][0]:.4f}, {th['optimistic_ties_count_1']['ci'][1]:.4f}] |",
                  f"| AUPRC (chance = {m['auprc_frozen_pr_auc']['chance_prevalence']:.3f}) | {m['auprc_frozen_pr_auc']['value']:.4f} | - |",
                  f"| AUROC excluding exact-zero pairs (n={m['auroc_excluding_exact_zero_pairs']['n_pairs']}, {m['auroc_excluding_exact_zero_pairs']['n_equivalent']} EQ / {m['auroc_excluding_exact_zero_pairs']['n_changed']} CH; descriptive) | {m['auroc_excluding_exact_zero_pairs']['auroc']:.4f} | [{m['auroc_excluding_exact_zero_pairs']['ci'][0]:.4f}, {m['auroc_excluding_exact_zero_pairs']['ci'][1]:.4f}] |",
                  f"| AUROC on matched sets with both members nonzero (n_sets={m['auroc_matched_sets_with_both_members_nonzero']['n_sets']}) | {m['auroc_matched_sets_with_both_members_nonzero']['auroc']:.4f} | [{m['auroc_matched_sets_with_both_members_nonzero']['ci'][0]:.4f}, {m['auroc_matched_sets_with_both_members_nonzero']['ci'][1]:.4f}] |",
                  f"| matched-set concordance, ties 0.5 (frozen) | {mc_['average(frozen)']['concordance']:.4f} | [{mc_['average(frozen)']['ci95_cluster_bootstrap'][0]:.4f}, {mc_['average(frozen)']['ci95_cluster_bootstrap'][1]:.4f}] |",
                  f"| matched-set concordance, ties pessimistic | {mc_['pessimistic']['concordance']:.4f} | [{mc_['pessimistic']['ci95_cluster_bootstrap'][0]:.4f}, {mc_['pessimistic']['ci95_cluster_bootstrap'][1]:.4f}] |",
                  f"| matched-set concordance, ties optimistic | {mc_['optimistic']['concordance']:.4f} | [{mc_['optimistic']['ci95_cluster_bootstrap'][0]:.4f}, {mc_['optimistic']['ci95_cluster_bootstrap'][1]:.4f}] |", "",
                  f"Cross-label pair tie fraction {d['tie_fraction']:.3f} (both-zero {d['both_zero_tie_fraction']:.3f}); exact-zero rate all/CH/EQ = {m['exact_zero_rate']['all']}/{m['exact_zero_rate']['changed']}/{m['exact_zero_rate']['equivalent']}; matched-set zero patterns {m['matched_set_zero_patterns']}.", "",
                  "| cross-label pair category | share of pairs | AUROC contribution | category AUROC |", "|---|---|---|---|"]
            for k, v in d["by_zero_status"].items():
                L.append(f"| {k} | {v['share_of_pairs']:.3f} | {v['auroc_contribution']:.4f} | {v['category_auroc']} |")
            L.append("")
    OUTM.write_text("\n".join(L) + "\n")
    print(OUTM.read_text()); print("runtime", res["runtime_seconds"])


if __name__ == "__main__":
    main()
