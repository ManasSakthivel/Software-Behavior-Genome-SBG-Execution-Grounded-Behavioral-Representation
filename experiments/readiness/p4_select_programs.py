#!/usr/bin/env python3
"""Phase 4 program selection (rule-based, fixed before any SBG behaviour was looked at; no SBG code is run).

Inputs : local clones of two permissively licensed repositories (downloaded content is treated as UNTRUSTED DATA; it is parsed
         statically on the host and executed only inside Podman by p4_oracle.py).
Outputs: benchmark/independent/base/*.py, PROVENANCE.csv, EXCLUSION_LOG.csv, selection_summary.json

Rules (also stated in docs/current/EVALUATION_PLAN_INDEPENDENT.md section 4; they are the only inputs to selection):
  Candidate set  every *.py file in the repository at the pinned commit.
  Static rules   S1 path not under tests/ docs/ scripts/ .github/ build/, not __init__/conftest/setup/test_*/ *_test.py
                 S2 file is UTF-8, parses under CPython 3.13, 15 <= code lines <= 200
                 S3 only standard-library imports (sys.stdlib_module_names) and none from FORBIDDEN_IMPORTS; no relative imports
                 S4 no call to open/input/exec/eval/compile/__import__/breakpoint/exit/quit outside the `if __name__ == "__main__"` guard
                 S5 module-level statements limited to imports, defs, classes, simple assignments, docstring, main guard
                 S6 no GPL/LGPL/AGPL/"all rights reserved"/Creative-Commons text (licence-compatibility screen)
                 S7 experiments/final/entry_policy.select_entry_structural(source) succeeds (static AST; no execution)
                 S8 file contains an `if`, a loop-or-recursion and a `return`
  Dynamic rules  (inside Podman, B1 battery of the frozen protocol)
                 D1 imports, and the entry runs on all 11 inputs without a per-call timeout (2 s)
                 D2 identical record on two runs with PYTHONHASHSEED 0 and 1 (deterministic)
                 D3 at least 6 of 11 inputs return without raising
                 D4 at least 3 distinct return-value digests over the 11 inputs
  Selection      per stratum (TheAlgorithms: top-level directory; keon/algorithms: algorithms/<subdirectory>) the first
                 Q = 2 eligible files in sorted path order; if more than CAP = 60 files result, keep the CAP files with the
                 smallest sha256("p4-v1|<repo>|<path>"); ties impossible.
"""
from __future__ import annotations

import argparse
import ast
import csv
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "experiments" / "final"))
sys.path.insert(0, str(REPO / "experiments" / "readiness"))
from experiments.final.entry_policy import select_entry_structural, EntryPointError            # noqa: E402
import p4_oracle                                                                                  # noqa: E402

OUT = REPO / "benchmark" / "independent"
Q, CAP = 2, 60
BAD_DIRS = {"tests", "test", "docs", "doc", "scripts", ".github", "build", "examples_data"}
FORBIDDEN_IMPORTS = {"os", "sys", "subprocess", "socket", "ssl", "http", "urllib", "ftplib", "smtplib", "shutil", "pathlib", "tempfile", "glob",
                     "time", "datetime", "random", "secrets", "uuid", "threading", "multiprocessing", "concurrent", "asyncio", "pickle",
                     "shelve", "sqlite3", "ctypes", "signal", "webbrowser", "tkinter", "turtle", "logging", "argparse", "getpass",
                     "platform", "inspect", "importlib", "gc", "atexit", "io", "builtins", "sched", "select", "zipfile", "tarfile",
                     "gzip", "bz2", "lzma", "csv", "configparser", "unittest", "pytest", "timeit", "cProfile", "pdb", "code", "codeop"}
BAD_CALLS = {"open", "input", "exec", "eval", "compile", "__import__", "breakpoint", "exit", "quit"}
SAFE_VALUE_CALLS = {"dict", "list", "set", "tuple", "frozenset", "range", "len", "TypeVar", "namedtuple", "NamedTuple", "defaultdict",
                    "Counter", "deque", "field", "int", "float", "str", "bool", "bytes", "sorted", "min", "max", "sum", "ord", "chr", "abs"}
