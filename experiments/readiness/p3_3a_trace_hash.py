#!/usr/bin/env python3.13
"""Phase 3.3a EXPLORATORY: trace-hash inequality baseline.
predictor(pair) = 1 if the event-sequence hash of the base trace differs from that of the variant on the protocol inputs, else 0.

The frozen ProgramRecord keeps only aggregated genomes/stats, not events, so the hash is taken WITHOUT editing frozen code:
extract stage (run in a scratch copy made with `git archive HEAD`) calls the frozen extraction.extract_program(protocol
'output_free_v8') per program and wraps (monkey-patches in-process only) extraction.extract_temporal, which receives the
flat event list [{event_type, function_name, depth}, ...] over all traces/runs of the program.  The wrapper hashes that
list (sha256 of its JSON) and then calls the original; for programs whose call count exceeds CALL_CAP (6000, same cap as
P2_8, runtime guard only) temporal extraction is skipped AFTER hashing (affects only the sanity re-score, not the hash).
A second hash (trace_hash) also covers per-trace exception flags via a wrapper on extract_from_traces.
Sanity: frozen score_pair is re-run on the same records and sbg_v5 compared to the frozen scored files.

    stage extract  (scratch copy):  PYTHONHASHSEED=0 python3.13 experiments/readiness/p3_3a_trace_hash.py extract OUT.json
    stage analyze  (repo):          PYTHONHASHSEED=0 python3.13 experiments/readiness/p3_3a_trace_hash.py analyze
"""
from __future__ import annotations
import collections, hashlib, json, multiprocessing as mp, pathlib, re, sys, time
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "experiments" / "final")); sys.path.insert(0, str(REPO / "experiments" / "readiness"))
ART = REPO / "artifacts" / "readiness"
HASHES = ART / "P3_3a_trace_hashes.json"
OUT = ART / "P3_3a_trace_hash_baseline.json"
TAB = REPO / "reports" / "readiness" / "tables" / "P3_3a_trace_hash_baseline.md"
CALL_CAP = 6000
V10M = REPO / "benchmark/datasets/v10_independent/pairs_test.jsonl"
V9M = REPO / "benchmark/datasets/v9_composed/pairs_val.jsonl"
V8M = REPO / "benchmark/datasets/v8/pairs_val.jsonl"


def jl(p):
    return [json.loads(x) for x in pathlib.Path(p).read_text().splitlines() if x.strip()]


def pair_meta():
    """pair_id -> (population, base_id, base_path, variant_path)."""
    out = {}
    for m in jl(V10M):
        out[("V10", m["pair_id"])] = (m["base_id"], m["base_path"], m["variant_path"])
    v9 = {m["pair_id"]: m for m in jl(V9M)}
    v8 = {m["pair_id"]: m for m in jl(V8M)}
    for m in v9.values():
        out[("V9c_val", m["pair_id"])] = (m["base_id"], m["base_path"], m["variant_path"])
        w = v8[m["matched_equivalent_pair_id"]]
        out[("V9c_val", w["pair_id"])] = (w["base_id"], w["base_path"], w["variant_path"])
    return out


def _worker(task):
    key, pairs = task          # key = (pop, base_id); pairs = [(pair_id, base_path, variant_path)]
    from experiments.final import extraction as ex
    cur = {}
    orig_t, orig_v3 = ex.extract_temporal, ex._extractor_v3.extract_from_traces

    def sha(o):
        return hashlib.sha256(json.dumps(o, separators=(",", ":")).encode()).hexdigest()

    def t(events, program_id=None):
        cur["event_hash"] = sha([(e["event_type"], e["function_name"], e["depth"]) for e in events])
        cur["n_events"] = len(events)
        if sum(1 for e in events if e["event_type"] == "call") > CALL_CAP:
            cur["gated"] = True
            return None
        return orig_t(events, program_id=program_id)

    def v3(program_id, traces):
        cur["trace_hash"] = sha([[([(e.event_type, e.function_name, getattr(e, "depth", 0)) for e in tr.events], bool(tr.exception)) for tr in run] for run in traces])
        return orig_v3(program_id, traces)
    ex.extract_temporal, ex._extractor_v3.extract_from_traces = t, v3
    cache, recs, t0 = {}, {}, time.time()
    for path in sorted({p for _, b, v in pairs for p in (b, v)}):
        cur.clear(); re.purge()
        r = ex.extract_program(str(REPO / path), cache, "output_free_v8")
        recs[path] = (r, dict(cur))
    rows = []
    for pid, b, v in pairs:
        (A, ca), (B, cb) = recs[b], recs[v]
        sc = ex.score_pair(A, B)
        rows.append({"pair": pid, "base_ok": A.ok, "variant_ok": B.ok, "fail": [A.failure_kind, B.failure_kind],
                     "event_hash_base": ca.get("event_hash"), "event_hash_variant": cb.get("event_hash"),
                     "trace_hash_base": ca.get("trace_hash"), "trace_hash_variant": cb.get("trace_hash"),
                     "gated": bool(ca.get("gated") or cb.get("gated")),
                     "rescore_sbg_v5": None if sc is None else sc["sbg_v5"], "rescore_v5_full": None if sc is None else sc["v5_full"]})
    return key, rows, time.time() - t0


