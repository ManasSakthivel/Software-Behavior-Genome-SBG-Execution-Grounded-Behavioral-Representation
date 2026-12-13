#!/usr/bin/env python3
"""Phase 4 minimum detectable effect (design-only; uses ONLY frozen V10 artifacts and the NEW dataset's program counts, never a score on the new data).

Method (fixed before the frozen run; normal approximation, same as P2_9 method M1):
  SE_V10(x) = (CI95_hi - CI95_lo) / (2 * 1.959964) of the frozen program-cluster bootstrap for quantity x on V10 (19 programs).
  SE_new(x) = SE_V10(x) * sqrt(19 / K), K = number of programs with >= 1 complete matched set in benchmark/independent (design count).
  ASSUMPTION (stated, untestable here): between-program variance and pairs-per-program structure on the new set equal V10's, so SE scales
  with 1/sqrt(clusters).  The new set has more programs but may have fewer pairs per program (one seed vs three) and more heterogeneity, so the
  MDE is an approximation and probably optimistic; both are reported.
  MDE(power) = (z_{1-alpha} + z_power) * SE_new  for H1 (one-sided against 0.5; alpha 0.05 and Holm-worst-case 0.05/6),
               (z_{1-alpha/2} + z_power) * SE_new for the two-sided delta hypotheses H2..H6.
Writes artifacts/readiness/P4_MDE.json.
"""
import json
import math
import pathlib
import statistics

REPO = pathlib.Path(__file__).resolve().parents[2]
ND = statistics.NormalDist()


def main():
    v10 = json.loads((REPO / "artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json").read_text())
    pairs = [json.loads(l) for l in (REPO / "benchmark/independent/pairs.jsonl").read_text().splitlines() if l.strip()]
    sets = {}
    for p in pairs:
        if p["stratum"] == "S1":
            sets.setdefault(p["base_id"], set()).add(p["pair_id"] if p["semantic_relation"] == "EQUIVALENT" else p["matched_pair_id"])
    K = len(sets)
    n_sets = sum(len(v) for v in sets.values())
    f = math.sqrt(v10["n_programs"] / K)
    qty = {"H1_sbg_v5_auroc": v10["predictors"]["sbg_v5"]["ci95_cluster_bootstrap"]}
    for k, v in v10["pre_declared_tests"]["deltas"].items():
        qty[k] = [v["ci_lower"], v["ci_upper"]]
    res = {}
    for name, (lo, hi) in qty.items():
        se10 = (hi - lo) / (2 * 1.959964)
        se = se10 * f
        row = {"se_v10": round(se10, 5), "se_new_scaled": round(se, 5), "se_new_if_no_scaling_benefit_x1.0": round(se10, 5)}
        for label, alpha, one_sided in (("alpha_0.05", 0.05, name.startswith("H1")), ("alpha_0.05/6_holm_worst_case", 0.05 / 6, name.startswith("H1"))):
            za = ND.inv_cdf(1 - (alpha if one_sided else alpha / 2))
            row[label] = {f"mde_power{int(pw * 100)}": round((za + ND.inv_cdf(pw)) * se, 4) for pw in (0.8, 0.9)}
            row[label + "_no_scaling"] = {f"mde_power{int(pw * 100)}": round((za + ND.inv_cdf(pw)) * se10, 4) for pw in (0.8, 0.9)}
        res[name] = row
    out = {"artifact": "P4_MDE", "status": "DESIGN-ONLY APPROXIMATION (no score on the independent set used)", "n_programs_with_matched_sets": K, "n_matched_sets": n_sets,
           "v10_n_programs": v10["n_programs"], "scale_factor_sqrt_19_over_K": round(f, 4), "source_artifact": "artifacts/paper_evidence/V10_INDEPENDENT_EVALUATION.json",
           "h1_note": "H1 MDE is the distance above 0.5; V10 observed sbg_v5 AUROC and its CI are used only to obtain the bootstrap SE", "results": res}
    (REPO / "artifacts/readiness/P4_MDE.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v["alpha_0.05"] for k, v in res.items()}, indent=0), "K =", K)


if __name__ == "__main__":
    main()
