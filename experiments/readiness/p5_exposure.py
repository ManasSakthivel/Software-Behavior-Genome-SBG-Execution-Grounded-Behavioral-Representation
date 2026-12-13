#!/usr/bin/env python3
"""P5 (b): does the protocol's input battery expose the buggy/fixed difference?  EXPLORATORY, harness-change disclosure: this
script only EXECUTES programs on the protocol's own inputs; it reads no SBG score and chooses no input.
Two exposure definitions (both existing frozen execution code, imported, not re-implemented):
  D1  experiments/final/external_bugsinpy._output_reference : protocol entry (select_entry_output_free) + protocol inputs,
      per input 'ret:<repr>' / 'exc:<Type>' / 'timeout' (1 s thread limit).  Exposed iff any input's string differs.
  D2  benchmark/scripts/generate_v10_independent.oracle : structural entry (entry_policy.select_entry_structural), 11 inputs,
      (status, value|exc type, post-call args, stdout), 2 s SIGALRM.  Exposed iff any input's tuple differs.
D1c = D1 after stripping repr artefacts that differ per FILE rather than per behaviour (module-name tokens _bugsinpy_ref_N, temp-file paths,
generator-object names, the fn_ prefix SP-2 adds); regexes in _CLEAN.  D2 is SECONDARY (not the v7 battery's entry policy); D2 strings get the same 0x-address normalisation as D1.  Runs with PYTHONHASHSEED=0.
Unknown (None) when either side's execution is unusable (entry/ load failure).
Each file runs in its own subprocess (isolates non-terminating programs).  Pairs = every evaluated row of the frozen pair files
(QuixBugs canonical v7, BugsInPy v7), positives and negatives (negatives are a sanity check: SP variants should not differ).
Usage: p5_exposure.py [--jobs 3]       Writes artifacts/readiness/P5_exposure.json"""
import argparse, concurrent.futures as cf, json, os, pathlib, platform, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R)); sys.path.insert(0, str(R / "experiments" / "final"))
FILES = {"quixbugs": "artifacts/final/pairs_quixbugs_canonical_output_free_v7.jsonl",
         "bugsinpy": "artifacts/final/pairs_bugsinpy_output_free_v7.jsonl"}
def jl(p): return [json.loads(l) for l in pathlib.Path(p).read_text().splitlines() if l.strip()]

def worker(path, which):
    out = {}
    td = tempfile.mkdtemp(prefix="p5_"); os.chdir(td)
    if which == "d1":
        try:
            import types, importlib.util
            from experiments.final.external_bugsinpy import _output_reference
            out["d1"] = _output_reference(R / path)
            try:                                   # log the protocol's entry choice (same call extraction.extract_program makes)
                from experiments.final.protocol import select_entry_output_free
                m = types.ModuleType("_p5_entry"); sp = importlib.util.spec_from_file_location("_p5_entry", str(R / path))
                so = sys.stdout; sys.stdout = open(os.devnull, "w")
                try: sp.loader.exec_module(m); fn, disc, _ = select_entry_output_free(m, (R / path).read_text())
                finally: sys.stdout = so
                out["d1_entry"] = [getattr(fn, "__name__", None), disc]
            except BaseException as e: out["d1_entry"] = None
        except BaseException as e: out["d1"] = None; out["d1_err"] = f"{type(e).__name__}: {e}"[:200]
    else:
        try:
            from benchmark.scripts.generate_v10_independent import oracle
            out["d2"] = oracle(R / path)
        except BaseException as e: out["d2"] = None; out["d2_err"] = f"{type(e).__name__}: {e}"[:200]
    sys.stdout.write("@@" + json.dumps(out)); sys.stdout.flush(); os._exit(0)

def run(path):
    res = {}
    for which in ("d2", "d1"):                     # separate subprocess per definition: D1 timeout threads cannot leak into D2
        try:
            p = subprocess.run([sys.executable, __file__, "--worker", path, "--which", which], capture_output=True, text=True, cwd=str(R),
                               timeout=300, env=dict(os.environ, PYTHONHASHSEED="0", PYTHONPATH=str(R)))
            s = p.stdout.rsplit("@@", 1)
            res.update(json.loads(s[1]) if len(s) == 2 else {which: None, which + "_err": p.stderr[-300:]})
        except subprocess.TimeoutExpired:
            res.update({which: None, which + "_err": "worker timeout"})
    return path, res

