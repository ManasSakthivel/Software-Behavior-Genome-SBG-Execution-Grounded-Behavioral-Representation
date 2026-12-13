#!/usr/bin/env python3
"""Phase 4 freeze manifest for the independent evaluation: build and re-verify.

    python3 experiments/readiness/p4_freeze_manifest.py build --image-digest sha256:<64 hex> --interpreter-version 3.13.x   # or --env-file env.json with those two keys
                                                              # writes benchmark/independent/FREEZE_MANIFEST.json (refuses once a scored file exists)
    python3 experiments/readiness/p4_freeze_manifest.py verify    # exit 0 iff every recorded sha256 still matches and no dataset file was added/removed

The manifest holds the sha256 of: the preregistration plan; every file under benchmark/independent (programs, variants, pairs, labels,
provenance, exclusion and oracle logs); the 18 files frozen in reports/readiness/hashes_start.json (expected AND actual must agree);
the scoring harness and the Phase-4 build scripts; the frozen harness dependencies (sbg/, experiments/final/*, benchmark transformers).
Amendment 1 adds: the environment files (Containerfile, REPRODUCE.md), the exported forests (FOREST_RF.json), the rehearsal fixture list, and an `environment`
record (image digest, interpreter version; read from arguments or a JSON file, no network).  `verify` FAILS when any of these is missing or malformed.
No score of any predictor is stored anywhere in it.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
import platform
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
IND = REPO / "benchmark" / "independent"
MANIFEST = IND / "FREEZE_MANIFEST.json"
SCORED_DIR = REPO / "artifacts" / "independent"
PLAN = "docs/current/EVALUATION_PLAN_INDEPENDENT.md"
HARNESS = "experiments/readiness/p4_score_independent.py"
BUILD_SCRIPTS = ["experiments/readiness/p4_select_programs.py", "experiments/readiness/p4_build_variants.py", "experiments/readiness/p4_oracle.py",
                 "experiments/readiness/p4_freeze_manifest.py", "experiments/readiness/p4_edit_size_overlap.py", "experiments/readiness/p4_label_audit_sample.py",
                 "experiments/readiness/p4_mde.py", "experiments/readiness/p4_forest_predict.py", "experiments/readiness/p4_export_forest.py",
                 "tests/test_p4_harness.py", "tests/test_p4_dataset.py", "tests/test_p4_rehearsal.py"]
EXTRA_FILES = ["Containerfile", "REPRODUCE.md", "benchmark/independent/FOREST_RF.json", "benchmark/independent/REHEARSAL_FIXTURE.json"]
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
PY_RE = re.compile(r"^3\.\d+\.\d+$")
FINAL_DEPS = ["extraction", "score_v6_experimental", "evaluate_v4_dev", "evaluate_v9", "evaluate_v10", "fit_weights", "edit_size_analysis",
              "static_baselines", "entry_policy", "protocol"]
LABEL_FILES = ["benchmark/independent/labels.jsonl", "benchmark/independent/oracle/oracle_records.jsonl", "benchmark/independent/pairs.jsonl"]


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "MISSING"


def tree(rel_dir: str, pattern: str = "*.py"):
    return sorted(str(p.relative_to(REPO)) for p in (REPO / rel_dir).rglob(pattern) if "__pycache__" not in p.parts)


def collect() -> dict:
    ds = sorted(str(p.relative_to(REPO)) for p in IND.rglob("*") if p.is_file() and p.name != "FREEZE_MANIFEST.json" and "__pycache__" not in p.parts
                and p.name != ".DS_Store")
    frozen = json.loads((REPO / "reports/readiness/hashes_start.json").read_text())
    deps = sorted(set(tree("sbg") + [f"experiments/final/{n}.py" for n in FINAL_DEPS] + tree("benchmark/transformations")
                      + ["benchmark/scripts/generate_v8_dataset.py", "benchmark/scripts/generate_v9_composed.py", "benchmark/scripts/validate_fresh_program.py"]))
    return {
        "plan": {PLAN: sha(REPO / PLAN)},
        "dataset_files": {p: sha(REPO / p) for p in ds},
        "extra_files": {p: sha(REPO / p) if (REPO / p).is_file() else None for p in EXTRA_FILES},
        "label_files": {p: sha(REPO / p) for p in LABEL_FILES},
        "frozen_18": {k: {"expected_sha256_hashes_start": v["expected"], "actual_sha256": sha(REPO / k), "match": v["expected"] == sha(REPO / k)} for k, v in frozen.items()},
        "harness": {HARNESS: sha(REPO / HARNESS)},
        "build_scripts_and_tests": {p: sha(REPO / p) for p in BUILD_SCRIPTS},
        "frozen_harness_dependencies": {p: sha(REPO / p) for p in deps},
    }


def check_env(env) -> list:
    bad = []
    if not isinstance(env, dict):
        return ["environment: missing"]
    if not DIGEST_RE.match(str(env.get("image_digest", ""))):
        bad.append("environment: image_digest missing or not 'sha256:<64 hex>'")
    if not PY_RE.match(str(env.get("interpreter_version", ""))):
        bad.append("environment: interpreter_version missing or not 3.x.y")
    return bad


def build(env=None):
    bad_env = check_env(env)
    if bad_env:
        raise SystemExit("REFUSED: " + "; ".join(bad_env))
    if SCORED_DIR.exists() and any(SCORED_DIR.iterdir()):
        raise SystemExit("REFUSED: artifacts/independent is not empty (frozen run already started); the manifest can no longer be rebuilt")
    body = collect()
    missing = [k for k, v in body["extra_files"].items() if v is None]
    if missing:
        raise SystemExit(f"REFUSED: required extra files missing: {missing}")
    bad = [k for k, v in body["frozen_18"].items() if not v["match"]]
    if bad:
        raise SystemExit(f"REFUSED: frozen files differ from reports/readiness/hashes_start.json: {bad}")
    doc = {"artifact": "P4_FREEZE_MANIFEST", "generated": datetime.date.today().isoformat(),
           "generated_by": "experiments/readiness/p4_freeze_manifest.py build", "python": platform.python_version(),
           "contains_predictor_scores": False, "environment": env, "n_dataset_files": len(body["dataset_files"]),
           "note": "re-verify with: python3 experiments/readiness/p4_freeze_manifest.py verify", **body}
    MANIFEST.write_text(json.dumps(doc, indent=1, sort_keys=False) + "\n")
    print("wrote", MANIFEST.relative_to(REPO), "dataset files:", len(body["dataset_files"]))


def verify(quiet: bool = False) -> list:
    """Return the list of mismatch descriptions (empty list == manifest verified)."""
    if not MANIFEST.exists():
        return ["FREEZE_MANIFEST.json missing"]
    rec = json.loads(MANIFEST.read_text())
    now = collect()
    bad = check_env(rec.get("environment"))
    for k, v in now["extra_files"].items():
        if v is None:
            bad.append(f"extra_files: file missing now: {k}")
    if "extra_files" not in rec:
        bad.append("extra_files: section missing from manifest (manifest predates Amendment 1)")
    for section in ("plan", "dataset_files", "extra_files", "label_files", "harness", "build_scripts_and_tests", "frozen_harness_dependencies"):
        if section not in rec:
            continue
        want, have = rec[section], now[section]
        for k in sorted(set(want) | set(have)):
            if k not in have:
                bad.append(f"{section}: missing now: {k}")
            elif k not in want:
                bad.append(f"{section}: not in manifest: {k}")
            elif want[k] != have[k]:
                bad.append(f"{section}: hash differs: {k}")
    for k, v in rec["frozen_18"].items():
        cur = now["frozen_18"].get(k)
        if cur is None or cur["actual_sha256"] != v["actual_sha256"] or not cur["match"]:
            bad.append(f"frozen_18: {k}")
    if not quiet:
        print("MANIFEST VERIFIED" if not bad else "MANIFEST MISMATCH:\n  " + "\n  ".join(bad[:40]))
    return bad


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if cmd == "build":
        import argparse
        ap = argparse.ArgumentParser()
        ap.add_argument("cmd")
        ap.add_argument("--image-digest")
        ap.add_argument("--interpreter-version")
        ap.add_argument("--env-file")
        a = ap.parse_args()
        env = json.loads(pathlib.Path(a.env_file).read_text()) if a.env_file else {}
        env = {"image_digest": a.image_digest or env.get("image_digest"), "interpreter_version": a.interpreter_version or env.get("interpreter_version")}
        build(env)
    else:
        sys.exit(1 if verify() else 0)
