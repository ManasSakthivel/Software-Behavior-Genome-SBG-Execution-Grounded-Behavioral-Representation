#!/usr/bin/env python3.13
"""Phase 2.10 (EXPLORATORY): runtime profile versus call count L and function count U.

Subcommands (run with PYTHONHASHSEED=0 python3.13, stdlib only):
  harvest   Step 1: tabulate every size / wall-time field already in artifacts/final (no reruns).
  measure   Step 2a: stratified sample of real programs, one subprocess each, hard 120 s cap.
  synth     Step 2b: extractor-only microbenchmark on synthetic call sequences (U x L grid).
  fit       Fit log-log scaling models, predict over all frozen programs, write tables.
  all       harvest, measure, synth, fit.

Nothing under sbg/, benchmark/, artifacts/final/, experiments/final/ is modified; the frozen
extraction code is imported and wrapped (monkeypatched in the worker subprocess only).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

# NOTE: glob, math, platform, random, subprocess and concurrent.futures are imported lazily inside the
# functions that need them. The traced programs do lazy `import random` etc. inside the traced entry
# function; if this harness had pre-imported them, importlib's frames would vanish from the call trace and
# the measured (L, U) would differ from the frozen run's (observed: ds_hash_table base U 75 vs 21).
# The program worker therefore imports only argparse/json/pathlib/sys/time before extraction, matching
# experiments/final/run_main_evaluation.py's top-level imports.

REPO = Path(__file__).resolve().parent.parent.parent
ART = REPO / "artifacts" / "final"
OUT_ART = REPO / "artifacts" / "readiness"
OUT_TAB = REPO / "reports" / "readiness" / "tables"
OLD_ROOT = "/Users/manassakthivel/Desktop/SF PROJECTS/SBG/"
CAP_S = 120.0
WORKERS = 3
SELF = Path(__file__).resolve()

# dataset label -> (programs file, protocol)
DATASETS = {
    "published/test": ("programs_test_published.json", "published"),
    "output_free_v6/test (757 prog)": ("programs_test_output_free_v6.json", "output_free_v6"),
    "output_free_v6/v6test": ("programs_v6test_output_free_v6.json", "output_free_v6"),
    "output_free_v7/v6dev": ("programs_v6dev_output_free_v7.json", "output_free_v7"),
    "output_free_v7/v6train": ("programs_v6train_output_free_v7.json", "output_free_v7"),
    "output_free_v8/dev": ("programs_dev_output_free_v8.json", "output_free_v8"),
    "output_free_v8/v8dev": ("programs_v8dev_output_free_v8.json", "output_free_v8"),
    "output_free_v8/v8devrescore": ("programs_v8devrescore_output_free_v8.json", "output_free_v8"),
}
# distinct datasets to actually sample from (others are repeats of the same programs)
SAMPLE_DATASETS = ["published/test", "output_free_v6/v6test", "output_free_v7/v6dev",
                   "output_free_v7/v6train", "output_free_v8/v8dev"]
QUANTILES = [0.05, 0.25, 0.50, 0.75, 0.90, 0.97, 1.00]


def remap(p: str) -> str:
    i = p.find("benchmark/")
    return str(REPO / p[i:]) if i >= 0 else p


def load_programs(fname: str) -> dict:
    d = json.load(open(ART / fname))
    P = d["programs"]
    return d, (P if isinstance(P, dict) else {r["path"]: r for r in P})


def quant(xs, q):
    import math
    xs = sorted(xs)
    if not xs:
        return None
    i = min(len(xs) - 1, max(0, int(math.ceil(q * len(xs))) - 1))
    return xs[i]


def _noop():
    pass


def pairs_cost(U: int, L: int) -> float:
    """Inner-loop iteration count of sbg/v5/temporal_genome_v5.py:374-382: C(U,2) * L^2
    (each of the two generator sums visits L(L-1)/2 (a,b) index pairs)."""
    return (U * (U - 1) / 2) * (L * (L - 1))


# ------------------------------------------------------------------ harvest
def harvest() -> dict:
    import glob
    import math
    out = {"programs_files": {}, "pairs_files": {}, "other": {}}
    for label, (fname, proto) in DATASETS.items():
        d, P = load_programs(fname)
        ok = [r for r in P.values() if r.get("ok")]
        L = [r["stats"]["call_count"] for r in ok]
        U = [r["stats"]["n_functions"] for r in ok]
        E = [r["stats"]["n_events"] for r in ok]
        cost = [pairs_cost(r["stats"]["n_functions"], r["stats"]["call_count"]) for r in ok]
        out["programs_files"][label] = {
            "file": fname, "protocol": proto, "n_programs": d["n_programs"], "n_ok": d["n_ok"],
            "wall_time_s_total": d["wall_time_s"],
            "wall_time_s_per_program_mean": round(d["wall_time_s"] / d["n_programs"], 4),
            "per_program_wall_time_recorded": False,
            "call_count_L": {"min": min(L), "p50": quant(L, .5), "p90": quant(L, .9),
                             "p99": quant(L, .99), "max": max(L)},
            "n_functions_U": {"min": min(U), "p50": quant(U, .5), "p90": quant(U, .9),
                              "p99": quant(U, .99), "max": max(U)},
            "n_events": {"p50": quant(E, .5), "p90": quant(E, .9), "max": max(E)},
            "n_truncated_programs(any trace hit 5000-event cap)": sum(
                1 for r in ok if r["stats"].get("n_truncated_traces", 0) > 0),
            "n_programs_L_ge_1000": sum(1 for x in L if x >= 1000),
            "n_programs_L_ge_3000": sum(1 for x in L if x >= 3000),
            "sum_C(U,2)*L^2_steps": sum(cost),
            "max_C(U,2)*L^2_steps": max(cost),
            "n_programs_budget_exceeded": sum(
                1 for r in ok if r["stats"].get("program_budget_exceeded")),
        }
    for f in sorted(glob.glob(str(ART / "pairs_*.jsonl"))):
        rows = [json.loads(l) for l in open(f) if l.strip()]
        nb = [r["base_n_events"] for r in rows if r.get("base_n_events") is not None]
        nv = [r["variant_n_events"] for r in rows if r.get("variant_n_events") is not None]
        tkeys = sorted({k for r in rows for k in r if any(s in k.lower() for s in ("time", "wall", "elapsed", "second"))})
        out["pairs_files"][os.path.basename(f)] = {
            "n_pairs": len(rows), "n_evaluated": sum(1 for r in rows if r.get("evaluated")),
            "timing_fields_present": tkeys,
            "has_size_fields": bool(nb),
            "base_n_events_max": max(nb) if nb else None, "variant_n_events_max": max(nv) if nv else None,
            "n_pairs_with_base_or_variant_event_cap(>=5000)": sum(
                1 for r in rows if (r.get("base_n_events") or 0) >= 5000 or (r.get("variant_n_events") or 0) >= 5000) if nb else None,
            "n_pairs_with_truncated_trace": sum(
                1 for r in rows if (r.get("base_truncated") or 0) or (r.get("variant_truncated") or 0)) if nb else None,
        }
    for f in ("QUIXBUGS_output_free_v7.json", "BUGSINPY_output_free_v7.json", "FINAL_STATISTICAL_RESULTS.json"):
        txt = open(ART / f).read().lower()
        out["other"][f] = {"mentions_wall_time_or_elapsed": ("wall_time" in txt) or ("elapsed" in txt)}
    out["other"]["recorded_progress_log_mac_v5.log"] = (
        "published/test pair stage progress, Mac M4 Max, lead scratchpad: 25/744 1.5s, 50 2.6s, 75 2.8s, "
        "100 2.9s, 125 743.5s (i.e. pairs 101-125 took ~740.6 s; 25 pairs, ds_hash_table region)")
    return out


# ------------------------------------------------------------------ workers
def worker_program(path: str, protocol: str, warm: str = "") -> None:
    sys.path.insert(0, str(REPO))
    for m_ in [x for x in warm.split(",") if x]:
        __import__(m_)  # emulate a serial run in which an earlier program already imported this module
    t_start = time.perf_counter()
    import experiments.final.extraction as ex
    real = ex.extract_temporal
    t_import = time.perf_counter() - t_start
    marks = {}

    def wrapped(events, *a, **k):
        calls = [e["function_name"] for e in events if e.get("event_type") == "call"]
        marks["L"] = len(calls)
        marks["U"] = len(set(calls))
        marks["n_events"] = len(events)
        marks["t_pre"] = time.perf_counter() - t_run0
        print(json.dumps({"phase": "pre_extract_done", **marks}), flush=True)
        t0 = time.perf_counter()
        try:
            return real(events, *a, **k)
        finally:
            marks["t_extract"] = time.perf_counter() - t0
            print(json.dumps({"phase": "extract_done", "t_extract_s": marks["t_extract"]}), flush=True)

    ex.extract_temporal = wrapped
    t_run0 = time.perf_counter()
    rec = ex.extract_program(path, {}, protocol)
    t_total = time.perf_counter() - t_run0
    print(json.dumps({"phase": "done", "t_total_s": t_total, "t_import_s": t_import, "ok": rec.ok,
                      "failure_kind": rec.failure_kind, "stats": rec.stats, **{k: marks.get(k) for k in ("L", "U")}}),
          flush=True)


def worker_synth(U: int, L: int) -> None:
    import random
    sys.path.insert(0, str(REPO))
    from sbg.v5.temporal_genome_v5 import extract
    rng = random.Random(1000 * U + L)
    base = list(range(U))
    seq = base[:] + [rng.randrange(U) for _ in range(max(0, L - U))]  # all U ids occur
    rng.shuffle(seq)
    seq = seq[:max(L, U)]
    events = []
    for i in seq:
        events.append({"event_type": "call", "function_name": f"f{i}", "depth": 1})
        events.append({"event_type": "return", "function_name": f"f{i}", "depth": 1})
    t0 = time.perf_counter()
    extract(events, program_id="synth")
    dt = time.perf_counter() - t0
    print(json.dumps({"phase": "done", "t_extract_s": dt, "L": len(seq), "U": len(set(seq))}), flush=True)


def run_sub(args: list, cap: float, python: str = "") -> dict:
    import subprocess
    env = dict(os.environ, PYTHONHASHSEED="0")
    t0 = time.perf_counter()
    proc = subprocess.Popen([python or sys.executable, str(SELF)] + args, cwd=REPO, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            start_new_session=True)
    timed_out = False
    try:
        so, se = proc.communicate(timeout=cap)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(proc.pid, 9)
        except ProcessLookupError:
            pass
        so, se = proc.communicate()
    wall = time.perf_counter() - t0
    phases = []
    for l in (so or "").splitlines():
        try:
            phases.append(json.loads(l))
        except ValueError:
            pass
    res = {"wall_s": round(wall, 3), "timeout": timed_out, "returncode": proc.returncode}
    for p in phases:
        if p["phase"] == "pre_extract_done":
            res.update({k: p[k] for k in ("L", "U", "n_events", "t_pre")})
        elif p["phase"] == "extract_done":
            res["t_extract_s"] = p["t_extract_s"]
        elif p["phase"] == "done":
            res.update({k: v for k, v in p.items() if k != "phase"})
    if timed_out:
        res["status"] = ("timeout_in_extractor" if (("t_pre" in res or "--synth" in " ".join(args) or "synth" in args)
                                                    and "t_extract_s" not in res) else "timeout_before_extractor")
    elif proc.returncode != 0:
        res["status"] = "worker_error"
        res["stderr_tail"] = (se or "")[-300:]
    else:
        res["status"] = "completed" if res.get("ok", True) else "completed_not_ok"
    return res


# ------------------------------------------------------------------ measure
def select_sample() -> list:
    import math
    sel, seen = [], set()
    for label in SAMPLE_DATASETS:
        fname, proto = DATASETS[label]
        _, P = load_programs(fname)
        rows = []
        for p, r in P.items():
            if r.get("ok") and r["stats"].get("temporal_available") and os.path.exists(remap(p)):
                rows.append((r["stats"]["call_count"], p, r))
        rows.sort(key=lambda x: (x[0], x[1]))
        for q in QUANTILES:
            i = min(len(rows) - 1, max(0, int(math.ceil(q * len(rows))) - 1))
            L, p, r = rows[i]
            sel.append({"dataset": label, "protocol": proto, "quantile": q, "path": p,
                        "rec_L": L, "rec_U": r["stats"]["n_functions"], "rec_n_events": r["stats"]["n_events"],
                        "stratum": "quantile"})
        # documented extras: the investigated hash-table pair (published/test only)
    _, P = load_programs("programs_test_published.json")
    for p, r in P.items():
        if r.get("ok") and os.path.basename(p) in ("ds_hash_table.py", "ds_hash_table__sp-1_s0.py"):
            sel.append({"dataset": "published/test", "protocol": "published", "quantile": None, "path": p,
                        "rec_L": r["stats"]["call_count"], "rec_U": r["stats"]["n_functions"],
                        "rec_n_events": r["stats"]["n_events"], "stratum": "pair112_investigation"})
    return sel


def measure() -> dict:
    from concurrent.futures import ThreadPoolExecutor
    sample = select_sample()
    # de-duplicate on (dataset, path)
    uniq, seen = [], set()
    for s in sample:
        k = (s["dataset"], s["path"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(s)
    # order: biggest predicted first so a pool of 3 stays balanced
    uniq.sort(key=lambda s: -pairs_cost(s["rec_U"], s["rec_L"]))
    load0 = os.getloadavg()

    def job(s):
        r = run_sub(["--worker", "program", "--path", remap(s["path"]), "--protocol", s["protocol"]], CAP_S)
        r.update({"dataset": s["dataset"], "protocol": s["protocol"], "quantile": s["quantile"],
                  "stratum": s["stratum"], "path": s["path"], "rec_L": s["rec_L"], "rec_U": s["rec_U"],
                  "rec_n_events": s["rec_n_events"]})
        print(f"  {s['dataset']:28s} q={s['quantile']} L={s['rec_L']:5d} U={s['rec_U']:3d} -> {r['status']} "
              f"wall={r['wall_s']}s ext={r.get('t_extract_s')}", flush=True)
        return r

    t0 = time.time()
    with ThreadPoolExecutor(WORKERS) as ex:
        res = list(ex.map(job, uniq))
    return {"cap_s": CAP_S, "workers": WORKERS, "sample_size": len(res), "loadavg_start": load0,
            "loadavg_end": os.getloadavg(), "elapsed_s": round(time.time() - t0, 1), "results": res}


def synth() -> dict:
    from concurrent.futures import ThreadPoolExecutor
    cells = []
    for U in (4, 8, 16, 32, 64):
        for L in (200, 400, 800, 1600, 3200):
            if L >= U:
                cells.append((U, L))
    cells.sort(key=lambda c: -pairs_cost(*c))
    load0 = os.getloadavg()

    def job(c):
        U, L = c
        r = run_sub(["--worker", "synth", "--U", str(U), "--L", str(L)], CAP_S)
        r.update({"U_req": U, "L_req": L})
        print(f"  synth U={U} L={L} -> {r['status']} {r.get('t_extract_s')}", flush=True)
        return r

    t0 = time.time()
    with ThreadPoolExecutor(WORKERS) as ex:
        res = list(ex.map(job, cells))
    return {"cap_s": CAP_S, "workers": WORKERS, "loadavg_start": load0, "loadavg_end": os.getloadavg(),
            "elapsed_s": round(time.time() - t0, 1), "results": sorted(res, key=lambda r: (r["U_req"], r["L_req"]))}


def extras() -> dict:
    """Follow-up on the ds_hash_table pairs: (i) cold vs warm `random` import state, (ii) interpreter speed
    (3.11 / 3.12 / 3.13) on one synthetic cell and on the warm ds_hash_table variant. Cap 120 s each."""
    from concurrent.futures import ThreadPoolExecutor
    home = os.path.expanduser("~/.pyenv/versions")
    pys = {v: f"{home}/{v}/bin/python{v.rsplit('.', 1)[0]}" for v in ("3.11.15", "3.12.10", "3.13.5")}
    base = str(REPO / "benchmark/corpus/base_programs/ds_hash_table.py")
    var = str(REPO / "benchmark/datasets/variants/test/ds_hash_table__sp-1_s0.py")
    jobs = []
    for v, py in pys.items():
        jobs.append(("synth U=16 L=800", v, ["--worker", "synth", "--U", "16", "--L", "800"], py))
    for v, py in pys.items():
        for name, path in (("ds_hash_table.py(base)", base), ("ds_hash_table__sp-1_s0.py(variant)", var)):
            jobs.append((f"{name} warm=random", v, ["--worker", "program", "--path", path, "--protocol", "published", "--warm", "random"], py))
    load0 = os.getloadavg()

    def job(j):
        label, v, args, py = j
        r = run_sub(args, CAP_S, python=py)
        r.update({"job": label, "python": v})
        print(f"  {label} py{v} -> {r['status']} ext={r.get('t_extract_s')} L={r.get('L')} U={r.get('U')}", flush=True)
        return r

    with ThreadPoolExecutor(WORKERS) as ex:
        res = list(ex.map(job, jobs))
    return {"cap_s": CAP_S, "workers": WORKERS, "loadavg_start": load0, "loadavg_end": os.getloadavg(), "results": res}


# ------------------------------------------------------------------ fit
def ols(X, y):
    import math
    n, k = len(X), len(X[0])
    A = [[sum(X[r][i] * X[r][j] for r in range(n)) for j in range(k)] for i in range(k)]
    b = [sum(X[r][i] * y[r] for r in range(n)) for i in range(k)]
    for i in range(k):  # gauss
        piv = max(range(i, k), key=lambda r: abs(A[r][i]))
        A[i], A[piv], b[i], b[piv] = A[piv], A[i], b[piv], b[i]
        for r in range(i + 1, k):
            f = A[r][i] / A[i][i]
            for c in range(i, k):
                A[r][c] -= f * A[i][c]
            b[r] -= f * b[i]
    beta = [0.0] * k
    for i in reversed(range(k)):
        beta[i] = (b[i] - sum(A[i][c] * beta[c] for c in range(i + 1, k))) / A[i][i]
    ybar = sum(y) / n
    ss_tot = sum((v - ybar) ** 2 for v in y)
    ss_res = sum((y[r] - sum(beta[i] * X[r][i] for i in range(k))) ** 2 for r in range(n))
    return beta, (1 - ss_res / ss_tot if ss_tot > 0 else float("nan")), n


def fit_models(points, label):
    import math
    """points: (L, U, t). Model A: ln t = a + b ln L + c ln U. Model B: ln t = a + s ln(C(U,2) L(L-1))."""
    pts = [(L, U, t) for L, U, t in points if t >= 0.05 and U >= 2 and L >= 2]
    out = {"label": label, "n_used": len(pts), "min_time_filter_s": 0.05}
    if len(pts) < 4:
        out["note"] = "insufficient points"
        return out
    y = [math.log(t) for _, _, t in pts]
    bA, r2A, n = ols([[1, math.log(L), math.log(U)] for L, U, _ in pts], y)
    out["A_lnt=a+b*lnL+c*lnU"] = {"a": bA[0], "exp_L": bA[1], "exp_U": bA[2], "R2": r2A}
    bB, r2B, _ = ols([[1, math.log(pairs_cost(U, L))] for L, U, _ in pts], y)
    out["B_lnt=a+s*ln(C(U,2)*L^2)"] = {"a": bB[0], "slope": bB[1], "R2": r2B}
    ks = sorted(t / pairs_cost(U, L) for L, U, t in pts)
    out["sec_per_inner_step_median"] = ks[len(ks) // 2]
    out["sec_per_inner_step_min_max"] = [ks[0], ks[-1]]
    return out


def fit(meas: dict, syn: dict, harv: dict) -> dict:
    res = {}
    sp = [(r["L"], r["U"], r["t_extract_s"]) for r in syn["results"] if r["status"] == "completed" and "t_extract_s" in r]
    res["synthetic_extractor_only"] = fit_models(sp, "synthetic call sequences, extractor only")
    rp = [(r["L"], r["U"], r["t_extract_s"]) for r in meas["results"]
          if r["status"] in ("completed",) and r.get("t_extract_s") is not None and r.get("L")]
    ep = []
    ef = OUT_ART / "P2_10_extras.json"
    if ef.exists():
        ep = [(r["L"], r["U"], r["t_extract_s"]) for r in json.load(open(ef))["results"]
              if r["python"] == "3.13.5" and r["job"].endswith("warm=random") and r["status"] == "completed" and r.get("t_extract_s")]
    res["real_programs_extractor_only"] = fit_models(rp + ep, "real sampled programs (+ warm ds_hash_table, py3.13), extract_temporal only")
    tp = [(r["L"], r["U"], r["t_pre"]) for r in meas["results"] if r.get("t_pre") is not None and r.get("L")]
    res["real_programs_pre_extractor(load+trace+v3 genome)"] = fit_models(tp, "real programs: load + trace + v3 genome (before extractor)")
    k = res["synthetic_extractor_only"].get("sec_per_inner_step_median")
    res["counts"] = {
        "measured_total": len(meas["results"]),
        "completed": sum(1 for r in meas["results"] if r["status"] == "completed"),
        "timeouts": sum(1 for r in meas["results"] if r["timeout"]),
        "synthetic_cells": len(syn["results"]),
        "synthetic_timeouts": sum(1 for r in syn["results"] if r["timeout"]),
    }
    # Predictions over every frozen program (PREDICTED, not measured)
    pred = {}
    if k:
        for label, (fname, proto) in DATASETS.items():
            _, P = load_programs(fname)
            rows = []
            for p, r in P.items():
                if r.get("ok") and r["stats"].get("temporal_available"):
                    rows.append((pairs_cost(r["stats"]["n_functions"], r["stats"]["call_count"]) * k, p, r["stats"]))
            over = [(round(t, 1), os.path.basename(p), s["call_count"], s["n_functions"]) for t, p, s in rows if t > 60]
            pred[label] = {"k_sec_per_step": k, "n_programs_pred_over_60s": len(over),
                           "n_programs_pred_over_120s": sum(1 for t, *_ in rows if t > 120),
                           "predicted_sum_extractor_s": round(sum(t for t, *_ in rows), 1),
                           "recorded_wall_time_s_total": harv["programs_files"][label]["wall_time_s_total"],
                           "predicted_over_60s_programs(top25 by time)": sorted(over, reverse=True)[:25]}
    res["predicted_over_frozen_programs(NOT measured)"] = pred
    return res


# ------------------------------------------------------------------ tables
def fmt(x, n=3):
    return "" if x is None else (f"{x:.{n}f}" if isinstance(x, float) else str(x))


def write_tables(harv, meas, syn, fits):
    OUT_TAB.mkdir(parents=True, exist_ok=True)
    L = ["# P2_10 harvested size and wall-time fields (frozen artifacts, nothing re-run)", "",
         "EXPLORATORY. Per-program and per-pair wall time are NOT recorded in any frozen artifact; only "
         "dataset-level `wall_time_s` exists (programs_*.json). Size fields come from `stats` of each program. "
         "`sum C(U,2)*L^2` is the inner-loop iteration count of temporal_genome_v5.py:374-382 (derived, not measured).", "",
         "| dataset | protocol | n_prog | n_ok | wall_time_s | mean s/prog | L p50 | L p90 | L p99 | L max | U max | #L>=1000 | #L>=3000 | #trunc | sum C(U,2)L^2 | max C(U,2)L^2 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in harv["programs_files"].items():
        l, u = v["call_count_L"], v["n_functions_U"]
        L.append(f"| {k} | {v['protocol']} | {v['n_programs']} | {v['n_ok']} | {v['wall_time_s_total']} | "
                 f"{v['wall_time_s_per_program_mean']} | {l['p50']} | {l['p90']} | {l['p99']} | {l['max']} | {u['max']} | "
                 f"{v['n_programs_L_ge_1000']} | {v['n_programs_L_ge_3000']} | "
                 f"{v['n_truncated_programs(any trace hit 5000-event cap)']} | {v['sum_C(U,2)*L^2_steps']:.3g} | {v['max_C(U,2)*L^2_steps']:.3g} |")
    L += ["", "## Pair files (size fields; none carry a timing field)", "",
          "| pairs file | n_pairs | evaluated | timing fields | base n_events max | variant n_events max | pairs with a trace at the 5000-event cap |",
          "|---|---|---|---|---|---|---|"]
    for k, v in harv["pairs_files"].items():
        L.append(f"| {k} | {v['n_pairs']} | {v['n_evaluated']} | {','.join(v['timing_fields_present']) or 'none'} | "
                 f"{fmt(v['base_n_events_max'])} | {fmt(v['variant_n_events_max'])} | {fmt(v['n_pairs_with_truncated_trace'])} |")
    L += ["", "Recorded external observation (not a frozen artifact): " + harv["other"]["recorded_progress_log_mac_v5.log"], "",
          "External sets (QuixBugs, BugsInPy) and V9c/V10: no program-level artifact, no timing field; V9c pair files carry "
          "n_events only; V10 pair file carries neither (see P2_10_runtime_harvest.json)."]
    (OUT_TAB / "P2_10_harvest.md").write_text("\n".join(L) + "\n")

    M = ["# P2_10 measured sample (real programs, 120 s subprocess cap)", "",
         f"Workers {meas['workers']}, loadavg start {meas['loadavg_start']}, end {meas['loadavg_end']}. "
         "t_pre = module load + tracing + v3 genome (everything before extract_temporal); t_ext = extract_temporal only. "
         "`timeout_in_extractor` means the 120 s cap hit after tracing finished (t_ext > 120 - t_pre, censored).", "",
         "| dataset | q | path | rec L | rec U | status | wall s | t_pre s | t_ext s | steps C(U,2)L^2 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(meas["results"], key=lambda r: (r["dataset"], r["rec_L"])):
        M.append(f"| {r['dataset']} | {fmt(r['quantile'],2)} | {os.path.basename(r['path'])} | {r['rec_L']} | {r['rec_U']} | {r['status']} | "
                 f"{r['wall_s']} | {fmt(r.get('t_pre'))} | {fmt(r.get('t_extract_s'))} | {pairs_cost(r['rec_U'], r['rec_L']):.3g} |")
    (OUT_TAB / "P2_10_measured_sample.md").write_text("\n".join(M) + "\n")

    S = ["# P2_10 synthetic extractor microbenchmark (extract_temporal only, 120 s cap)", "",
         "| U | L | status | t_extract s | C(U,2)L^2 | ns/step |", "|---|---|---|---|---|---|"]
    for r in syn["results"]:
        st = pairs_cost(r["U_req"], r["L_req"])
        S.append(f"| {r['U_req']} | {r['L_req']} | {r['status']} | {fmt(r.get('t_extract_s'))} | {st:.3g} | "
                 f"{fmt(r['t_extract_s'] / st * 1e9, 1) if r.get('t_extract_s') else ''} |")
    (OUT_TAB / "P2_10_synthetic_grid.md").write_text("\n".join(S) + "\n")

    ef = OUT_ART / "P2_10_extras.json"
    if ef.exists():
        e = json.load(open(ef))
        X = ["# P2_10 follow-up: ds_hash_table (warm `random`) and interpreter speed", "",
             f"loadavg start {e['loadavg_start']} end {e['loadavg_end']}; 3 workers concurrently, so absolute seconds are load-sensitive.", "",
             "| job | python | status | L | U | t_extract s |", "|---|---|---|---|---|---|"]
        for r in e["results"]:
            X.append(f"| {r['job']} | {r['python']} | {r['status']} | {r.get('L')} | {r.get('U')} | {fmt(r.get('t_extract_s'))} |")
        (OUT_TAB / "P2_10_extras.md").write_text("\n".join(X) + "\n")
    F = ["# P2_10 scaling fits and predictions", ""]
    for k in ("synthetic_extractor_only", "real_programs_extractor_only", "real_programs_pre_extractor(load+trace+v3 genome)"):
        v = fits[k]
        F.append(f"## {k} (n={v['n_used']}, points with t >= 0.05 s)")
        for kk, vv in v.items():
            if kk.startswith(("A_", "B_")) or kk.startswith("sec_per"):
                F.append(f"- {kk}: {json.dumps(vv)}")
        F.append("")
    F += ["## Counts", json.dumps(fits["counts"]), "",
          "## Predicted extractor time from the synthetic fit (PREDICTED, not measured)", "",
          "| dataset | pred sum s | recorded wall_time_s | #prog >60 s | #prog >120 s |", "|---|---|---|---|---|"]
    for k, v in fits["predicted_over_frozen_programs(NOT measured)"].items():
        F.append(f"| {k} | {v['predicted_sum_extractor_s']} | {v['recorded_wall_time_s_total']} | "
                 f"{v['n_programs_pred_over_60s']} | {v['n_programs_pred_over_120s']} |")
    F += ["", "### Programs predicted over 60 s (top 25 per dataset: pred s, file, L, U)", ""]
    for k, v in fits["predicted_over_frozen_programs(NOT measured)"].items():
        F.append(f"- {k}: " + "; ".join(f"{t}s {f} (L={l},U={u})" for t, f, l, u in v["predicted_over_60s_programs(top25 by time)"]))
    (OUT_TAB / "P2_10_fits.md").write_text("\n".join(F) + "\n")


def machine() -> dict:
    import platform
    import subprocess
    mi = {"platform": platform.platform(), "python": sys.version.split()[0], "PYTHONHASHSEED": os.environ.get("PYTHONHASHSEED"),
          "cpu_count": os.cpu_count(), "date": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        mi["cpu"] = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
    except Exception:
        pass
    return mi


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="all", choices=["harvest", "measure", "synth", "extras", "fit", "all"])
    ap.add_argument("--worker", choices=["program", "synth"])
    ap.add_argument("--path")
    ap.add_argument("--warm", default="")
    ap.add_argument("--protocol")
    ap.add_argument("--U", type=int)
    ap.add_argument("--L", type=int)
    a = ap.parse_args()
    if a.worker == "program":
        worker_program(a.path, a.protocol, a.warm)
        return 0
    if a.worker == "synth":
        worker_synth(a.U, a.L)
        return 0
    OUT_ART.mkdir(parents=True, exist_ok=True)
    f_h, f_m, f_s, f_f = (OUT_ART / n for n in ("P2_10_runtime_harvest.json", "P2_10_measurements.json",
                                                "P2_10_synthetic.json", "P2_10_fits.json"))
    if a.cmd in ("harvest", "all"):
        h = harvest(); h["machine"] = machine(); f_h.write_text(json.dumps(h, indent=1))
        print("harvest done")
    if a.cmd in ("synth", "all"):
        s = synth(); s["machine"] = machine(); f_s.write_text(json.dumps(s, indent=1))
    if a.cmd in ("extras", "all"):
        e = extras(); e["machine"] = machine(); (OUT_ART / "P2_10_extras.json").write_text(json.dumps(e, indent=1))
    if a.cmd in ("measure", "all"):
        m = measure(); m["machine"] = machine(); f_m.write_text(json.dumps(m, indent=1))
    if a.cmd in ("fit", "all"):
        h, m, s = (json.load(open(f)) for f in (f_h, f_m, f_s))
        fits = fit(m, s, h); fits["machine"] = machine(); f_f.write_text(json.dumps(fits, indent=1))
        write_tables(h, m, s, fits)
        print("fit + tables done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