import re as _re
_ADDR = _re.compile(r"0x[0-9a-fA-F]+")
def _norm(x):                                       # D2 only: same 0x-address normalisation D1 applies (_ADDRESS in external_bugsinpy)
    return [_ADDR.sub("0x?", i) if isinstance(i, str) else i for i in x] if isinstance(x, (list, tuple)) else x
_CLEAN = [(_re.compile(r"_bugsinpy_ref_\d+"), "M"), (_re.compile(r"/(?:var/folders|tmp|private)[^'\"]*"), "PATH"),
          (_re.compile(r"<generator object \w+"), "<generator object"), (_re.compile(r"\bfn_(?=\w)"), "")]
def _clean(x):                                     # D1c only: strips per-file module names, temp paths, generator names (repr artefacts, not behaviour)
    if not isinstance(x, str): return x
    for rx, t in _CLEAN: x = rx.sub(t, x)
    return x
def differs_clean(a, b):
    if a is None or b is None or len(a) != len(b): return None
    return any(_clean(x) != _clean(y) for x, y in zip(a, b))
def differs(a, b):
    if a is None or b is None or len(a) != len(b): return None
    return any(_norm(x) != _norm(y) for x, y in zip(a, b))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--jobs", type=int, default=3); ap.add_argument("--worker"); ap.add_argument("--which")
    a = ap.parse_args()
    if a.worker: worker(a.worker, a.which)
    rows = {k: [r for r in jl(R / f) if r["evaluated"]] for k, f in FILES.items()}
    paths = sorted({p for rs in rows.values() for r in rs for p in (r["base_path"], r["variant_path"])})
    print(len(paths), "files", flush=True)
    res = {}
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for i, (p, o) in enumerate(ex.map(run, paths), 1):
            res[p] = o
            if i % 25 == 0: print(i, flush=True)
    out = {"label": "EXPLORATORY (P5b); execution only, no SBG score read", "python": sys.version, "platform": platform.platform(),
           "pythonhashseed": os.environ.get("PYTHONHASHSEED"), "definitions": __doc__, "pairs": {}}
    for k, rs in rows.items():
        out["pairs"][k] = [{"pair_id": r["pair_id"], "base_id": r.get("base_id") or r.get("bug_id"), "cluster": r.get("base_id") or r.get("bug_id"),
                            "label": r["label"], "base_path": r["base_path"], "variant_path": r["variant_path"],
                            "d1_exposed": differs(res[r["base_path"]]["d1"], res[r["variant_path"]]["d1"]),
                            "d1c_exposed": differs_clean(res[r["base_path"]]["d1"], res[r["variant_path"]]["d1"]),
                            "d2_exposed": differs(res[r["base_path"]]["d2"], res[r["variant_path"]]["d2"]),
                            "d1_n_inputs": len(res[r["base_path"]]["d1"] or []),
                            "d2_n_inputs": len(res[r["base_path"]]["d2"] or []),
                            "d1_entry_base": res[r["base_path"]].get("d1_entry"), "d1_entry_variant": res[r["variant_path"]].get("d1_entry"),
                            "frozen_base_entry": r.get("base_entry"), "frozen_variant_entry": r.get("variant_entry"),
                            "frozen_output_reading_reference": r.get("output_reading_reference")} for r in rs]
    out["per_file_errors"] = {p: {k: v for k, v in o.items() if k.endswith("err") or k == "err"} for p, o in res.items()
                              if any(k.endswith("err") or k == "err" for k in o)}
    out["per_file_raw"] = res
    (R / "artifacts/readiness/P5_exposure.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, ps in out["pairs"].items():
        for d in ("d1", "d1c", "d2"):
            pos = [p for p in ps if p["label"] == 1]; neg = [p for p in ps if p["label"] == 0]
            print(k, d, "pos exposed", sum(p[d+"_exposed"] is True for p in pos), "/", len(pos), "unknown", sum(p[d+"_exposed"] is None for p in pos),
                  "| neg exposed", sum(p[d+"_exposed"] is True for p in neg), "/", len(neg), "unknown", sum(p[d+"_exposed"] is None for p in neg))
main()
