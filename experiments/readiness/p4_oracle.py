#!/usr/bin/env python3
"""Phase 4 dynamic oracle for the independent evaluation set (no SBG score is computed or read here).

Executes Python files ONLY inside Podman (--network none, read-only root, resource limits, per-call and per-file time limits)
and records, for each file, the observable behaviour of its structurally selected entry function on two fixed input batteries:

  B1  the protocol battery (experiments/final/protocol.py, 11 inputs, synthesised from the entry's annotations): exactly the
      inputs the frozen SBG harness traces.  The PRIMARY label is defined on B1 (same convention as v10_independent).
  B2  an extended battery (EXT_*, below, 12 further inputs per family, fixed literals) NOT seen by the harness.  B2 is used
      only to detect label ambiguity: an EQUIVALENT-on-B1 pair that differs on B2 is excluded from the primary population.

Per input the record is (status, return-value repr digest, exception type + message, post-call argument repr digest, stdout digest).
Two files are EQUIVALENT only if every field is identical on every input of the battery; equivalence holds on the declared
inputs only.  Comparison is done on digests (full repr hashed; a truncated repr is kept for human audit).

Host usage (library):  run_oracle(paths, det=False) -> {path: record}
Container entry:       python -P -s -B p4_oracle.py worker --list L.json --out R.json   (run by run_oracle via podman)
Single-file subprocess: python -P -s -B p4_oracle.py exec-one FILE                      (run by the worker)
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import resource
import signal
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
IMAGE = "localhost/sbg-repro:local"
PER_CALL_S = 2.0
PER_FILE_S = 90
STDOUT_CAP = 100_000
REPR_KEEP = 160

EXT_LIST = [[5, 5, 5], [9, 1], [-1, -2, -3, -4], [7, 3, 7, 3, 7], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], [100, -100, 0],
            [4, 4], [6, 2, 8, 4, 10, 0], [1, 1, 2, 3, 5, 8, 13, 21], [12, 11, 10], [0, 1], [2, 7, 1, 8, 2, 8, 1, 8, 2, 8]]
EXT_STR = ["ab", "aab", "Hello, World", "abcabc", "level", "a b c", "12345", "x=1;y=2", "ZzYy", "  ", "banana", "The quick brown fox"]
EXT_INT = [4, 6, 7, 9, 12, 13, 20, 25, 30, 50, 64, 97]
EXT_FLOAT = [0.1, 1.5, -2.0, 3.0, 4.75, 9.99, -0.5, 12.0, 25.0, 0.333, 50.5, -7.25]
EXT_BOOL = [True, False, False, True, True, False, True, False, True, True, False, False]
EXT_DICT = [{"a": ["b"], "b": ["a"]}, {1: [2, 3], 2: [3], 3: []}, {"p": [], "q": [], "r": []}, {"a": ["a"]},
            {0: [1], 1: [2], 2: [3], 3: [4], 4: []}, {"x": ["y", "z"], "y": ["z"], "z": []}, {"m": ["n"], "n": ["m"], "o": ["m"]},
            {1: [], 2: [], 3: []}, {"k": ["l", "m"], "l": ["m"], "m": ["k"]}, {5: [6], 6: [7], 7: [5, 6]}, {"a": ["b"], "b": ["c"], "c": ["d"], "d": []},
            {2: [1], 1: [0], 0: []}]
EXT = {"list": EXT_LIST, "str": EXT_STR, "int": EXT_INT, "float": EXT_FLOAT, "bool": EXT_BOOL, "dict": EXT_DICT}


class _Timeout(BaseException):
    pass


def _alarm(*_):
    raise _Timeout()


def _sha(x: str) -> str:
    return hashlib.sha256(x.encode("utf-8", "replace")).hexdigest()


def ext_inputs(source: str, entry_name: str):
    """B2 inputs for the entry function (zip rule of protocol.synthesise_inputs, EXT batteries)."""
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from experiments.final.protocol import _function_signature, annotation_family
    tree = ast.parse(source)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == entry_name)
    fams = [annotation_family(a) for a in _function_signature(fn)]
    if not fams:
        return [None]
    cols = [EXT[f] for f in fams]
    out = []
    for i in range(12):
        vals = tuple(c[i % len(c)] for c in cols)
        out.append(vals[0] if len(vals) == 1 else vals)
    return copy.deepcopy(out)


def _call(fn, args):
    return fn() if args is None or args == [None] else (fn(*args) if isinstance(args, tuple) else fn(args))


def exec_one(path: str) -> dict:
    """Run inside the sandbox. Never raises; returns a record."""
    sys.path.insert(0, str(REPO))
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024 ** 3, 2 * 1024 ** 3))
    sys.setrecursionlimit(3000)
    src = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    rec = {"path": path, "src_sha256": hashlib.sha256(src.encode()).hexdigest()}
    try:
        from experiments.final.entry_policy import select_entry_structural, EntryPointError
        dec = select_entry_structural(src)
    except Exception as exc:                                                  # noqa: BLE001
        return {**rec, "load_error": f"entry:{type(exc).__name__}:{str(exc)[:120]}"}
    rec.update(entry=dec.name, structural_id=dec.structural_id, interface=[list(dec.interface[0]), dec.interface[1]], arity=dec.arity)
    try:
        b2 = ext_inputs(src, dec.name)
    except Exception as exc:                                                  # noqa: BLE001
        return {**rec, "load_error": f"ext_inputs:{type(exc).__name__}"}
    while str(REPO) in sys.path:                      # the program under test must not see the repository on sys.path
        sys.path.remove(str(REPO))
    old = signal.signal(signal.SIGALRM, _alarm)
    try:
        signal.setitimer(signal.ITIMER_REAL, 10.0)
        try:
            spec = importlib.util.spec_from_file_location("_p4_mod", path)
            mod = importlib.util.module_from_spec(spec)
            with contextlib.redirect_stdout(io.StringIO()):
                spec.loader.exec_module(mod)
            fn = getattr(mod, dec.name)
        except _Timeout:
            return {**rec, "load_error": "import_timeout"}
        except BaseException as exc:                                          # noqa: BLE001
            return {**rec, "load_error": f"import:{type(exc).__name__}:{str(exc)[:120]}"}
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        for bname, inputs in (("B1", dec.inputs), ("B2", b2)):
            outs = []
            for inp in inputs:
                args = copy.deepcopy(inp)
                buf = io.StringIO()
                signal.setitimer(signal.ITIMER_REAL, PER_CALL_S)
                try:
                    with contextlib.redirect_stdout(buf):
                        r = _call(fn, args)
                    o = {"status": "ok", "ret": repr(r)}
                except _Timeout:
                    o = {"status": "timeout", "ret": ""}
                except BaseException as exc:                                  # noqa: BLE001
                    o = {"status": "exc", "ret": f"{type(exc).__name__}:{str(exc)[:200]}"}
                finally:
                    signal.setitimer(signal.ITIMER_REAL, 0)
                o["args_after"] = repr(args)
                o["stdout"] = buf.getvalue()[:STDOUT_CAP]
                o["sig"] = _sha(json.dumps([o["status"], o["ret"], o["args_after"], o["stdout"]]))
                o["ret"], o["args_after"], o["stdout"] = o["ret"][:REPR_KEEP], o["args_after"][:REPR_KEEP], o["stdout"][:REPR_KEEP]
                outs.append(o)
            rec[bname] = outs
    finally:
        signal.signal(signal.SIGALRM, old)
    return rec


def _run_subproc(path: str, hashseed: str) -> dict:
    env = {"PYTHONHASHSEED": hashseed, "PYTHONDONTWRITEBYTECODE": "1", "PATH": os.environ.get("PATH", "")}
    try:
        p = subprocess.run([sys.executable, "-P", "-s", "-B", __file__, "exec-one", path], capture_output=True, text=True,
                           timeout=PER_FILE_S, env=env, cwd="/tmp")
    except subprocess.TimeoutExpired:
        return {"path": path, "load_error": "file_timeout"}
    lines = [l for l in p.stdout.splitlines() if l.startswith("@@REC@@")]
    if not lines:
        return {"path": path, "load_error": f"no_record(rc={p.returncode}):{p.stderr[-120:]}"}
    return json.loads(lines[-1][7:])


def worker(list_file: str, out_file: str):
    import concurrent.futures
    spec = json.loads(pathlib.Path(list_file).read_text())
    seeds = ["0", "1"] if spec.get("det") else ["0"]

    def one(item):
        recs = [_run_subproc(item["path"], s) for s in seeds]
        rec = recs[0]
        rec["id"] = item["id"]
        if len(recs) > 1:
            rec["deterministic"] = all(_strip(r) == _strip(recs[0]) for r in recs[1:])
        return rec
    with concurrent.futures.ThreadPoolExecutor(spec.get("jobs", 4)) as ex:
        res = list(ex.map(one, spec["files"]))
    pathlib.Path(out_file).write_text(json.dumps(res))


def _strip(r):
    return {k: ([x.get("sig") for x in v] if k in ("B1", "B2") else v) for k, v in r.items() if k != "deterministic"}


# ---------------------------------------------------------------------------------------------------------------------
# host side
# ---------------------------------------------------------------------------------------------------------------------
def run_oracle(paths, stage_dir: pathlib.Path, det: bool = False, jobs: int = 4, log=None) -> dict:
    """Execute every file (host path) inside Podman; returns {host_path: record}.  `stage_dir` is a scratch directory."""
    stage_dir = pathlib.Path(stage_dir)
    files_dir, out_dir = stage_dir / "files", stage_dir / "out"
    files_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    items, back = [], {}
    for n, p in enumerate(paths):
        sid = f"f{n:06d}"
        (files_dir / f"{sid}.py").write_bytes(pathlib.Path(p).read_bytes())
        items.append({"id": sid, "path": f"/stage/files/{sid}.py"})
        back[sid] = str(p)
    (out_dir / "list.json").write_text(json.dumps({"files": items, "det": det, "jobs": jobs}))
    (out_dir / "result.json").unlink(missing_ok=True)
    cmd = ["podman", "run", "--rm", "--network", "none", "--read-only", "--tmpfs", "/tmp:rw,size=128m", "--memory", "3g", "--cpus", str(jobs),
           "--pids-limit", "512", "--cap-drop", "all", "--security-opt", "no-new-privileges", "--userns", "keep-id",
           "-v", f"{REPO}:/repo:ro", "-v", f"{stage_dir}/files:/stage/files:ro", "-v", f"{out_dir}:/out:rw",
           "-e", "PYTHONDONTWRITEBYTECODE=1", IMAGE, "python", "-P", "-s", "-B", "/repo/experiments/readiness/p4_oracle.py", "worker",
           "--list", "/out/list.json", "--out", "/out/result.json"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not (out_dir / "result.json").exists():
        raise RuntimeError(f"podman oracle failed rc={r.returncode}: {r.stderr[-500:]}")
    res = json.loads((out_dir / "result.json").read_text())
    if log is not None:
        log.append({"event": "oracle_batch", "n_files": len(paths), "det": det, "image": IMAGE, "podman_cmd": " ".join(cmd[:cmd.index(IMAGE)]) + " " + IMAGE})
    return {back[x["id"]]: x for x in res}


def usable(rec) -> bool:
    return bool(rec) and "load_error" not in rec and not any(o["status"] == "timeout" for b in ("B1", "B2") for o in rec.get(b, []))


def sigs(rec, b):
    return [o["sig"] for o in rec[b]]


def compare(a, b) -> dict:
    """Behavioural comparison of two usable records (same entry interface required by the caller)."""
    d1 = [i for i, (x, y) in enumerate(zip(sigs(a, "B1"), sigs(b, "B1"))) if x != y]
    d2 = [i for i, (x, y) in enumerate(zip(sigs(a, "B2"), sigs(b, "B2"))) if x != y]
    return {"b1_diff_inputs": d1, "b2_diff_inputs": d2, "n_b1": len(a["B1"]), "n_b2": len(a["B2"]),
            "b1_equal": not d1 and len(a["B1"]) == len(b["B1"]), "b2_equal": not d2 and len(a["B2"]) == len(b["B2"])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["worker", "exec-one"])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--list")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "exec-one":
        print("@@REC@@" + json.dumps(exec_one(a.file)))
    else:
        worker(a.list, a.out)


if __name__ == "__main__":
    main()
