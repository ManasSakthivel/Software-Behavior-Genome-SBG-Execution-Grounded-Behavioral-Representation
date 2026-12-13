#!/usr/bin/env python3
"""
scripts/check_claims.py
=======================
Claims-traceability gate (consistency check C11).

1. Registry integrity: every claim in claims.yaml that has a source and a
   json_path must point at a file whose current SHA-256 equals `sha256` and
   whose value at `json_path` equals `value` (and `ci` where it can be located).
2. Numeric traceability: every numeric claim in README.md, CLAIMS.md and text
   under paper/ (excluding any `archive` directory) must appear in claims.yaml
   (value, ci endpoints, or the counts in `dataset`), compared at the printed
   precision. Numbers that are not claims (versions, CI level, ...) must be
   listed in scripts/claims_allowlist.txt with a reason.
3. Forbidden claims: forbidden phrases must not appear outside archive/, outside
   <!-- FORBIDDEN-LIST-BEGIN --> ... <!-- FORBIDDEN-LIST-END --> fences, and
   outside blocks inside a "Withdrawn claims" section that say "withdrawn".
4. Claims whose reproduction_status is PENDING_GATE0 are listed separately.
   They count as traceable.

Exit code 0 when everything passes, 1 otherwise. Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any, Dict, Iterable, List, Optional, Tuple

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXT_EXTS = {".md", ".txt", ".tex", ".rst"}
SKIP_DIR_NAMES = {"archive", "_baseline"}
FENCE_BEGIN = "<!-- FORBIDDEN-LIST-BEGIN -->"
FENCE_END = "<!-- FORBIDDEN-LIST-END -->"

# Forbidden phrases: (id, regex, negation_exempt). A match preceded, in the same
# sentence, by a negation word is not a claim ("is not ready for submission")
# unless negation_exempt is False (novelty words cannot be negated into safety).
_I = re.IGNORECASE
FORBIDDEN_PATTERNS: List[Tuple[str, "re.Pattern[str]", bool]] = [
    ("first-novel-unique",
     re.compile(r"\bnovel\b|\b(?:is|are|was|as) the first\b|\bthe first (?:to|of its kind)\b|\bfirst (?:to|of its kind|work|study|"
                r"framework|approach|method|system|tool)\b|\buniquely\b|\bis unique\b|"
                r"\bunique (?:approach|contribution|method|capabilit|ability|representation)", _I),
     False),
    ("gain-beyond-execution-statistics",
     re.compile(r"beyond execution statistics|gains? (?:over|beyond) execution stat", _I), True),
    ("null-equals-equivalence",
     re.compile(r"\bnull\b[^.\n]{0,25}\b(?:shows?|proves?|demonstrates?|establishes|means|implies)\b"
                r"[^.\n]{0,15}\bequivalen|\bstatistically equivalent\b|\bequivalent to execution stat", _I),
     True),
    ("real-bug-detection",
     re.compile(r"\breal[- ]bug detection\b|\b(?:detects?|detecting|detection of|catches|finds)\s+real[- ]bugs?\b", _I),
     True),
    ("independent-software-generalisation",
     re.compile(r"independent[- ]software generali|generali[sz]\w*\s+(?:to|across)\s+"
                r"(?:independent|unseen|external|other|real)\s+(?:software|programs|projects|codebases)", _I),
     True),
    ("v6-superiority",
     re.compile(r"\bV6\b[^.\n]{0,20}\b(?:is better|superior|outperforms?|beats|improves on)\b|"
                r"\bsuperiority of V6\b", _I),
     True),
    ("developer-productivity",
     re.compile(r"\bdeveloper productivity\b|\bproductivity gains?\b", _I), True),
    ("cobol-or-other-languages",
     re.compile(r"\bCOBOL\b|\b(?:works?|results?|evaluated|generali[sz]\w*)\s+(?:on|for|across|in)\s+"
                r"(?:Java|JavaScript|C\+\+|Rust|Go|other languages)\b", _I), True),
    ("output-differential-superiority",
     re.compile(r"(?:outperforms?|beats|superior(?:ity)? (?:to|over))\s+(?:an?\s+|the\s+)?output[- ](?:differential|diff)|"
                r"output[- ]differential\s+(?:is\s+)?(?:inferior|worse)", _I), True),
    ("recovery", re.compile(r"\brecovery\b", _I), True),
    ("ready-for-submission", re.compile(r"\bready for (?:submission|publication)\b", _I), True),
    ("validated", re.compile(r"\bvalidated\b", _I), True),
]
WHOLE_SENTENCE_NEGATION = {"cobol-or-other-languages"}
NEGATION = re.compile(r"\b(?:not|no|never|cannot|can't|without|nor|neither|withdrawn)\b", _I)

METRIC_WORDS = {
    "pair", "pairs", "program", "programs", "bug", "bugs", "test", "tests", "set", "sets",
    "split", "splits", "file", "files", "case", "cases", "input", "inputs", "mutation",
    "mutations", "sample", "samples", "instance", "instances", "check", "checks",
    "claim", "claims", "hypothesis", "hypotheses", "seed", "seeds",
}

NUM = r"\d+(?:\.\d+)?"
RE_PCT = re.compile(r"(?<![\w.])(" + NUM + r")\s?%")
RE_PAIR = re.compile(r"\[\s*([+\-−]?\d+\.\d+)\s*,\s*([+\-−]?\d+\.\d+)\s*\]")
RE_DEC = re.compile(r"(?<![\w.])([+\-\u2212]?)(\d+\.\d+)(?!\w|\.\d)")
RE_INT = re.compile(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+|\d+)(?![\w]|\.\d|,\d)")
RE_CODE_FENCE = re.compile(r"^\s*(```|~~~)")
RE_INLINE_CODE = re.compile(r"`[^`\n]*`")
RE_URL = re.compile(r"https?://\S+|\]\([^)]*\)")
RE_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
RE_BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")


# ---------------------------------------------------------------- number helpers
def _dec(x: Any) -> Optional[Decimal]:
    try:
        return Decimal(repr(x) if isinstance(x, float) else str(x))
    except (InvalidOperation, ValueError):
        return None


def decimals_of(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


def matches_printed(printed: Decimal, places: int, x: Any) -> bool:
    d = _dec(x)
    if d is None:
        return False
    q = Decimal(1).scaleb(-places)
    try:
        return d.quantize(q, rounding=ROUND_HALF_UP) == printed.quantize(q, rounding=ROUND_HALF_UP)
    except InvalidOperation:
        return False


def _flatten_numbers(obj: Any) -> Iterable[float]:
    if isinstance(obj, bool) or obj is None:
        return
    if isinstance(obj, (int, float)):
        yield obj
    elif isinstance(obj, str):
        for m in re.finditer(r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?", obj):
            try:
                yield float(m.group(0).replace(",", "")) if "." in m.group(0) else int(m.group(0).replace(",", ""))
            except ValueError:
                continue
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _flatten_numbers(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _flatten_numbers(v)


class Universe:
    """All numbers a document may legitimately print, with their claim ids."""

    def __init__(self, claims: List[dict]):
        self.entries: List[Tuple[Any, str, str]] = []   # (number, claim id, reproduction_status)
        self.pairs: List[Tuple[Any, Any, str, str]] = []
        for c in claims:
            cid, rs = str(c.get("id")), str(c.get("reproduction_status"))
            for n in _flatten_numbers(c.get("value")):
                self.entries.append((n, cid, rs))
            ci = c.get("ci")
            if isinstance(ci, (list, tuple)) and len(ci) == 2:
                self.pairs.append((ci[0], ci[1], cid, rs))
            for n in _flatten_numbers(ci):
                self.entries.append((n, cid, rs))
            for n in _flatten_numbers(c.get("dataset")):
                self.entries.append((n, cid, rs))
            for sp in c.get("supporting") or []:
                for n in _flatten_numbers(sp.get("value") if isinstance(sp, dict) else None):
                    self.entries.append((n, cid, rs))

    def find(self, printed: Decimal, places: int, scale: int = 1) -> List[Tuple[str, str]]:
        out = []
        for n, cid, rs in self.entries:
            d = _dec(n)
            if d is not None and matches_printed(printed, places, d * scale if scale != 1 else d):
                out.append((cid, rs))
        return out

    def find_pair(self, a: Decimal, b: Decimal, pa: int, pb: int) -> List[Tuple[str, str]]:
        return [(cid, rs) for lo, hi, cid, rs in self.pairs
                if matches_printed(a, pa, lo) and matches_printed(b, pb, hi)]


# ---------------------------------------------------------------- allowlist
def load_allowlist(path: pathlib.Path) -> Tuple[List[Tuple[str, "re.Pattern[str]", str]], List[str]]:
    """Lines: NUMBER | CONTEXT_REGEX | REASON. Reason is mandatory."""
    entries, errors = [], []
    if not path.exists():
        return entries, errors
    for no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|", 2)]
        if len(parts) != 3 or not parts[0] or not parts[2]:
            errors.append(f"{path.name}:{no}: entry needs 'NUMBER | CONTEXT_REGEX | REASON' with a reason")
            continue
        try:
            entries.append((parts[0], re.compile(parts[1] or ".", _I), parts[2]))
        except re.error as exc:
            errors.append(f"{path.name}:{no}: bad context regex: {exc}")
    return entries, errors


def allowed(allow, token: str, line: str) -> bool:
    return any(tok == token and ctx.search(line) for tok, ctx, _ in allow)


# ---------------------------------------------------------------- registry
def load_claims(path: pathlib.Path) -> Tuple[Optional[dict], List[str]]:
    if not path.exists():
        return None, [f"{path.name} does not exist"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        return None, [f"{path.name} is not valid JSON-syntax YAML: {exc}"]
    errors = []
    if not isinstance(data, dict) or not isinstance(data.get("claims"), list):
        return None, [f"{path.name}: missing 'claims' list"]
    seen = set()
    for c in data["claims"]:
        cid = c.get("id") if isinstance(c, dict) else None
        if cid is None:
            errors.append(f"{path.name}: claim without id: {str(c)[:80]}")
        elif cid in seen:
            errors.append(f"{path.name}: duplicate claim id {cid}")
        seen.add(cid)
        if isinstance(c, dict) and c.get("reproduction_status") not in (
                "PENDING_GATE0", "AUDIT_REDERIVED", "NOT_REPRODUCED",
                "REGENERATED_IDENTICAL", "REGENERATED_WITH_DEVIATION", "NOT_REGENERATED"):
            errors.append(f"claim {cid}: invalid reproduction_status {c.get('reproduction_status')!r}")
    return data, errors


def resolve_path(doc: Any, path: str) -> Tuple[bool, Any]:
    """Dotted/bracketed path ('$.a.b[0]', 'a.b.0') or JSON pointer ('/a/b/0').

    Dotted paths may traverse keys that themselves contain dots ('recall.0.8'):
    at each level the longest matching key wins, with backtracking.
    """
    if path.startswith("/"):
        cur = doc
        for t in (t.replace("~1", "/").replace("~0", "~") for t in path.split("/")[1:]):
            if isinstance(cur, list) and t.isdigit() and int(t) < len(cur):
                cur = cur[int(t)]
            elif isinstance(cur, dict) and t in cur:
                cur = cur[t]
            else:
                return False, None
        return True, cur
    p = path[1:] if path.startswith("$") else path
    p = re.sub(r"\[(\d+)\]", r".\1", p).lstrip(".")
    toks = p.split(".") if p else []

    def walk(cur: Any, i: int) -> Tuple[bool, Any]:
        if i == len(toks):
            return True, cur
        if isinstance(cur, list):
            if toks[i].isdigit() and int(toks[i]) < len(cur):
                return walk(cur[int(toks[i])], i + 1)
            return False, None
        if isinstance(cur, dict):
            for j in range(len(toks), i, -1):
                key = ".".join(toks[i:j])
                if key in cur:
                    ok, val = walk(cur[key], j)
                    if ok:
                        return True, val
        return False, None

    return walk(doc, 0)


def _equal(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-9
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    return a == b


def verify_sources(root: pathlib.Path, claims: List[dict]) -> Tuple[List[str], List[str]]:
    failures, warnings = [], []
    for c in claims:
        cid, src, jp = c.get("id"), c.get("source"), c.get("json_path")
        if not src:
            if not c.get("audit_file"):
                failures.append(f"claim {cid}: has neither a source nor an audit_file (no evidence)")
            continue
        p = root / src
        if not p.is_file():
            failures.append(f"claim {cid}: source {src} does not exist")
            continue
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        if c.get("sha256") != digest:
            failures.append(f"claim {cid}: sha256 of {src} is {digest[:16]}..., claims.yaml says "
                            f"{str(c.get('sha256'))[:16]}...")
            continue
        if not jp:
            continue
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            failures.append(f"claim {cid}: json_path given but {src} is not JSON")
            continue
        ok, found = resolve_path(doc, jp)
        if not ok:
            failures.append(f"claim {cid}: json_path {jp} not found in {src}")
            continue
        if isinstance(found, dict):
            for key in ("value", "auroc", "estimate", "point"):
                if key in found:
                    found_value = found[key]
                    break
            else:
                found_value = found
            ci_found = None
            for key in ("ci", "ci95", "ci_95", "ci_95_percentile"):
                if isinstance(found.get(key), list):
                    ci_found = found[key]
            for lo, hi in (("ci_lo", "ci_hi"), ("ci_low", "ci_high"), ("lo", "hi"), ("lower", "upper")):
                if lo in found and hi in found:
                    ci_found = [found[lo], found[hi]]
        else:
            found_value, ci_found = found, None
        if not _equal(found_value, c.get("value")):
            failures.append(f"claim {cid}: value {c.get('value')!r} != {found_value!r} at {src}:{jp}")
        if c.get("ci") is not None:
            cj = c.get("ci_json_path")
            if cj:
                ok2, ci_found = resolve_path(doc, cj)
                if not ok2:
                    failures.append(f"claim {cid}: ci_json_path {cj} not found in {src}")
                    continue
            if ci_found is None:
                warnings.append(f"claim {cid}: ci not verifiable (no ci_json_path, none beside value)")
            elif not _equal(list(ci_found), list(c["ci"])):
                failures.append(f"claim {cid}: ci {c['ci']!r} != {list(ci_found)!r} at {src}")
    failures += verify_supporting(root, claims)
    return failures, warnings


def verify_supporting(root: pathlib.Path, claims: List[dict]) -> List[str]:
    """Each `supporting` entry {source, json_path, value, sha256} is a citation (artifact path + key) for an extra
    number quoted in the claim text or note. It must exist, hash-match, resolve, and equal the stated value."""
    failures = []
    for c in claims:
        for k, sp in enumerate(c.get("supporting") or []):
            cid = c.get("id")
            if not isinstance(sp, dict) or not all(x in sp for x in ("source", "json_path", "value", "sha256")):
                failures.append(f"claim {cid}: supporting[{k}] needs source, json_path, value, sha256")
                continue
            p = root / sp["source"]
            if not p.is_file():
                failures.append(f"claim {cid}: supporting source {sp['source']} does not exist")
                continue
            if hashlib.sha256(p.read_bytes()).hexdigest() != sp["sha256"]:
                failures.append(f"claim {cid}: supporting sha256 of {sp['source']} differs from claims.yaml")
                continue
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                failures.append(f"claim {cid}: supporting source {sp['source']} is not JSON")
                continue
            ok, found = resolve_path(doc, sp["json_path"])
            if not ok:
                failures.append(f"claim {cid}: supporting json_path {sp['json_path']} not found in {sp['source']}")
            elif not _equal(found, sp["value"]):
                failures.append(f"claim {cid}: supporting value {sp['value']!r} != {found!r} at {sp['source']}:{sp['json_path']}")
    return failures


# ---------------------------------------------------------------- document scan
def document_files(root: pathlib.Path) -> List[pathlib.Path]:
    files = [root / "README.md", root / "CLAIMS.md"]
    paper = root / "paper"
    if paper.is_dir():
        for p in sorted(paper.rglob("*")):
            rel = p.relative_to(paper).parts
            if p.is_file() and p.suffix.lower() in TEXT_EXTS and not (set(rel[:-1]) & SKIP_DIR_NAMES):
                files.append(p)
    return [f for f in files if f.is_file()]


def line_flags(lines: List[str]) -> List[bool]:
    """True for lines exempt from checking: fenced forbidden list, withdrawn blocks."""
    n = len(lines)
    exempt = [False] * n
    fenced = False
    for i, ln in enumerate(lines):
        if FENCE_BEGIN in ln:
            fenced = True
        if fenced:
            exempt[i] = True
        if FENCE_END in ln:
            fenced = False
    # Withdrawn sections: blocks (paragraph / bullet) containing "withdrawn".
    level, in_sec, start = 0, False, None
    blocks: List[Tuple[int, int]] = []
    cur: Optional[int] = None
    for i, ln in enumerate(lines + ["# __end__"]):
        m = RE_HEADING.match(ln)
        if m:
            if in_sec and cur is not None:
                blocks.append((cur, i))
            cur = None
            lv = len(m.group(1))
            if in_sec and lv <= level:
                in_sec = False
            if re.search(r"withdrawn", m.group(2), _I):
                in_sec, level = True, lv
            continue
        if not in_sec:
            continue
        if not ln.strip():
            if cur is not None:
                blocks.append((cur, i))
            cur = None
        elif RE_BULLET.match(ln):
            if cur is not None:
                blocks.append((cur, i))
            cur = i
        elif cur is None:
            cur = i
    for a, b in blocks:
        if any(re.search(r"withdrawn", lines[k], _I) for k in range(a, b)):
            for k in range(a, b):
                exempt[k] = True
    return exempt


def strip_noncontent(lines: List[str]) -> List[str]:
    out, fence = [], False
    for ln in lines:
        if RE_CODE_FENCE.match(ln):
            fence = not fence
            out.append(" " * len(ln))
            continue
        if fence:
            out.append(" " * len(ln))
            continue
        ln = RE_INLINE_CODE.sub(lambda m: " " * len(m.group(0)), ln)
        ln = RE_URL.sub(lambda m: " " * len(m.group(0)), ln)
        out.append(ln)
    return out


def _blank(s: str, a: int, b: int) -> str:
    return s[:a] + " " * (b - a) + s[b:]


def _parse_signed(sign: str, num: str) -> Decimal:
    d = Decimal(num)
    return -d if sign in ("-", "−") else d


def extract_numbers(line: str) -> List[Dict[str, Any]]:
    """Numeric claims on one (already code-stripped) line."""
    found: List[Dict[str, Any]] = []
    work = line
    for m in RE_PCT.finditer(line):
        found.append({"kind": "pct", "token": m.group(1), "printed": Decimal(m.group(1)),
                      "places": decimals_of(m.group(1)), "span": m.span()})
        work = _blank(work, *m.span())
    for m in RE_PAIR.finditer(work):
        a, b = m.group(1), m.group(2)
        sa, sb = a[0] if a[0] in "+-−" else "", b[0] if b[0] in "+-−" else ""
        na, nb = a.lstrip("+-−"), b.lstrip("+-−")
        found.append({"kind": "ci", "token": f"[{a}, {b}]", "a": _parse_signed(sa, na),
                      "b": _parse_signed(sb, nb), "pa": decimals_of(na), "pb": decimals_of(nb),
                      "span": m.span()})
        work = _blank(work, *m.span())
    for m in RE_DEC.finditer(work):
        sign, num = m.group(1), m.group(2)
        found.append({"kind": "dec", "token": num, "printed": _parse_signed(sign, num),
                      "places": decimals_of(num), "span": m.span()})
        work = _blank(work, *m.span())
    for m in RE_INT.finditer(work):
        tail = re.split(r"[.;:()]\s|[;()]", work[m.end():])[0]
        words = re.findall(r"[A-Za-z][\w\-]*", tail)[:5]
        # words after the number, up to five, ending in a metric word
        hit = any(w.lower().split("-")[-1] in METRIC_WORDS for w in words[:5])
        if hit:
            raw = m.group(1).replace(",", "")
            found.append({"kind": "int", "token": raw, "printed": Decimal(raw), "places": 0,
                          "span": m.span()})
    found.sort(key=lambda f: f["span"][0])
    return found


def scan_numbers(root, files, universe, allow) -> Tuple[List[dict], List[dict]]:
    failures, weak = [], []
    for f in files:
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        exempt = line_flags(lines)
        clean = strip_noncontent(lines)
        for i, (raw, ln) in enumerate(zip(lines, clean)):
            if exempt[i]:
                continue
            for item in extract_numbers(ln):
                tok = item["token"]
                if item["kind"] == "ci":
                    hits = universe.find_pair(item["a"], item["b"], item["pa"], item["pb"])
                elif item["kind"] == "pct":
                    hits = universe.find(item["printed"], item["places"], 100) + \
                        universe.find(item["printed"], item["places"])
                else:
                    hits = universe.find(item["printed"], item["places"])
                    if item["kind"] == "int" and not hits:
                        hits = []
                rel = str(f.relative_to(root))
                if hits:
                    if all(rs in ("NOT_REPRODUCED", "NOT_REGENERATED") for _, rs in hits):
                        weak.append({"file": rel, "line": i + 1, "number": tok,
                                     "claims": sorted({c for c, _ in hits})})
                    continue
                if allowed(allow, tok.strip("[]") if item["kind"] != "ci" else tok, raw) or \
                        (item["kind"] == "pct" and allowed(allow, tok + " %", raw)):
                    continue
                if item["kind"] == "ci" and (allowed(allow, item["token"], raw)):
                    continue
                failures.append({"file": rel, "line": i + 1, "number": tok, "kind": item["kind"],
                                 "context": raw.strip()[:120]})
    return failures, weak


def scan_forbidden(root, files, extra_phrases: List[str]) -> List[dict]:
    out = []
    literal = [(f"forbidden:{t[:30]}", re.compile(re.escape(t), _I)) for t in extra_phrases if len(t) >= 4]
    for f in files:
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        exempt = line_flags(lines)
        for i, ln in enumerate(lines):
            if exempt[i]:
                continue
            for pid, rx, neg_ok in FORBIDDEN_PATTERNS:
                for m in rx.finditer(ln):
                    before = re.split(r"[.;!?]\s", ln[:m.start()])[-1]
                    if neg_ok:
                        scope = before + " " + m.group(0)
                        if pid in WHOLE_SENTENCE_NEGATION:
                            scope += " " + re.split(r"[.;!?]\s", ln[m.end():])[0]
                        if NEGATION.search(scope):
                            continue
                    out.append({"file": str(f.relative_to(root)), "line": i + 1, "id": pid,
                                "phrase": m.group(0), "context": ln.strip()[:120]})
            for pid, rx in literal:
                for m in rx.finditer(ln):
                    out.append({"file": str(f.relative_to(root)), "line": i + 1, "id": pid,
                                "phrase": m.group(0), "context": ln.strip()[:120]})
    return out


# ---------------------------------------------------------------- driver
def run(root: pathlib.Path, claims_path: Optional[pathlib.Path] = None,
        allowlist_path: Optional[pathlib.Path] = None) -> Dict[str, Any]:
    root = pathlib.Path(root)
    claims_path = claims_path or root / "claims.yaml"
    allowlist_path = allowlist_path or root / "scripts" / "claims_allowlist.txt"
    res: Dict[str, Any] = {"failures": [], "registry": [], "sources": [], "numbers": [],
                           "forbidden": [], "warnings": [], "pending_gate0": [],
                           "not_reproduced": [], "not_reproduced_cited": []}
    data, errs = load_claims(claims_path)
    res["registry"] = errs
    if data is None:
        res["failures"] = list(errs)
        res["ok"] = False
        return res
    claims = [c for c in data["claims"] if isinstance(c, dict)]
    src_fail, src_warn = verify_sources(root, claims)
    res["sources"], res["warnings"] = src_fail, src_warn
    allow, allow_errs = load_allowlist(allowlist_path)
    res["registry"] += allow_errs
    files = document_files(root)
    res["files_scanned"] = [str(f.relative_to(root)) for f in files]
    nf, weak = scan_numbers(root, files, Universe(claims), allow)
    res["numbers"], res["not_reproduced_cited"] = nf, weak
    forb = data.get("forbidden") or []
    res["forbidden"] = scan_forbidden(root, files, [x.get("text", "") for x in forb if isinstance(x, dict)])
    res["pending_gate0"] = [c["id"] for c in claims if c.get("reproduction_status") == "PENDING_GATE0"]
    res["not_reproduced"] = [c["id"] for c in claims if c.get("reproduction_status") in ("NOT_REPRODUCED", "NOT_REGENERATED")]
    res["failures"] = (
        list(res["registry"]) + list(src_fail)
        + [f"{n['file']}:{n['line']}: number {n['number']} not traceable to claims.yaml "
           f"(context: {n['context']})" for n in nf]
        + [f"{n['file']}:{n['line']}: forbidden claim [{n['id']}] {n['phrase']!r}" for n in res["forbidden"]]
    )
    res["ok"] = not res["failures"]
    return res


def render(res: Dict[str, Any]) -> str:
    out = []
    if res["failures"]:
        out.append(f"FAIL: {len(res['failures'])} problem(s)")
        out.extend("  " + f for f in res["failures"])
    else:
        out.append("PASS: every number traces to claims.yaml; no forbidden claim; sources verified")
    if res["warnings"]:
        out.append("Warnings:")
        out.extend("  " + w for w in res["warnings"])
    if res["not_reproduced_cited"]:
        w = res["not_reproduced_cited"]
        out.append(f"{len(w)} number(s) trace only to NOT_REGENERATED claims (no independent regeneration recorded; not a failure); first 10:")
        out.extend(f"  {n['file']}:{n['line']}: {n['number']} ({', '.join(n['claims'])})" for n in w[:10])
    out.append(f"PENDING_GATE0 claims (traceable, not yet reproduced at Gate 0): {len(res['pending_gate0'])}")
    out.extend("  " + c for c in res["pending_gate0"])
    return "\n".join(out)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=str(REPO_ROOT))
    ap.add_argument("--claims", default=None)
    ap.add_argument("--allowlist", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    res = run(pathlib.Path(a.root), pathlib.Path(a.claims) if a.claims else None,
              pathlib.Path(a.allowlist) if a.allowlist else None)
    if a.json:
        print(json.dumps(res, indent=2, default=str))
    else:
        print(render(res))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
