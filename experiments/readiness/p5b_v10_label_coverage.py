#!/usr/bin/env python3
"""P5b: V10 label coverage.  Which functions does the V10 output oracle exercise, and do the
base->variant differences sit inside or outside them?

Usage (stdlib only; run under the Mac pyenv python 3.13.5 with PYTHONHASHSEED=0):
    PYTHONHASHSEED=0 python3.13 experiments/readiness/p5b_v10_label_coverage.py --root <scratch git-archive copy> \
        --out artifacts/readiness/P5B_V10_LABEL_COVERAGE.json

Read-only on the frozen dataset and on the frozen entry-selection code (imported from --root).  Changes no label.

Method
  public functions : module-level functions and methods of module-level classes whose name does not start with "_" (AST).
  exercised set    : entry chosen by experiments.final.entry_policy.select_entry_structural (the selection the V10 generator's
                     oracle uses), run on that decision's own synthesised inputs exactly as the generator's oracle loop does
                     (deepcopy, 2 s alarm, stdout captured), with sys.setprofile recording every call event whose code object
                     belongs to the program file.  Each code object is attributed to its enclosing module-level unit
                     (function or Class.method; nested functions/lambdas fold into the enclosing unit).
  differing units  : base vs variant, unit-level ast.dump comparison.  Units are paired by name, then by name-free
                     structural_id, then by best dump similarity >= 0.5.  Unpaired units are 'removed'/'added'.  Module-level
                     non-function residue (constants, imports, class headers) is compared separately.
  exercised test   : a unit difference is 'exercised' if the base-side unit is in the base trace or the variant-side unit is in
                     the variant trace (each program traced under its own selected entry).
  pair classes     : INSIDE        >=1 differing unit is exercised
                     OUTSIDE_ALL   >=1 differing unit and none exercised
                     NO_UNIT_DIFF  no unit differs (module-level residue or formatting only)
                     UNCLASSIFIED  entry selection / trace failed on either side
                     'any_outside' = pairs with >=1 differing unit that is not exercised (superset of OUTSIDE_ALL).
  For CHANGED pairs a second, mutation-localised diff compares the CHANGED variant to its matched EQUIVALENT variant
  (same SP rewrite, so the difference isolates the SC mutation).
  A line-level view (sc_line_level) checks, for CHANGED pairs, whether the statements on lines that differ from the matched EQUIVALENT
  variant were executed (sys.settrace line events) in the CHANGED variant's own trace.
Limits: static diff and a dynamic trace under the protocol inputs only; module-level (import-time) code is not traced.
"""
from __future__ import annotations

import argparse
import ast
import collections
import contextlib
import copy
import difflib
import importlib.util
import io
import json
import pathlib
import platform
import re
import signal
import sys


def build_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    return ap.parse_args()


A = build_args()
ROOT = pathlib.Path(A.root).resolve()
sys.path.insert(0, str(ROOT))
from experiments.final.entry_policy import select_entry_structural, structural_id, EntryPointError  # noqa: E402

V10 = ROOT / "benchmark" / "datasets" / "v10_independent"


class _Timeout(Exception):
    pass


def _alarm(*_):
    raise _Timeout()


def units_of(src):
    """({unit_name: FunctionDef}, residue_dump_list, public_names)."""
    tree = ast.parse(src)
    units, residue, public = {}, [], []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            units[n.name] = n
            if not n.name.startswith("_"):
                public.append(n.name)
        elif isinstance(n, ast.ClassDef):
            hdr = copy.deepcopy(n)
            body = []
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    q = f"{n.name}.{m.name}"
                    units[q] = m
                    if not m.name.startswith("_") and not n.name.startswith("_"):
                        public.append(q)
                else:
                    body.append(m)
            hdr.body = body or [ast.Pass()]
            residue.append(ast.dump(hdr, annotate_fields=False))
        else:
            residue.append(ast.dump(n, annotate_fields=False))
    return units, residue, public


