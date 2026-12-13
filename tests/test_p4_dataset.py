"""Phase 4 dataset invariants for benchmark/independent (static; executes nothing from the dataset)."""
import ast
import csv
import hashlib
import json
import pathlib
import sys
import collections

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
IND = REPO / "benchmark" / "independent"
FORBIDDEN_KEYS = {"sbg_v5", "sbg_v3", "sbg_v6", "auroc", "exception_fraction", "call_count", "coverage_size", "static_ast"}


def jl(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


@pytest.mark.skipif(sys.version_info < (3, 13), reason='independent-set programs target CPython 3.13; run in the 3.13 container')
def test_pairs_labels_consistent():
    pairs, labels = jl(IND / "pairs.jsonl"), {l["pair_id"]: l for l in jl(IND / "labels.jsonl")}
    assert len(pairs) == len(labels) > 0
    for p in pairs:
        assert labels[p["pair_id"]]["label"] == p["semantic_relation"] == p["expected_label"]
        assert (REPO / p["base_path"]).exists() and (REPO / p["variant_path"]).exists()
        ast.parse((REPO / p["variant_path"]).read_text())
        l = labels[p["pair_id"]]
        if p["semantic_relation"] == "CHANGED":
            assert l["n_b1_inputs_differing"] >= 1
        else:
            assert l["b1_diff_input_indices"] == [] and l["b2_diff_input_indices"] == []


def test_matched_sets_complete():
    pairs = {p["pair_id"]: p for p in jl(IND / "pairs.jsonl")}
    for p in pairs.values():
        if p["stratum"] == "S1":
            m = pairs[p["matched_pair_id"]]
            assert m["matched_pair_id"] == p["pair_id"] and {p["semantic_relation"], m["semantic_relation"]} == {"EQUIVALENT", "CHANGED"}
            assert p["base_id"] == m["base_id"]


def test_provenance_complete_and_hashes():
    rows = list(csv.DictReader(open(IND / "PROVENANCE.csv")))
    assert 30 <= len(rows) <= 60
    for r in rows:
        assert r["spdx_id"] in {"MIT", "BSD-3-Clause", "BSD-2-Clause", "Apache-2.0", "PSF-2.0", "CC0-1.0", "Unlicense"}
        assert all(r[k] for k in ("repo_url", "commit_sha", "repo_path", "license", "retrieval_date", "sha256", "authors_git_log_oldest_first"))
        assert hashlib.sha256((IND / "base" / f"{r['base_id']}.py").read_bytes()).hexdigest() == r["sha256"]


def test_exclusion_log_has_rule_for_every_row():
    rows = list(csv.DictReader(open(IND / "EXCLUSION_LOG.csv")))
    assert rows and all(r["rule"] for r in rows)


def test_no_predictor_score_in_new_data():
    for p in list(IND.rglob("*.json")) + list(IND.rglob("*.jsonl")):
        if "oracle_records" in p.name:
            continue
        text = p.read_text()
        for k in FORBIDDEN_KEYS:
            assert f'"{k}"' not in text, (p, k)
    out = REPO / "artifacts" / "independent"
    assert not out.exists() or not [x for x in out.iterdir() if x.name != ".gitkeep"]