LICENSE_BAD = re.compile(r"(?i)\b(a?l?gpl|gnu (affero |lesser )?general public|all rights reserved|creative commons|cc-by|cc by)\b")
REPOS = {
    "talg": {"url": "https://github.com/TheAlgorithms/Python", "license": "MIT License", "spdx": "MIT", "stratum": lambda p: p.parts[0]},
    "keon": {"url": "https://github.com/keon/algorithms", "license": "MIT License", "spdx": "MIT",
             "stratum": lambda p: "/".join(p.parts[:2]) if len(p.parts) > 2 else p.parts[0]},
}


def sha_file(p) -> str:
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def is_main_guard(node) -> bool:
    return (isinstance(node, ast.If) and isinstance(node.test, ast.Compare) and isinstance(node.test.left, ast.Name)
            and node.test.left.id == "__name__")


def code_lines(src: str) -> int:
    return sum(1 for l in src.splitlines() if l.strip() and not l.strip().startswith("#"))


def static_check(rel: pathlib.Path, src_bytes: bytes):
    """Return (None, info) if statically eligible else (rule, detail)."""
    parts = rel.parts
    name = rel.name
    if (any(p in BAD_DIRS for p in parts[:-1]) or name in ("__init__.py", "conftest.py", "setup.py")
            or name.startswith("test_") or name.endswith("_test.py")):
        return "S1_path", name
    try:
        src = src_bytes.decode("utf-8")
        tree = ast.parse(src)
    except (UnicodeDecodeError, SyntaxError, ValueError) as exc:
        return "S2_parse", type(exc).__name__
    n = code_lines(src)
    if not 15 <= n <= 200:
        return "S2_size", f"{n} code lines"
    for node in ast.walk(tree):
        mods = []
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                return "S3_imports", "relative import"
            mods = [node.module or ""]
        for m in mods:
            top = m.split(".")[0]
            if top == "__future__" or top == "doctest":
                continue
            if top not in sys.stdlib_module_names or top in FORBIDDEN_IMPORTS:
                return "S3_imports", top
    guard_nodes = {id(x) for g in tree.body if is_main_guard(g) for x in ast.walk(g)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BAD_CALLS and id(node) not in guard_nodes:
            return "S4_calls", node.func.id
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef)) or is_main_guard(node):
            continue
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
            bad = [c for c in ast.walk(node.value) if isinstance(c, ast.Call) and not (isinstance(c.func, ast.Name) and c.func.id in SAFE_VALUE_CALLS)]
            if not bad:
                continue
        return "S5_module_level", type(node).__name__
    if LICENSE_BAD.search(src):
        return "S6_license_text", LICENSE_BAD.search(src).group(0)
    try:
        dec = select_entry_structural(src)
    except EntryPointError as exc:
        return "S7_entry", exc.kind
    except Exception as exc:                                                 # noqa: BLE001
        return "S7_entry", type(exc).__name__
    has_if = any(isinstance(x, ast.If) for x in ast.walk(tree))
    has_loop = any(isinstance(x, (ast.For, ast.While)) for x in ast.walk(tree))
    names = {x.name for x in ast.walk(tree) if isinstance(x, ast.FunctionDef)}
    calls = {x.func.id for x in ast.walk(tree) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)}
    has_ret = any(isinstance(x, ast.Return) for x in ast.walk(tree))
    if not (has_if and (has_loop or names & calls) and has_ret):
        return "S8_trivial", "no if/loop-or-recursion/return"
    return None, {"entry": dec.name, "arity": dec.arity, "code_lines": n}


def dynamic_check(rec):
    if rec is None or "load_error" in rec:
        return "D1_load_or_entry", (rec or {}).get("load_error", "none")[:100]
    if any(o["status"] == "timeout" for o in rec["B1"]):
        return "D1_timeout", ""
    if rec.get("deterministic") is not True:
        return "D2_nondeterministic", ""
    ok = [o for o in rec["B1"] if o["status"] == "ok"]
    if len(ok) < 6:
        return "D3_mostly_raises", f"{len(ok)}/11 return"
    if len({o["sig"] for o in ok}) < 3:
        return "D4_degenerate", f"{len({o['sig'] for o in ok})} distinct"
    return None, ""