def trace_program(path):
    """Entry decision + set of exercised unit names under the generator oracle's loop."""
    src = pathlib.Path(path).read_text()
    try:
        dec = select_entry_structural(src)
    except EntryPointError as exc:
        return {"ok": False, "reason": f"entry:{type(exc).__name__}"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "reason": f"entry:{type(exc).__name__}"}
    try:
        re.purge()
        spec = importlib.util.spec_from_file_location("_p5b_mod", str(path))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        fn = getattr(mod, dec.name)
    except BaseException as exc:  # noqa: BLE001
        return {"ok": False, "reason": f"load:{type(exc).__name__}"}
    fname = str(path)
    seen, lines = set(), set()

    def local(frame, event, arg):
        if event == "line":
            lines.add(frame.f_lineno)
        return local

    def prof(frame, event, arg):
        # sys.settrace global hook: one 'call' event per frame; record the unit and the executed lines of program-file frames
        if frame.f_code.co_filename == fname:
            seen.add(frame.f_code.co_qualname)
            lines.add(frame.f_lineno)
            return local
        return None

    n_exc = n_to = 0
    old = signal.signal(signal.SIGALRM, _alarm)
    try:
        for inp in dec.inputs:
            args = copy.deepcopy(inp)
            buf = io.StringIO()
            signal.setitimer(signal.ITIMER_REAL, 2.0)
            sys.settrace(prof)
            try:
                with contextlib.redirect_stdout(buf):
                    fn() if args is None or args == [None] else (fn(*args) if isinstance(args, tuple) else fn(args))
            except _Timeout:
                n_to += 1
            except BaseException:  # noqa: BLE001
                n_exc += 1
            finally:
                sys.settrace(None)
                signal.setitimer(signal.ITIMER_REAL, 0)
    finally:
        signal.signal(signal.SIGALRM, old)
    units = set()
    for q in seen:
        units.add(q.split(".<locals>")[0])
    return {"ok": True, "entry": dec.name, "n_inputs": len(dec.inputs), "n_inputs_raising": n_exc, "n_inputs_timeout": n_to,
            "exercised_units": sorted(units), "_lines": lines}


def pair_units(bu, vu):
    """List of (base_name|None, variant_name|None) pairs covering all units."""
    pairs, bl, vl = [], set(bu), set(vu)
    for n in sorted(bl & vl):
        pairs.append((n, n))
    bl -= set(vu)
    vl -= set(bu)
    names = set(bu) | set(vu)
    sid_b, sid_v = collections.defaultdict(list), collections.defaultdict(list)
    for n in sorted(bl):
        sid_b[structural_id(bu[n], names)].append(n)
    for n in sorted(vl):
        sid_v[structural_id(vu[n], names)].append(n)
    for k in sid_b:
        while sid_b[k] and sid_v.get(k):
            b, v = sid_b[k].pop(0), sid_v[k].pop(0)
            pairs.append((b, v))
            bl.discard(b)
            vl.discard(v)
    cand = []
    for b in bl:
        db = ast.dump(bu[b], annotate_fields=False)
        for v in vl:
            r = difflib.SequenceMatcher(None, db, ast.dump(vu[v], annotate_fields=False), autojunk=False).quick_ratio()
            if r >= 0.5:
                r = difflib.SequenceMatcher(None, db, ast.dump(vu[v], annotate_fields=False), autojunk=False).ratio()
                if r >= 0.5:
                    cand.append((r, b, v))
    for r, b, v in sorted(cand, reverse=True):
        if b in bl and v in vl:
            pairs.append((b, v))
            bl.discard(b)
            vl.discard(v)
    pairs += [(b, None) for b in sorted(bl)] + [(None, v) for v in sorted(vl)]
    return pairs


def diff_units(bsrc, vsrc):
    bu, br, _ = units_of(bsrc)
    vu, vr, _ = units_of(vsrc)
    out = []
    for b, v in pair_units(bu, vu):
        if b is None or v is None:
            out.append({"base": b, "variant": v, "kind": "added" if b is None else "removed"})
        elif ast.dump(bu[b]) != ast.dump(vu[v]):
            out.append({"base": b, "variant": v, "kind": "modified" if b == v else "renamed+modified"})
    return out, br != vr


