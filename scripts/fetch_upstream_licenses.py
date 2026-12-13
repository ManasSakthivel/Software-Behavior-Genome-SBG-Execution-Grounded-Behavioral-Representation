#!/usr/bin/env python3
"""Fetch the upstream licence files for third-party code redistributed in this repo.

Sources (read from repo records, nothing hard-coded except candidate file names):
  * external/bugsinpy/manifest.json : per project, the repository and the
    buggy commit of the first eligible bug (exact commit the units came from).
  * benchmark/independent/PROVENANCE.csv : TheAlgorithms/Python and
    keon/algorithms at the pinned commits.

Usage:
  python3 scripts/fetch_upstream_licenses.py fetch  --out DIR   # download, write DIR/<key>/<name> and DIR/CHECKSUMS.json
  python3 scripts/fetch_upstream_licenses.py verify --out DIR   # fetch into DIR, compare with external/licenses/CHECKSUMS.json
Downloaded files are text data only: never executed. Standard library only.
"""
import argparse, csv, hashlib, json, pathlib, sys, urllib.error, urllib.request

REPO = pathlib.Path(__file__).resolve().parent.parent
RECORD = REPO / "external" / "licenses" / "CHECKSUMS.json"
CANDIDATES = ["LICENSE", "LICENSE.txt", "LICENSE.md", "LICENSE.rst", "COPYING", "COPYING.txt", "LICENSE.md.txt", "LICENCE", "LICENSE/LICENSE"]


def sources():
    m = json.loads((REPO / "external/bugsinpy/manifest.json").read_text())
    out = {}
    for b in m["bugs"]:
        if any(u.get("eligible") for u in b["units"]) and b["project"] not in out:
            out[b["project"]] = (b["source_repository"].rstrip("/"), b["buggy_commit"])
    for row in csv.DictReader(open(REPO / "benchmark/independent/PROVENANCE.csv")):
        out.setdefault("independent_" + row["repo_url"].rstrip("/").split("github.com/")[1].replace("/", "__"),
                       (row["repo_url"].rstrip("/"), row["commit_sha"]))
    return out


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "licence-fetch"}), timeout=60) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def fetch(out):
    out = pathlib.Path(out)
    rec = {}
    for key, (url, sha) in sorted(sources().items()):
        slug = url.split("github.com/")[1]
        for name in CANDIDATES:
            data = get(f"https://raw.githubusercontent.com/{slug}/{sha}/{name}")
            if data is not None:
                (out / key).mkdir(parents=True, exist_ok=True)
                name_local = name.replace("/", "_")
                (out / key / name_local).write_bytes(data)
                rec[key] = {"repo": url, "commit": sha, "file": name, "sha256": hashlib.sha256(data).hexdigest()}
                break
        else:
            rec[key] = {"repo": url, "commit": sha, "file": None, "sha256": None}
    (out / "CHECKSUMS.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["fetch", "verify"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rec = fetch(a.out)
    if a.mode == "fetch":
        print(json.dumps(rec, indent=1))
        return 0
    exp = json.loads(RECORD.read_text())
    bad = [k for k in sorted(set(exp) | set(rec)) if exp.get(k) != rec.get(k)]
    for k in bad:
        print("MISMATCH", k, exp.get(k), rec.get(k))
    print("verify:", "OK" if not bad else "FAIL", len(rec), "entries")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
