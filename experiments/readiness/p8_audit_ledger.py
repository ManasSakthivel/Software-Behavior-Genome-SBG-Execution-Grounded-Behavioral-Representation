#!/usr/bin/env python3
"""Phase 8 independent ledger audit. stdlib only; does not import check_claims/build_claims."""
import csv, hashlib, json, math, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRATCH_MODE = False
TOL = 1e-9
MISSING = object()

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def resolve(obj, path):
    cur = obj
    parts = path.split(".")
    i = 0
    while i < len(parts):
        if isinstance(cur, list):
            try:
                cur = cur[int(parts[i])]
            except Exception:
                return MISSING
            i += 1
            continue
        if not isinstance(cur, dict):
            return MISSING
        # keys may contain dots: try longest join first
        for j in range(len(parts), i, -1):
            k = ".".join(parts[i:j])
            if k in cur:
                cur = cur[k]; i = j; break
        else:
            return MISSING
    return cur

def close(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
            return True
        return abs(a - b) <= TOL
    return a == b

def load(rel, cache={}):
    if rel in cache: return cache[rel]
    p = os.path.join(ROOT, rel)
    try:
        with open(p) as f: cache[rel] = json.load(f)
    except Exception as e:
        cache[rel] = None
    return cache[rel]

def check_ref(src, jp, val, ci, cipath, sh, out, tag):
    p = os.path.join(ROOT, src) if src else None
    if not src or not os.path.isfile(p):
        out.append((tag, "SOURCE_MISSING", src)); return
    if sh and sha(p) != sh:
        out.append((tag, "SHA_MISMATCH", f"{src} actual {sha(p)[:12]} ledger {sh[:12]}"))
    if jp is None and src.endswith(".csv") and val is not None:
        txt = open(p).read()
        for form in (repr(val), "%.4f" % val, "%g" % val):
            if form in txt:
                out.append((tag, "CSV_VALUE_PRESENT_HAND_TYPED", f"{val} found in {src} as '{form}'; no script computes it")); break
        else:
            out.append((tag, "CSV_VALUE_ABSENT", f"{val} not found in {src}"))
        return
    if jp is None:
        if val is not None:
            out.append((tag, "NO_JSON_PATH_BUT_VALUE", f"value={val} source={src} (not machine-verifiable)"))
        return
    d = load(src)
    if d is None:
        out.append((tag, "SOURCE_NOT_JSON", src)); return
    v = resolve(d, jp)
    if v is MISSING:
        out.append((tag, "PATH_UNRESOLVED", f"{src}:{jp}")); return
    if not close(v, val):
        out.append((tag, "VALUE_MISMATCH", f"{src}:{jp} artifact={v} ledger={val}"))
    if cipath:
        c = resolve(d, cipath)
        if c is MISSING:
            out.append((tag, "CI_PATH_UNRESOLVED", cipath))
        elif ci is None or len(c) != len(ci) or not all(close(x, y) for x, y in zip(c, ci)):
            out.append((tag, "CI_MISMATCH", f"artifact={c} ledger={ci}"))
    elif ci is not None:
        parent = resolve(d, jp.rsplit(".", 1)[0]) if "." in jp else None
        if isinstance(parent, dict) and "ci_lower" in parent:
            if not (close(parent["ci_lower"], ci[0]) and close(parent["ci_upper"], ci[1])):
                out.append((tag, "CI_MISMATCH", f"sibling ci_lower/upper {parent['ci_lower']},{parent['ci_upper']} ledger {ci}"))
        else:
            out.append((tag, "CI_UNVERIFIABLE", f"ci={ci} has no ci_json_path and no sibling ci_lower/ci_upper"))

def main():
    led = json.load(open(os.path.join(ROOT, "claims.yaml")))
    claims = led["claims"]
    findings = []; per = {}
    ids = [c["id"] for c in claims]
    for i in set(x for x in ids if ids.count(x) > 1):
        findings.append(("-", "DUPLICATE_ID", i))
    for c in claims:
        out = []
        cid = c["id"]
        check_ref(c.get("source"), c.get("json_path"), c.get("value"), c.get("ci"),
                  c.get("ci_json_path"), c.get("sha256"), out, cid)
        for k, s in enumerate(c.get("supporting", []) or []):
            check_ref(s.get("source"), s.get("json_path"), s.get("value"), s.get("ci"),
                      s.get("ci_json_path"), s.get("sha256"), out, f"{cid}.supporting[{k}]")
        rs = c.get("regen_script")
        if not rs or not os.path.isfile(os.path.join(ROOT, rs)):
            out.append((cid, "REGEN_MISSING", rs))
        else:
            txt = open(os.path.join(ROOT, rs), errors="replace").read()
            base = os.path.basename(c["source"] or "")
            if base and base not in txt and os.path.splitext(base)[0] not in txt:
                out.append((cid, "REGEN_DOES_NOT_MENTION_ARTIFACT", f"{rs} lacks '{base}'"))
        src = c.get("source") or ""
        if not src.endswith(".json"):
            out.append((cid, "NON_JSON_SOURCE", f"{src} (status {c['status']}, value {c.get('value')})"))
        if c["status"] in ("FROZEN", "NEGATIVE") and rs and rs.endswith("build_claims.py"):
            out.append((cid, "FROZEN_REGEN_IS_LEDGER_BUILDER",
                        "regen_script only re-reads the frozen artifact; it does not regenerate it"))
        if c["status"] == "NOT_FOUND":
            out.append((cid, "NOT_FOUND_STATUS", "hand-typed value in ledger"))
        per[cid] = [o[1] for o in out]
        findings += out
    if SCRATCH_MODE:
        import collections
        print("SCRATCH", len(claims), collections.Counter(b for _, b, _ in findings))
        for f in findings:
            if f[1] in ("SHA_MISMATCH", "VALUE_MISMATCH", "CI_MISMATCH", "PATH_UNRESOLVED", "SOURCE_MISSING"): print(f)
        return
    json.dump({"n_claims": len(claims), "n_supporting": sum(len(c.get("supporting", []) or []) for c in claims),
               "findings": [{"id": a, "kind": b, "detail": d} for a, b, d in findings],
               "per_claim_flags": per},
              open(os.path.join(ROOT, "artifacts/readiness/P8_audit_ledger.json"), "w"), indent=1)
    import collections
    print(len(claims), "claims;", collections.Counter(b for _, b, _ in findings))
    for f in findings:
        if f[1] not in ("FROZEN_REGEN_IS_LEDGER_BUILDER",): print(f)

IGNORE = {"runtime", "runtime_seconds", "generated", "generated_utc", "timestamp", "date", "python", "platform", "elapsed"}

def deep_diff(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k in IGNORE: continue
            if k not in a or k not in b: out.append((path + "." + k, "missing")); continue
            deep_diff(a[k], b[k], path + "." + k, out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): out.append((path, "len")); return out
        for i, (x, y) in enumerate(zip(a, b)): deep_diff(x, y, f"{path}.{i}", out)
    elif not close(a, b):
        out.append((path, f"{a} vs {b}"))
    return out

def rerun(scratch, files):
    """Compare regenerated artifacts in scratch copy with committed ones; re-check ledger values against scratch."""
    global ROOT
    res = {"artifact_diffs": {}, "ledger_vs_rerun": []}
    committed = ROOT
    for f in files:
        a = json.load(open(os.path.join(committed, f))); b = json.load(open(os.path.join(scratch, f)))
        d = deep_diff(a, b)
        res["artifact_diffs"][f] = {"n_diffs": len(d), "first": d[:5]}
    led = json.load(open(os.path.join(committed, "claims.yaml")))["claims"]
    ROOT = scratch; load.__defaults__[0].clear()
    n = 0
    for c in led:
        if c["source"] in files and c.get("json_path") is not None:
            n += 1
            out = []
            check_ref(c["source"], c["json_path"], c["value"], c["ci"], c.get("ci_json_path"), None, out, c["id"])
            res["ledger_vs_rerun"] += [{"id": a, "kind": b, "detail": d} for a, b, d in out]
    res["n_claims_rechecked_against_rerun"] = n
    return res

if len(sys.argv) > 2 and sys.argv[1] == "--rerun":
    ap = os.path.join(ROOT, "artifacts/readiness/P8_audit_ledger.json")
    r = rerun(os.path.abspath(sys.argv[2]), sys.argv[3:])
    base = json.load(open(ap)); base["rerun"] = r
    json.dump(base, open(ap, "w"), indent=1)
    print(json.dumps(r, indent=1)[:3000])
else:
    main()