def classify(diffs, tb, tv):
    if not tb["ok"] or not tv["ok"]:
        return "UNCLASSIFIED", [], []
    eb, ev = set(tb["exercised_units"]), set(tv["exercised_units"])
    flags = []
    for d in diffs:
        ex = (d["base"] in eb if d["base"] else False) or (d["variant"] in ev if d["variant"] else False)
        flags.append(ex)
    if not diffs:
        return "NO_UNIT_DIFF", flags, []
    outside = [d for d, f in zip(diffs, flags) if not f]
    return ("INSIDE" if any(flags) else "OUTSIDE_ALL"), flags, outside


def stmt_spans(src):
    """(first_line, last_line, kind) per statement; compound statements and function definitions span their header only.
    kind is 'import' for statements at module or class-body level (evaluated at import, which is not traced), else 'run'."""
    out = []

    def visit(n, in_func, at_module):
        for c in ast.iter_child_nodes(n):
            if isinstance(c, ast.stmt):
                body = getattr(c, "body", None)
                hdr_end = (body[0].lineno - 1) if (body and isinstance(body, list) and hasattr(body[0], "lineno")) else c.end_lineno
                kind = "import" if at_module else "run"
                if True:
                    out.append((c.lineno, max(c.lineno, min(hdr_end, c.end_lineno)), kind))
                visit(c, in_func or isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)),
                      at_module and isinstance(c, ast.ClassDef))
            else:
                visit(c, in_func, at_module)

    visit(ast.parse(src), False, True)
    return out


def line_level(eq_rel, ch_rel):
    """Mutation-localised, line level: lines of the CHANGED variant that differ from its matched EQUIVALENT variant
    (difflib on file lines) and whether the enclosing statement's line was executed in the CHANGED variant's trace."""
    a = (ROOT / eq_rel).read_text().splitlines()
    b = (ROOT / ch_rel).read_text().splitlines()
    t = T(ch_rel)
    if not t["ok"]:
        return {"status": "UNCLASSIFIED"}
    spans = stmt_spans("\n".join(b) + "\n")
    changed, deleted_only = set(), 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            changed.update(range(j1 + 1, j2 + 1))
        elif tag == "delete":
            deleted_only += 1
            changed.add(min(j1 + 1, len(b)))      # anchor deletion at the following line
    stm = set()
    for ln in changed:
        cover = [sp for sp in spans if sp[0] <= ln <= sp[1]]
        if cover:
            sp = min(cover, key=lambda x: x[1] - x[0])
            stm.add(sp)
    imp = [sp for sp in stm if sp[2] == "import"]
    stm_run = [sp for sp in stm if sp[2] == "run"]
    ex = [sp for sp in stm_run if any(l in t["_lines"] for l in range(sp[0], sp[1] + 1))]
    status = "NO_STMT" if not stm else ("EXECUTED" if ex else ("IMPORT_TIME_ONLY" if not stm_run else "NOT_EXECUTED"))
    return {"status": status, "n_import_time_stmts": len(imp), "n_changed_stmts": len(stm_run),
            "n_changed_stmts_executed": len(ex), "n_delete_hunks": deleted_only}


