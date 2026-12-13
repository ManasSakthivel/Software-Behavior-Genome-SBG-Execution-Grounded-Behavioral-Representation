"""Gate 0 cause search, item 3d: does a cold vs warm `import random` change extraction of the pairs with the
largest frozen-vs-rerun difference?  For each selected pair, a FRESH subprocess extracts base and variant
under the published protocol in two modes: COLD (no pre-import) and WARM (`import random` first), and prints
n_events and the four scores.  Compared with the frozen row and the Mac re-run row.
Usage: p2_14_random_import_test.py --root SCRATCH_COPY_OF_REPO [--top 3]   Writes artifacts/readiness/P2_14_random_import_test.json
Diagnostic only; reads frozen files, writes nothing under artifacts/final."""
import argparse, json, pathlib, subprocess, sys, os
R = pathlib.Path(__file__).resolve().parents[2]
CHILD = r'''
import json, sys
if sys.argv[3] == "warm":
    import random
sys.path.insert(0, sys.argv[1])
from experiments.final.extraction import extract_program, score_pair
import pathlib
root = pathlib.Path(sys.argv[1]); pair = json.loads(sys.argv[2])
cache = {}
b = extract_program(str(root / pair["base_path"]), cache, "published")
v = extract_program(str(root / pair["variant_path"]), cache, "published")
sc = score_pair(b, v)
print("@@" + json.dumps({"base_events": b.stats.get("n_events"), "variant_events": v.stats.get("n_events"),
      "scores": {k: sc[k] for k in ("sbg_v5", "sbg_v3", "sbg_temporal", "sbg_state")} if sc else None}))
'''
def jl(p): return [json.loads(l) for l in pathlib.Path(p).read_text().splitlines() if l.strip()]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", required=True); ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--python", default=sys.executable); a = ap.parse_args()
    fz = {r["pair_id"]: r for r in jl(R/"artifacts/final/pairs_test_published.jsonl") if r.get("evaluated")}
    rr = {r["pair_id"]: r for r in jl(R/"artifacts/readiness/repro_mac/postfix/pairs_test_published.jsonl") if r.get("evaluated")}
    meta = {p["pair_id"]: p for p in jl(R/"benchmark/datasets/pairs_test.jsonl")}
    diff = sorted(((abs(fz[i]["scores"]["sbg_v5"]-rr[i]["scores"]["sbg_v5"]), i) for i in fz if i in rr), reverse=True)[:a.top]
    out = []
    for d, pid in diff:
        row = {"pair_id": pid, "frozen_vs_rerun_abs_diff_sbg_v5": d,
               "frozen": {"base_events": fz[pid]["base_n_events"], "variant_events": fz[pid]["variant_n_events"], "sbg_v5": fz[pid]["scores"]["sbg_v5"]},
               "mac_rerun": {"base_events": rr[pid]["base_n_events"], "variant_events": rr[pid]["variant_n_events"], "sbg_v5": rr[pid]["scores"]["sbg_v5"]}}
        for mode in ("cold", "warm"):
            o = subprocess.run([a.python, "-c", CHILD, a.root, json.dumps(meta[pid]), mode], capture_output=True, text=True,
                               env=dict(os.environ, PYTHONHASHSEED="0"), cwd=a.root)
            ln = [l for l in o.stdout.splitlines() if l.startswith("@@")]
            row[mode] = json.loads(ln[-1][2:]) if ln else {"error": o.stderr[-300:]}
        out.append(row)
    (R/"artifacts/readiness/P2_14_random_import_test.json").write_text(json.dumps(out, indent=1)+"\n")
    for r in out:
        print(r["pair_id"], "frozen", r["frozen"], "| rerun", r["mac_rerun"], "| cold", r["cold"].get("variant_events"), r["cold"].get("scores", {}) and r["cold"]["scores"]["sbg_v5"],
              "| warm", r["warm"].get("variant_events"), r["warm"].get("scores", {}) and r["warm"]["scores"]["sbg_v5"])
main()
