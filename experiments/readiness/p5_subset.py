#!/usr/bin/env python3
"""P5 (b)+(c): exposed-input subset vs complement, and shortcut baselines next to SBG V5 on the ORIGINAL (frozen) real-bug pair sets.
EXPLORATORY; harness-change disclosure: no harness is changed; the only new element is the partition of the frozen pairs by P5_exposure.json
(execution-only, computed without SBG scores).  Scores are the frozen scores of artifacts/final/pairs_*_output_free_v7.jsonl.
Readings: exposure definition D1 (protocol entry + inputs, return/exception) or D2 (V10 oracle incl. arg mutation + stdout);
negative handling M (matched: negatives of the same unit/program as the subset's positives) or P (pooled: all negatives).
Complement = positives not exposed (False or unknown) with the corresponding negatives.  Adopted reading = the one with the LOWEST
exposed-subset SBG V5 AUROC (less favourable to SBG).  AUROC = sbg.statistics.auroc; CI = sbg.statistics.cluster_bootstrap_ci
(frozen helper imported; seed 42, 2000 resamples; cluster = program (QuixBugs) / bug (BugsInPy)).
Writes artifacts/readiness/P5_SUBSET.json, reports/readiness/tables/P5_subset.md, P5_baselines.md."""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R))
from sbg.statistics import auroc, cluster_bootstrap_ci, paired_cluster_bootstrap_delta
PRED = ["sbg_v5", "sbg_v3", "static_ast", "static_token", "exception_fraction", "call_count", "coverage_size", "combined_shortcut"]
FILES = {"quixbugs": "artifacts/final/pairs_quixbugs_canonical_output_free_v7.jsonl", "bugsinpy": "artifacts/final/pairs_bugsinpy_output_free_v7.jsonl"}
HEAD = {"quixbugs": "QuixBugs canonical v7 (all evaluated pairs)", "bugsinpy": "BugsInPy v7 (VALID set)"}
def jl(p): return [json.loads(l) for l in pathlib.Path(p).read_text().splitlines() if l.strip()]
def cl(r): return r.get("base_id") or r.get("bug_id")
def sc(r, p):
    if p in r["scores"]: return r["scores"][p]
    return (r.get("static_scores") or {}).get(p)
def metric(rows, p):
    y = [r["label"] for r in rows]; s = [sc(r, p) for r in rows]; c = [cl(r) for r in rows]
    d = {"n": len(y), "n_pos": sum(y), "n_neg": len(y) - sum(y), "n_clusters": len(set(c))}
    if len(set(y)) < 2 or any(v is None for v in s): d["auroc"] = None; return d
    lo, hi, ne = cluster_bootstrap_ci(s, y, c, n_bootstrap=2000, seed=42)
    d.update(auroc=round(auroc(s, y), 6), ci95=[round(lo, 6), round(hi, 6)], ci_n_effective=ne); return d
def fmt(m):
    if m.get("auroc") is None: return f'n/a (pos {m["n_pos"]}, neg {m["n_neg"]})'
    return f'{m["auroc"]:.3f} [{m["ci95"][0]:.3f}, {m["ci95"][1]:.3f}]'