def main():
    global T
    pairs = [json.loads(line) for line in (V10 / "pairs_test.jsonl").read_text().splitlines() if line.strip()]
    by_id = {p["pair_id"]: p for p in pairs}
    tcache = {}

    def T(rel):
        if rel not in tcache:
            tcache[rel] = trace_program(ROOT / rel)
        return tcache[rel]

    progs = {}
    for p in pairs:
        progs.setdefault(p["base_id"], p["base_path"])
    prog_rows = {}
    for b, rel in sorted(progs.items()):
        src = (ROOT / rel).read_text()
        units, _, public = units_of(src)
        t = T(rel)
        ex = set(t.get("exercised_units", []))
        sp_ = [x for x in stmt_spans(src) if x[2] == "run"]
        n_ex = sum(1 for x in sp_ if any(l in t.get("_lines", ()) for l in range(x[0], x[1] + 1)))
        prog_rows[b] = {"n_stmts_in_bodies": len(sp_), "n_stmts_executed_base": n_ex, "n_units_all": len(units), "public_functions": public, "n_public": len(public),
                        "entry": t.get("entry"), "trace_ok": t["ok"], "trace_reason": t.get("reason"),
                        "exercised_units": sorted(ex), "n_exercised_all": len(ex & set(units)),
                        "exercised_public": sorted(ex & set(public)), "n_exercised_public": len(ex & set(public)),
                        "unexercised_public": sorted(set(public) - ex),
                        "n_inputs_raising": t.get("n_inputs_raising"), "n_inputs_timeout": t.get("n_inputs_timeout")}
    rows = []
    for p in pairs:
        bsrc = (ROOT / p["base_path"]).read_text()
        vsrc = (ROOT / p["variant_path"]).read_text()
        diffs, resid = diff_units(bsrc, vsrc)
        tb, tv = T(p["base_path"]), T(p["variant_path"])
        cls, flags, outside = classify(diffs, tb, tv)
        row = {"pair_id": p["pair_id"], "base_id": p["base_id"], "relation": p["semantic_relation"],
               "transformation_type": p["transformation_type"], "class": cls, "module_residue_differs": resid,
               "n_diff_units": len(diffs), "n_diff_units_outside": len(outside),
               "diff_units": [{**d, "exercised": f} for d, f in zip(diffs, flags)] if flags else diffs,
               "variant_entry": tv.get("entry"), "base_entry": tb.get("entry"),
               "entry_differs": tb.get("entry") != tv.get("entry"), "any_outside": bool(outside)}
        if p["semantic_relation"] == "CHANGED":
            eqp = by_id[p["matched_pair_id"]]
            d2, resid2 = diff_units((ROOT / eqp["variant_path"]).read_text(), vsrc)
            c2, f2, o2 = classify(d2, T(eqp["variant_path"]), tv)
            row["sc_localised"] = {"class": c2, "module_residue_differs": resid2, "n_diff_units": len(d2),
                                   "n_diff_units_outside": len(o2), "any_outside": bool(o2),
                                   "diff_units": [{**d, "exercised": f} for d, f in zip(d2, f2)] if f2 else d2}
            row["sc_line_level"] = line_level(eqp["variant_path"], p["variant_path"])
        rows.append(row)

    def tally(rs, key=lambda r: r["class"]):
        c = collections.Counter(key(r) for r in rs)
        return {k: c.get(k, 0) for k in ("INSIDE", "OUTSIDE_ALL", "NO_UNIT_DIFF", "UNCLASSIFIED")}

    per_prog = {}
    for b in sorted(prog_rows):
        rs = [r for r in rows if r["base_id"] == b]
        ch = [r for r in rs if r["relation"] == "CHANGED"]
        eq = [r for r in rs if r["relation"] == "EQUIVALENT"]
        per_prog[b] = {
            "n_public": prog_rows[b]["n_public"], "n_exercised_public": prog_rows[b]["n_exercised_public"],
            "n_units_all": prog_rows[b]["n_units_all"], "n_exercised_all": prog_rows[b]["n_exercised_all"],
            "n_pairs": len(rs), "n_changed": len(ch), "n_equivalent": len(eq),
            "outside_all": {"CHANGED": sum(r["class"] == "OUTSIDE_ALL" for r in ch), "EQUIVALENT": sum(r["class"] == "OUTSIDE_ALL" for r in eq)},
            "any_outside": {"CHANGED": sum(r["any_outside"] for r in ch), "EQUIVALENT": sum(r["any_outside"] for r in eq)},
            "sc_localised_outside_all": sum(r["sc_localised"]["class"] == "OUTSIDE_ALL" for r in ch),
            "sc_localised_any_outside": sum(r["sc_localised"]["any_outside"] for r in ch)}
    ch = [r for r in rows if r["relation"] == "CHANGED"]
    eq = [r for r in rows if r["relation"] == "EQUIVALENT"]
    tot = {
        "n_programs": len(prog_rows), "n_pairs": len(rows), "n_changed": len(ch), "n_equivalent": len(eq),
        "n_programs_trace_ok": sum(v["trace_ok"] for v in prog_rows.values()),
        "n_public_total": sum(v["n_public"] for v in prog_rows.values()),
        "n_exercised_public_total": sum(v["n_exercised_public"] for v in prog_rows.values()),
        "n_stmts_in_bodies_total": sum(v["n_stmts_in_bodies"] for v in prog_rows.values()),
        "n_stmts_executed_base_total": sum(v["n_stmts_executed_base"] for v in prog_rows.values()),
        "n_units_all_total": sum(v["n_units_all"] for v in prog_rows.values()),
        "n_exercised_all_total": sum(v["n_exercised_all"] for v in prog_rows.values()),
        "n_programs_with_unexercised_public": sum(1 for v in prog_rows.values() if v["unexercised_public"]),
        "class_counts_CHANGED": tally(ch), "class_counts_EQUIVALENT": tally(eq),
        "any_outside_CHANGED": sum(r["any_outside"] for r in ch), "any_outside_EQUIVALENT": sum(r["any_outside"] for r in eq),
        "programs_with_outside_all_CHANGED": len({r["base_id"] for r in ch if r["class"] == "OUTSIDE_ALL"}),
        "programs_with_outside_all_EQUIVALENT": len({r["base_id"] for r in eq if r["class"] == "OUTSIDE_ALL"}),
        "programs_with_any_outside_CHANGED": len({r["base_id"] for r in ch if r["any_outside"]}),
        "programs_with_any_outside_EQUIVALENT": len({r["base_id"] for r in eq if r["any_outside"]}),
        "sc_localised_class_counts_CHANGED": tally([r["sc_localised"] for r in ch], key=lambda r: r["class"]),
        "sc_localised_any_outside_CHANGED": sum(r["sc_localised"]["any_outside"] for r in ch),
        "programs_with_sc_localised_any_outside": len({r["base_id"] for r in ch if r["sc_localised"]["any_outside"]}),
        "sc_line_level_CHANGED": dict(collections.Counter(r["sc_line_level"]["status"] for r in ch)),
        "programs_with_sc_line_level_NOT_EXECUTED": len({r["base_id"] for r in ch if r["sc_line_level"]["status"] == "NOT_EXECUTED"}),
        "n_pairs_module_residue_differs_CHANGED": sum(r["module_residue_differs"] for r in ch),
        "n_pairs_module_residue_differs_EQUIVALENT": sum(r["module_residue_differs"] for r in eq),
        "n_pairs_base_variant_entry_differs": sum(r["entry_differs"] for r in rows),
    }
    out = {"artifact": "P5B_V10_LABEL_COVERAGE", "script": "experiments/readiness/p5b_v10_label_coverage.py",
           "interpreter": sys.version, "platform": platform.platform(), "pythonhashseed": __import__("os").environ.get("PYTHONHASHSEED"),
           "entry_selection": "experiments.final.entry_policy.select_entry_structural (as used by benchmark/scripts/generate_v10_independent.py oracle)",
           "totals": tot, "per_program": per_prog, "programs": prog_rows, "pairs": rows,
           "limits": ["static unit-level AST diff; unit pairing for renamed/added/removed functions is heuristic (name, structural_id, dump similarity >= 0.5)",
                      "dynamic trace covers only the entry's runs on the protocol's synthesised inputs; module-level (import-time) code is not traced",
                      "each program (base or variant) is traced under its own selected entry"]}
    outp = pathlib.Path(A.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(tot, indent=1))


if __name__ == "__main__":
    main()
