#!/usr/bin/env python3
"""P5 (d): smoke-test whether the Java pipeline (experiments/final/external_java.py) executes end to end in a scratch copy of HEAD.
Usage: p5_java_probe.py SCRATCH_ROOT [PROGRAM]   Runs `external_java.py run --only PROGRAM --regimes canonical` with a 900 s cap using
Mac pyenv 3.13.5, records return code, output tail, and whether the pairs file and its rows exist.  Writes artifacts/readiness/P5_JAVA_STATUS.json.
A completed one-program smoke test is NOT a result; no AUROC is read or reported.  C: no pipeline exists in the repo -> NOT RUN."""
import json, pathlib, subprocess, sys, os, glob
R = pathlib.Path(__file__).resolve().parents[2]
root = pathlib.Path(sys.argv[1]); prog = sys.argv[2] if len(sys.argv) > 2 else "BITCOUNT"
py = "/Users/manassakthivel/.pyenv/versions/3.13.5/bin/python3.13"
st = {"label": "P5(d) smoke test only; no result claimed", "program": prog, "python": py, "java": subprocess.run(["java", "-version"], capture_output=True, text=True).stderr.splitlines()[0]}
try:
    p = subprocess.run([py, "experiments/final/external_java.py", "run", "--only", prog, "--regimes", "canonical"], cwd=str(root),
                       capture_output=True, text=True, timeout=900, env=dict(os.environ, PYTHONHASHSEED="0"))
    st.update(returncode=p.returncode, stdout_tail=p.stdout[-800:], stderr_tail=p.stderr[-800:])
except subprocess.TimeoutExpired:
    st.update(returncode=None, error="timeout 900 s")
pp = root / "artifacts/final/pairs_quixbugs_java.jsonl"
st["pairs_file_exists"] = pp.exists()
st["pairs_rows"] = len([l for l in pp.read_text().splitlines() if l.strip()]) if pp.exists() else 0
st["frozen_java_artifacts_in_repo"] = sorted(pathlib.Path(x).name for x in glob.glob(str(R / "artifacts/final/*java*")))
st["status"] = "SMOKE RUN COMPLETED (1 program, no result claimed)" if st.get("returncode") == 0 and st["pairs_rows"] else "NOT RUN / FAILED"
st["C"] = "NOT RUN (no C pipeline in repository)"
(R / "artifacts/readiness/P5_JAVA_STATUS.json").write_text(json.dumps(st, indent=1) + "\n"); print(json.dumps(st, indent=1))
