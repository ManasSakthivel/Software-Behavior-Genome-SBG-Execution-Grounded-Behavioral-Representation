#!/usr/bin/env python3
"""Phase 4 variant builder + label assembly for the independent evaluation set (seeded; no SBG score, no baseline score).

Families
  SP   semantics-preserving rewrites SP-1..SP-12      (frozen benchmark/transformations/preserving, imported unchanged)
  SC   semantics-changing mutations SC-1..SC-14        (frozen benchmark/transformations/mutations, imported unchanged)
  S1   matched sets exactly as v10_independent:  EQ = SP_t,s(p)  and  CH = SP_t,s(SC_k(p))  (same t, s, p), k chosen by the
       score-free rotation starting at index(t); a set needs BOTH members.
  NF   NEW non-SP/SC family implemented in this file (labels come from the oracle ONLY; a rewrite may turn out equivalent or changed):
         NF-1 builtin swap      min<->max, any<->all   (library-call substitution)
         NF-2 loop-order flip   for x in it  ->  for x in reversed(list(it))
         NF-3 memoise recursion functools.lru_cache(maxsize=None) on a self-recursive top-level function (mechanism/library change;
                                 raises TypeError on unhashable arguments)
         NF-4 alias elision     list(x) / x.copy() / x[:]  ->  x   (copy removal; in-place mutation can leak to the caller)
       NF pairs are NOT matched; they form the separate stratum S2.
Labels (dynamic oracle, p4_oracle.py, Podman only)
  EQUIVALENT  iff outputs, exceptions, return values, post-call arguments and stdout are identical on ALL B1 and B2 inputs
  CHANGED     iff they differ on >= 1 B1 input (B1 = the inputs the frozen harness traces)
  EXCLUDED    equal on B1 but different on B2 (label ambiguous) -> logged, not in the dataset.
Equivalence holds on the declared inputs only.

    PYTHONHASHSEED=0 python3.13 experiments/readiness/p4_build_variants.py --stage <scratch dir>
"""
from __future__ import annotations

import argparse
import ast
import collections
import copy
import csv
import datetime
import hashlib
import json
import pathlib
import platform
import subprocess
import sys
import tempfile
import time

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "experiments" / "readiness"))
from benchmark.scripts.generate_v8_dataset import SC_TYPES, SP_TYPES, check_candidate       # noqa: E402
from benchmark.transformations.mutations.mutator import apply_mutation                      # noqa: E402
from benchmark.transformations.preserving.transformer import apply_transformation           # noqa: E402
import p4_oracle                                                                            # noqa: E402

IND = REPO / "benchmark" / "independent"
SEED = 0
NF_TYPES = ["NF-1", "NF-2", "NF-3", "NF-4"]
NF_SITES = [0, 1]                       # site indices tried per (program, NF type)
MAX_CH_TRIES = 3
SCAFFOLD = ("test_", "demo", "main", "benchmark")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# --------------------------------------------------------------------------------------------------------------------
# NF family
# --------------------------------------------------------------------------------------------------------------------
def _functional_roots(tree):
    out = []
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and not n.name.startswith(SCAFFOLD):
            out.append(n)
        elif isinstance(n, ast.ClassDef):
            out += [m for m in n.body if isinstance(m, ast.FunctionDef) and not m.name.startswith(SCAFFOLD)]
    return out