def main():
    ex = json.loads((R / "artifacts/readiness/P5_exposure.json").read_text())
    out = {"label": "EXPLORATORY P5(b,c); frozen scores partitioned by execution-only exposure; no harness changed", "exposure_python": ex["python"], "datasets": {}}
    T = ["| Dataset | Exposure def | Negatives | Partition | n pairs (pos/neg) | programs | " + " | ".join(PRED) + " |", "|" + "---|" * (6 + len(PRED))]
    B = ["| Dataset (original frozen set) | n pairs (pos/neg) | programs | " + " | ".join(PRED) + " | sbg_v5 minus best shortcut: delta [CI] |", "|" + "---|" * (4 + len(PRED))]
    EX = ["| Dataset | Definition | Positives exposed | Positives not exposed | Positives unknown | Negatives exposed (sanity) | Negatives unknown |", "|---|---|---|---|---|---|---|"]
    ADOPT = ["| Dataset | Adopted reading (lowest exposed-subset SBG V5 AUROC) | SBG V5 AUROC exposed subset | SBG V5 AUROC complement | Original AUROC |", "|---|---|---|---|---|"]
    CONS = ["| Dataset | Pairs with frozen output_reading_reference | Pairs with recomputed D1 | D1 agrees with frozen reference | D1 entry name matches frozen base_entry |", "|---|---|---|---|---|"]
    for ds, f in FILES.items():
        frozen = {r["pair_id"]: r for r in jl(R / f) if r["evaluated"] and r["scores"]}
        ex_rows = {p["pair_id"]: p for p in ex["pairs"][ds]}
        rows = []
        for pid, r in frozen.items():
            if ds == "bugsinpy" and r["label"] == 1 and not r.get("observable"): continue          # VALID set
            e = ex_rows[pid]; r = dict(r, d1=e["d1_exposed"], d1c=e["d1c_exposed"], d2=e["d2_exposed"], unit=r["base_path"]); rows.append(r)
        cons = [(e["d1_exposed"], e["frozen_output_reading_reference"]) for e in ex["pairs"][ds]]
        ent = [(e["d1_entry_base"], e["frozen_base_entry"]) for e in ex["pairs"][ds]]
        cons_known = [(a_, b_) for a_, b_ in cons if a_ is not None and b_ is not None]
        res_cons = {"n_pairs_with_both": len(cons_known), "agree": sum(bool(a_) == bool(b_) for a_, b_ in cons_known),
                    "frozen_reference_available": sum(b_ is not None for _, b_ in cons), "recomputed_d1_known": sum(a_ is not None for a_, _ in cons),
                    "entry_name_matches_frozen_base_entry": sum(1 for a_, b_ in ent if a_ and b_ and b_.endswith(str(a_[0]))), "entry_pairs_logged": sum(1 for a_, b_ in ent if a_ and b_)}
        CONS.append(f'| {HEAD[ds]} | {res_cons["frozen_reference_available"]} | {res_cons["recomputed_d1_known"]} | {res_cons["agree"]} of {res_cons["n_pairs_with_both"]} | {res_cons["entry_name_matches_frozen_base_entry"]} of {res_cons["entry_pairs_logged"]} |')
        res = {"d1_vs_frozen_output_reading_reference": res_cons, "n_pairs": len(rows), "full": {p: metric(rows, p) for p in PRED}, "readings": {}}
        y = [r["label"] for r in rows]; c = [cl(r) for r in rows]; a = [r["scores"]["sbg_v5"] for r in rows]
        sh = [p for p in PRED if p not in ("sbg_v5", "sbg_v3")]
        best = max(sh, key=lambda p: res["full"][p]["auroc"] if res["full"][p].get("auroc") is not None else -1)
        dl = paired_cluster_bootstrap_delta(a, [sc(r, best) for r in rows], y, c, n_bootstrap=2000, seed=42)
        res["sbg_v5_minus_best_shortcut"] = {"shortcut": best, **{k: dl.get(k) for k in ("delta", "ci_lower", "ci_upper", "p_two_sided")}}
        res["full_row_note"] = f"best shortcut by full-set AUROC: {best}"
        npos = sum(y); B.append(f'| {HEAD[ds]} | {len(rows)} ({npos}/{len(rows)-npos}) | {len(set(c))} | ' + " | ".join(fmt(res["full"][p]) for p in PRED) +
                                f' | {best}: {dl["delta"]:+.3f} [{dl["ci_lower"]:+.3f}, {dl["ci_upper"]:+.3f}] |')
        for d in ("d1", "d1c", "d2"):
            pos = [r for r in rows if r["label"] == 1]; neg = [r for r in rows if r["label"] == 0]
            EX.append(f'| {HEAD[ds]} | {d.upper()} | {sum(r[d] is True for r in pos)} | {sum(r[d] is False for r in pos)} | {sum(r[d] is None for r in pos)} | '
                      f'{sum(r[d] is True for r in neg)} of {len(neg)} | {sum(r[d] is None for r in neg)} |')
            for neg_mode in ("M", "P"):
                parts = {"exposed": [r for r in pos if r[d] is True], "complement": [r for r in pos if r[d] is not True]}
                for pn, ps in parts.items():
                    units = {r["unit"] for r in ps}
                    sub = ps + (neg if neg_mode == "P" else [r for r in neg if r["unit"] in units])
                    m = {p: metric(sub, p) for p in PRED}
                    res["readings"][f"{d}_{neg_mode}_{pn}"] = {"n_pos": len(ps), "n_pairs": len(sub), "metrics": m}
                    T.append(f'| {HEAD[ds]} | {d.upper()} | {neg_mode} | {pn} | {len(sub)} ({len(ps)}/{len(sub)-len(ps)}) | {len({cl(r) for r in sub})} | ' + " | ".join(fmt(m[p]) for p in PRED) + " |")
        cand = {k: v["metrics"]["sbg_v5"]["auroc"] for k, v in res["readings"].items() if k.endswith("_exposed") and v["metrics"]["sbg_v5"].get("auroc") is not None}
        if cand:
            k = min(cand, key=cand.get); comp = res["readings"][k.replace("_exposed", "_complement")]["metrics"]["sbg_v5"]
            res["adopted_reading"] = {"reading": k, "exposed_sbg_v5": res["readings"][k]["metrics"]["sbg_v5"], "complement_sbg_v5": comp}
            ADOPT.append(f'| {HEAD[ds]} | {k} | {fmt(res["readings"][k]["metrics"]["sbg_v5"])} | {fmt(comp)} | {fmt(res["full"]["sbg_v5"])} |')
        else: ADOPT.append(f'| {HEAD[ds]} | none computable | | | {fmt(res["full"]["sbg_v5"])} |')
        out["datasets"][ds] = res
    (R / "artifacts/readiness/P5_SUBSET.json").write_text(json.dumps(out, indent=1) + "\n")
    tb = R / "reports/readiness/tables"
    (tb / "P5_subset.md").write_text("\n".join(T) + "\n\nExposure counts:\n\n" + "\n".join(EX) + "\n\nAdopted reading:\n\n" + "\n".join(ADOPT) + "\n\nD1 consistency with the frozen run:\n\n" + "\n".join(CONS) + "\n")
    (tb / "P5_baselines.md").write_text("\n".join(B) + "\n")
    print("\n".join(B)); print("\n".join(EX)); print("\n".join(T)); print("\n".join(ADOPT))
main()