def stage_extract(out):
    pm = pair_meta()
    tasks = collections.defaultdict(list)
    for (pop, pid), (base_id, b, v) in pm.items():
        tasks[(pop, base_id)].append((pid, b, v))
    tl = sorted(tasks.items())
    res, t0 = [], time.time()
    with mp.get_context("spawn").Pool(6, maxtasksperchild=1) as pool:
        for key, rows, dt in pool.imap_unordered(_worker, [(k, v) for k, v in tl]):
            for r in rows:
                r["population"] = key[0]
            res += rows
            print(key, len(rows), round(dt), "s", round(time.time() - t0), flush=True)
    pathlib.Path(out).write_text(json.dumps({"python": sys.version, "call_cap": CALL_CAP, "rows": res}) + "\n")


def stage_analyze():
    import evaluate_v9 as e
    from sbg.statistics import auroc
    from p2_3_ablation import load_v10, load_val
    H = json.loads(HASHES.read_text())
    byk = {(r["population"], r["pair"]): r for r in H["rows"]}
    res = {"label": "EXPLORATORY", "predictor": "1[event_hash(base) != event_hash(variant)]; hash = sha256 of the flat (event_type, function_name, depth) list over all traces/runs under protocol output_free_v8 (frozen extraction.extract_program, unedited)",
           "hash_python": H["python"], "call_cap_runtime_guard": H["call_cap"]}
    for name, pop, loader in (("V10", "V10", load_v10), ("V9c_val", "V9c_val", load_val)):
        rows = loader()
        sbg, hh, th, y, c, miss = [], [], [], [], [], 0
        recheck = []
        for r in rows:
            h = byk[(pop, r["pair_id"])]
            if not (h["base_ok"] and h["variant_ok"]):
                miss += 1; continue
            sbg.append(r["scores"]["sbg_v5"]); y.append(r["label"]); c.append(r["base_id"])
            hh.append(float(h["event_hash_base"] != h["event_hash_variant"]))
            th.append(float(h["trace_hash_base"] != h["trace_hash_variant"]))
            if h["rescore_sbg_v5"] is not None and not h["gated"]:
                recheck.append(abs(h["rescore_sbg_v5"] - r["scores"]["sbg_v5"]))
        b = [1.0 if v > 0 else 0.0 for v in sbg]
        disc = sum(1 for u, w in zip(hh, b) if u != w)
        nz = lambda x, lab: sum(v for v, l in zip(x, y) if l == lab)
        res[name] = {
            "n_pairs": len(y), "n_programs": len(set(c)), "n_pairs_missing_hash_or_failed_reextract": miss,
            "sbg_v5": {"auroc": round(auroc(sbg, y), 6), "ci": e.ci(sbg, y, c)},
            "binary_score_gt_0": {"auroc": round(auroc(b, y), 6), "ci": e.ci(b, y, c)},
            "trace_hash_inequality": {"auroc": round(auroc(hh, y), 6), "ci": e.ci(hh, y, c),
                                      "frac_differs_CHANGED": round(nz(hh, 1) / sum(y), 4), "frac_differs_EQUIVALENT": round(nz(hh, 0) / (len(y) - sum(y)), 4)},
            "trace_hash_incl_exception_flag_inequality": {"auroc": round(auroc(th, y), 6), "ci": e.ci(th, y, c)},
            "n_pairs_hash_indicator_disagrees_with_score_gt_0": disc,
            "sanity_rescore_vs_frozen_sbg_v5": {"n_compared": len(recheck), "max_abs_diff": max(recheck) if recheck else None,
                                                "n_exact_within_1e-9": sum(1 for v in recheck if v < 1e-9)}}
    ART.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    L = ["# P3.3a trace-hash inequality baseline (EXPLORATORY)", "", "Script experiments/readiness/p3_3a_trace_hash.py; artifact artifacts/readiness/P3_3a_trace_hash_baseline.json. Program-cluster bootstrap seed 42, 2000 resamples.", "",
         "| population | n pairs | SBG V5 | binary score>0 (P2_16) | trace-hash inequality | + exception flag |", "|---|---:|---|---|---|---|"]
    f = lambda d: f"{d['auroc']:.4f} [{d['ci'][0]:.3f}, {d['ci'][1]:.3f}]"
    for n in ("V10", "V9c_val"):
        d = res[n]
        L.append(f"| {n} | {d['n_pairs']} | {f(d['sbg_v5'])} | {f(d['binary_score_gt_0'])} | {f(d['trace_hash_inequality'])} | {f(d['trace_hash_incl_exception_flag_inequality'])} |")
    TAB.write_text("\n".join(L) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    stage_extract(sys.argv[2]) if sys.argv[1] == "extract" else stage_analyze()