class _NF(ast.NodeTransformer):
    SWAP = {"min": "max", "max": "min", "any": "all", "all": "any"}

    def __init__(self, kind, site):
        self.kind, self.site, self.n, self.done = kind, site, 0, False

    def _hit(self):
        h = (self.n == self.site)
        self.n += 1
        if h:
            self.done = True
        return h

    def visit_Call(self, node):
        self.generic_visit(node)
        if self.kind == "NF-1" and isinstance(node.func, ast.Name) and node.func.id in self.SWAP and not self.done and self._hit():
            node.func = ast.copy_location(ast.Name(id=self.SWAP[node.func.id], ctx=ast.Load()), node.func)
        elif self.kind == "NF-4" and not self.done:
            tgt = None
            if isinstance(node.func, ast.Name) and node.func.id == "list" and len(node.args) == 1 and isinstance(node.args[0], ast.Name) and not node.keywords:
                tgt = node.args[0]
            elif isinstance(node.func, ast.Attribute) and node.func.attr == "copy" and not node.args and isinstance(node.func.value, ast.Name):
                tgt = node.func.value
            if tgt is not None and self._hit():
                return ast.copy_location(ast.Name(id=tgt.id, ctx=ast.Load()), node)
        return node

    def visit_Subscript(self, node):
        self.generic_visit(node)
        if (self.kind == "NF-4" and not self.done and isinstance(node.ctx, ast.Load) and isinstance(node.value, ast.Name)
                and isinstance(node.slice, ast.Slice) and node.slice.lower is None and node.slice.upper is None and node.slice.step is None
                and self._hit()):
            return ast.copy_location(ast.Name(id=node.value.id, ctx=ast.Load()), node)
        return node

    def visit_For(self, node):
        self.generic_visit(node)
        if self.kind == "NF-2" and not self.done:
            it = node.iter
            if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "reversed":
                return node
            if self._hit():
                node.iter = ast.copy_location(ast.Call(func=ast.Name(id="reversed", ctx=ast.Load()),
                                                       args=[ast.Call(func=ast.Name(id="list", ctx=ast.Load()), args=[it], keywords=[])],
                                                       keywords=[]), it)
        return node


def apply_nf(src: str, kind: str, site: int):
    """Return the rewritten source, or None when the site does not exist."""
    tree = ast.parse(src)
    if kind == "NF-3":
        rec = [f for f in tree.body if isinstance(f, ast.FunctionDef) and not f.name.startswith(SCAFFOLD) and not f.decorator_list
               and any(isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == f.name for c in ast.walk(f))]
        if site >= len(rec):
            return None
        rec[site].decorator_list = [ast.Call(func=ast.Attribute(value=ast.Name(id="functools", ctx=ast.Load()), attr="lru_cache", ctx=ast.Load()),
                                             args=[], keywords=[ast.keyword(arg="maxsize", value=ast.Constant(value=None))])]
        pos = 0
        for i, n in enumerate(tree.body):
            if (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)) or \
               (isinstance(n, ast.ImportFrom) and n.module == "__future__"):
                pos = i + 1
        tree.body.insert(pos, ast.Import(names=[ast.alias(name="functools")]))
    else:
        t = _NF(kind, site)
        for root in _functional_roots(tree):
            t.visit(root)
        if not t.done:
            return None
    ast.fix_missing_locations(tree)
    return ast.unparse(tree) + "\n"