def authors(clone, rel):
    out = subprocess.run(["git", "-C", str(clone), "log", "--follow", "--format=%an", "--", str(rel)], capture_output=True, text=True).stdout.split("\n")
    names = [n for n in out if n]
    uniq = list(dict.fromkeys(reversed(names)))            # oldest first
    return names, uniq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--talg", required=True)
    ap.add_argument("--keon", required=True)
    ap.add_argument("--stage", required=True, help="scratch directory for the oracle staging area")
    a = ap.parse_args()
    clones = {"talg": pathlib.Path(a.talg), "keon": pathlib.Path(a.keon)}
    today = datetime.date.today().isoformat()
    excl, static_ok = [], []
    n_cand = {}
    for key, clone in clones.items():
        commit = subprocess.run(["git", "-C", str(clone), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        REPOS[key]["commit"] = commit
        files = sorted(p.relative_to(clone) for p in clone.rglob("*.py") if ".git" not in p.parts)
        n_cand[key] = len(files)
        for rel in files:
            rule, detail = static_check(rel, (clone / rel).read_bytes())
            if rule:
                excl.append({"repo": key, "path": str(rel), "rule": rule, "detail": str(detail)[:120]})
            else:
                static_ok.append((key, rel, detail))
    print("candidates", n_cand, "static eligible", len(static_ok))
    stage = pathlib.Path(a.stage)
    recs = p4_oracle.run_oracle([clones[k] / r for k, r, _ in static_ok], stage, det=True, jobs=4)
    eligible = []
    for key, rel, info in static_ok:
        rule, detail = dynamic_check(recs[str(clones[key] / rel)])
        if rule:
            excl.append({"repo": key, "path": str(rel), "rule": rule, "detail": detail})
        else:
            eligible.append((key, rel, info))
    by_stratum = {}
    for key, rel, info in eligible:
        by_stratum.setdefault((key, REPOS[key]["stratum"](rel)), []).append((key, rel, info))
    picked = []
    for st in sorted(by_stratum):
        items = sorted(by_stratum[st], key=lambda t: str(t[1]))
        picked += items[:Q]
        for key, rel, _ in items[Q:]:
            excl.append({"repo": key, "path": str(rel), "rule": "SEL_stratum_quota", "detail": f"stratum {st[1]} already has {Q}"})
    hk = lambda t: hashlib.sha256(f"p4-v1|{t[0]}|{t[1]}".encode()).hexdigest()     # noqa: E731
    picked.sort(key=hk)
    for key, rel, _ in picked[CAP:]:
        excl.append({"repo": key, "path": str(rel), "rule": "SEL_global_cap", "detail": f"rank > {CAP} by sha256 order"})
    picked = sorted(picked[:CAP], key=lambda t: (t[0], str(t[1])))
    (OUT / "base").mkdir(parents=True, exist_ok=True)
    rows = []
    for key, rel, info in picked:
        clone = clones[key]
        bid = key + "__" + re.sub(r"[^a-z0-9]+", "_", str(rel.with_suffix("")).lower()).strip("_")
        dst = OUT / "base" / f"{bid}.py"
        dst.write_bytes((clone / rel).read_bytes())
        names, uniq = authors(clone, rel)
        rows.append({"base_id": bid, "repo_url": REPOS[key]["url"], "commit_sha": REPOS[key]["commit"], "repo_path": str(rel),
                     "license": REPOS[key]["license"], "spdx_id": REPOS[key]["spdx"],
                     "authors_git_log_oldest_first": "; ".join(uniq[:12]) + (f"; (+{len(uniq) - 12} more)" if len(uniq) > 12 else ""),
                     "n_commits_touching_file": len(names), "retrieval_date": today, "sha256": sha_file(dst),
                     "entry": info["entry"], "code_lines": info["code_lines"]})
    with open(OUT / "PROVENANCE.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    excl.sort(key=lambda r: (r["repo"], r["path"]))
    with open(OUT / "EXCLUSION_LOG.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["repo", "path", "rule", "detail"])
        w.writeheader()
        w.writerows(excl)
    import collections
    summ = {"date": today, "candidates": n_cand, "static_eligible": len(static_ok), "dynamic_eligible": len(eligible), "selected": len(rows),
            "selected_by_repo": dict(collections.Counter(r["repo_url"] for r in rows)),
            "rejections_by_rule": dict(collections.Counter(r["rule"] for r in excl)),
            "quota": Q, "cap": CAP, "commits": {k: REPOS[k]["commit"] for k in REPOS},
            "oracle_image": p4_oracle.IMAGE}
    (OUT / "selection_summary.json").write_text(json.dumps(summ, indent=1) + "\n")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