# --------------------------------------------------------------------------------------------------------------------
def compose(base_path: pathlib.Path, sc: str, sp: str, seed: int, tmp: pathlib.Path):
    """SP_t,s(SC_k(p)) -- same logic as benchmark/scripts/generate_v9_composed.compose (copied)."""
    mutated, _ = apply_mutation(str(base_path), sc, seed=seed, site=0)
    if mutated == base_path.read_text():
        return None
    mp = tmp / base_path.name
    mp.write_text(mutated)
    kw = {"max_names": 1} if sp in ("SP-1", "SP-2") else {}
    out, _ = apply_transformation(str(mp), sp, seed=seed, **kw)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    a = ap.parse_args()
    stage = pathlib.Path(a.stage)
    t0 = time.time()
    run_log, rejections = [], []
    prov = list(csv.DictReader(open(IND / "PROVENANCE.csv")))
    bases = {r["base_id"]: IND / "base" / f"{r['base_id']}.py" for r in prov}
    work = stage / "cand"
    work.mkdir(parents=True, exist_ok=True)

    def rej(**kw):
        rejections.append(kw)

    def oracle(paths, name):
        res = p4_oracle.run_oracle(paths, stage / f"orc_{name}", det=False, jobs=4, log=run_log)
        run_log[-1]["name"] = name
        return res

    # ---- pass 1: base, SC mutants, EQ candidates, NF candidates --------------------------------------------------------
    ob_all = oracle(list(bases.values()), "base")
    ob, live = {}, {}
    for bid, p in bases.items():
        r = ob_all[str(p)]
        if p4_oracle.usable(r):
            ob[bid], live[bid] = r, p
        else:
            rej(program=bid, family="-", type="-", seed=SEED, stage="base_oracle", reason=r.get("load_error", "timeout"))
    cands = {}                                          # key -> (path, meta)
    for bid, p in live.items():
        bsrc = p.read_text()
        for sc in SC_TYPES:
            try:
                msrc, _ = apply_mutation(str(p), sc, seed=SEED, site=0)
            except Exception as exc:                                                  # noqa: BLE001
                rej(program=bid, family="SC", type=sc, seed=SEED, stage="mutant_generate", reason=type(exc).__name__); continue
            if msrc == bsrc:
                rej(program=bid, family="SC", type=sc, seed=SEED, stage="mutant_generate", reason="no applicable site"); continue
            q = work / f"{bid}__mut_{sc}.py"; q.write_text(msrc); cands[("mut", bid, sc)] = q
        for sp in SP_TYPES:
            try:
                kw = {"max_names": 1} if sp in ("SP-1", "SP-2") else {}
                esrc, _ = apply_transformation(str(p), sp, seed=SEED, **kw)
            except Exception as exc:                                                  # noqa: BLE001
                rej(program=bid, family="SP", type=sp, seed=SEED, stage="eq_generate", reason=type(exc).__name__); continue
            ok, why = check_candidate(bsrc, esrc, "EQUIVALENT")
            if not ok:
                rej(program=bid, family="SP", type=sp, seed=SEED, stage="eq_check", reason=why); continue
            q = work / f"{bid}__eq_{sp}.py"; q.write_text(esrc); cands[("eq", bid, sp)] = q
        for nf in NF_TYPES:
            for site in NF_SITES:
                try:
                    nsrc = apply_nf(bsrc, nf, site)
                except Exception as exc:                                              # noqa: BLE001
                    rej(program=bid, family="NF", type=nf, seed=site, stage="nf_generate", reason=type(exc).__name__); continue
                if nsrc is None:
                    rej(program=bid, family="NF", type=nf, seed=site, stage="nf_generate", reason="no such site"); continue
                if ast.unparse(ast.parse(nsrc)) == ast.unparse(ast.parse(bsrc)):
                    rej(program=bid, family="NF", type=nf, seed=site, stage="nf_check", reason="no_op"); continue
                q = work / f"{bid}__nf_{nf}_{site}.py"; q.write_text(nsrc); cands[("nf", bid, (nf, site))] = q
    r1 = oracle(list(cands.values()), "pass1")
    rec1 = {k: r1[str(p)] for k, p in cands.items()}

    def same_iface(r, b):
        return r.get("interface") == b.get("interface") and len(r["B1"]) == len(b["B1"]) and len(r["B2"]) == len(b["B2"])

    # ---- NF pairs (stratum S2) --------------------------------------------------------------------------------------------
    chosen = {"S1": [], "S2": []}                # list of dicts: pair meta + path
    for (kind, bid, key), q in cands.items():
        if kind != "nf":
            continue
        r, b = rec1[(kind, bid, key)], ob[bid]
        nf, site = key
        if not p4_oracle.usable(r):
            rej(program=bid, family="NF", type=nf, seed=site, stage="nf_oracle", reason=r.get("load_error", "timeout")); continue
        if not same_iface(r, b):
            rej(program=bid, family="NF", type=nf, seed=site, stage="nf_entry_mismatch", reason="entry interface differs from base"); continue
        cmp_ = p4_oracle.compare(b, r)
        if cmp_["b1_equal"] and not cmp_["b2_equal"]:
            rej(program=bid, family="NF", type=nf, seed=site, stage="nf_label_ambiguous", reason="equal on B1, differs on B2"); continue
        label = "EQUIVALENT" if cmp_["b1_equal"] else "CHANGED"
        chosen["S2"].append({"base_id": bid, "path": q, "type": nf, "seed": site, "label": label, "cmp": cmp_, "rec": r, "id": f"{bid}__{nf.lower().replace('-', '')}_site{site}"})

    # ---- S1 matched sets ---------------------------------------------------------------------------------------------------------
    pending = []                                # (bid, sp, j, [(sc, mutant_rec, ch_src, path)])
    ch_cands = {}
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        for bid, p in live.items():
            bsrc, b = p.read_text(), ob[bid]
            for j, sp in enumerate(SP_TYPES):
                ek = ("eq", bid, sp)
                if ek not in cands:
                    continue
                e = rec1[ek]
                if not p4_oracle.usable(e):
                    rej(program=bid, family="SP", type=sp, seed=SEED, stage="eq_oracle", reason=e.get("load_error", "timeout")); continue
                if not same_iface(e, b):
                    rej(program=bid, family="SP", type=sp, seed=SEED, stage="eq_entry_mismatch", reason="entry interface differs from base"); continue
                ce = p4_oracle.compare(b, e)
                if not (ce["b1_equal"] and ce["b2_equal"]):
                    rej(program=bid, family="SP", type=sp, seed=SEED, stage="eq_oracle", reason="output differs from base on declared inputs (rewrite not behaviour-preserving, or unsupported)"); continue
                tried = []
                for k in range(len(SC_TYPES)):
                    sc = SC_TYPES[(j + k) % len(SC_TYPES)]
                    mk = ("mut", bid, sc)
                    if mk not in cands:
                        continue
                    m = rec1[ek if False else mk] if mk in rec1 else None
                    if m is None or not p4_oracle.usable(m) or not same_iface(m, b) or not p4_oracle.compare(b, m)["b1_diff_inputs"]:
                        continue
                    try:
                        csrc = compose(p, sc, sp, SEED, tmp)
                    except Exception:                                                  # noqa: BLE001
                        continue
                    if csrc is None or not check_candidate(bsrc, csrc, "CHANGED")[0]:
                        continue
                    q = work / f"{bid}__ch_{sc}_{sp}.py"; q.write_text(csrc)
                    tried.append((sc, q))
                    if len(tried) == MAX_CH_TRIES:
                        break
                pending.append((bid, sp, j, tried))
                for sc, q in tried:
                    ch_cands[q] = None
    r2 = oracle(list(ch_cands), "pass2_ch") if ch_cands else {}
    for bid, sp, j, tried in pending:
        b, e, ek = ob[bid], None, ("eq", bid, sp)
        got = None
        for sc, q in tried:
            c, m = r2[str(q)], rec1[("mut", bid, sc)]
            if not p4_oracle.usable(c) or not same_iface(c, b):
                continue
            cc = p4_oracle.compare(m, c)
            if cc["b1_equal"] and cc["b2_equal"]:
                got = (sc, q, c)
                break
        if got is None:
            rej(program=bid, family="SP+SC", type=sp, seed=SEED, stage="ch_none", reason=f"no oracle-validated composed CHANGED among {len(tried)} tried"); continue
        sc, q, c = got
        sid = f"{bid}__{sp.lower().replace('-', '')}_s{SEED}"
        cid = f"{bid}__{sc.lower().replace('-', '')}+{sp.lower().replace('-', '')}_s{SEED}"
        chosen["S1"].append({"base_id": bid, "path": cands[ek], "type": sp, "seed": SEED, "label": "EQUIVALENT", "cmp": p4_oracle.compare(b, rec1[ek]),
                             "rec": rec1[ek], "id": sid, "matched": f"ind__{cid}"})
        chosen["S1"].append({"base_id": bid, "path": q, "type": f"{sc}+{sp}", "sc": sc, "sp": sp, "seed": SEED, "label": "CHANGED", "cmp": p4_oracle.compare(b, c),
                             "rec": c, "id": cid, "matched": f"ind__{sid}"})

    # ---- write dataset ---------------------------------------------------------------------------------------------------------
    vroot = IND / "variants"
    for d in ("s1_matched", "s2_nf"):
        (vroot / d).mkdir(parents=True, exist_ok=True)
    pairs, labels, orecs = [], [], []
    for stratum, dname in (("S1", "s1_matched"), ("S2", "s2_nf")):
        for it in sorted(chosen[stratum], key=lambda x: x["id"]):
            vp = vroot / dname / f"{it['id']}.py"
            vp.write_bytes(it["path"].read_bytes())
            b = ob[it["base_id"]]
            pid = f"ind__{it['id']}"
            rel = lambda p: str(pathlib.Path(p).relative_to(REPO))                    # noqa: E731
            common = {"base_id": it["base_id"], "base_path": rel(bases[it["base_id"]]), "split": "test", "seed": it["seed"], "gt_tier": "GT-T3",
                      "hard_negative": False, "benchmark_version": "independent_p4", "label_validation": "dynamic_oracle", "stratum": stratum}
            pr = {"pair_id": pid, "variant_id": it["id"], "variant_path": rel(vp), "transformation_type": it["type"], "semantic_relation": it["label"],
                  "expected_label": it["label"], "confidence": 0.99, **common}
            if stratum == "S1":
                pr["matched_pair_id"] = it["matched"]
                if it["label"] == "CHANGED":
                    pr["sc_type"], pr["sp_type"] = it["sc"], it["sp"]
            else:
                pr["matched_pair_id"] = None
                pr["nf_type"] = it["type"]
            pairs.append(pr)
            c = it["cmp"]
            labels.append({"pair_id": pid, "base_id": it["base_id"], "stratum": stratum, "transformation_type": it["type"], "label": it["label"],
                           "b1_input_count": c["n_b1"], "b1_diff_input_indices": c["b1_diff_inputs"], "b2_input_count": c["n_b2"],
                           "b2_diff_input_indices": c["b2_diff_inputs"], "n_b1_inputs_differing": len(c["b1_diff_inputs"]),
                           "base_sha256": sha(bases[it["base_id"]].read_bytes()), "variant_sha256": sha(vp.read_bytes()),
                           "equivalence_scope": "holds on the declared inputs B1+B2 only (no proof of equivalence)",
                           "label_rule": "EQUIVALENT iff identical (return, exception, post-call args, stdout) on all B1 and B2 inputs; CHANGED iff differs on >=1 B1 input"})
            orecs.append({"pair_id": pid, "variant": {k: v for k, v in it["rec"].items() if k != "path"}})
    (IND / "pairs.jsonl").write_text("".join(json.dumps(p) + "\n" for p in pairs))
    (IND / "labels.jsonl").write_text("".join(json.dumps(p) + "\n" for p in labels))
    odir = IND / "oracle"
    odir.mkdir(exist_ok=True)
    (odir / "oracle_records.jsonl").write_text("".join(json.dumps({"base_id": k, "record": {x: y for x, y in v.items() if x != "path"}}) + "\n" for k, v in sorted(ob.items()))
                                               + "".join(json.dumps(o) + "\n" for o in orecs))
    with open(IND / "BUILD_REJECTIONS.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["program", "family", "type", "seed", "stage", "reason"])
        w.writeheader()
        w.writerows(sorted(rejections, key=lambda r: (r["program"], r["family"], r["type"], str(r["seed"]), r["stage"])))
    cnt = collections.Counter((l["stratum"], l["label"]) for l in labels)
    image_id = subprocess.run(["podman", "image", "inspect", p4_oracle.IMAGE, "--format", "{{.Id}}"], capture_output=True, text=True).stdout.strip()
    py_in_image = subprocess.run(["podman", "run", "--rm", "--network", "none", p4_oracle.IMAGE, "python", "-V"], capture_output=True, text=True).stdout.strip()
    (odir / "oracle_run_log.json").write_text(json.dumps({
        "date": datetime.date.today().isoformat(), "builder_python": platform.python_version(), "oracle_image": p4_oracle.IMAGE, "oracle_image_id": image_id,
        "oracle_image_python": py_in_image, "limits": {"per_call_s": p4_oracle.PER_CALL_S, "per_file_s": p4_oracle.PER_FILE_S, "memory": "3g", "network": "none",
                                                      "root_fs": "read-only", "rlimit_as": "2GiB", "pids": 512, "cap_drop": "all"},
        "batches": run_log, "n_programs_with_live_base": len(live), "n_programs_base_unusable": len(bases) - len(live),
        "label_counts": {f"{k[0]}:{k[1]}": v for k, v in sorted(cnt.items())}, "elapsed_s": round(time.time() - t0, 1)}, indent=1) + "\n")
    print(dict(cnt), "pairs", len(pairs), "programs", len({p["base_id"] for p in pairs}), "rejections", len(rejections))


if __name__ == "__main__":
    main()
