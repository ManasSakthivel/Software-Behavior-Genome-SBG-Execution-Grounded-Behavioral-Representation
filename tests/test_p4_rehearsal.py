"""Phase 4 Amendment 1 tests: rehearsal isolation, crash rule, forest export, manifest environment rules.  Run in the container (never the full suite on macOS system python)."""
import json
import os
import pathlib
import platform
import sys

import pytest

if sys.version_info < (3, 13):
    pytest.skip('independent-set programs target CPython 3.13; run in the 3.13 container', allow_module_level=True)

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "experiments" / "readiness"))
import p4_score_independent as h          # noqa: E402
import p4_freeze_manifest as fm           # noqa: E402
import p4_forest_predict as fp            # noqa: E402

REAL_OUT = REPO / "artifacts" / "independent"


def test_artifacts_independent_absent_at_start():
    assert not REAL_OUT.exists() or not any(REAL_OUT.iterdir())


@pytest.mark.parametrize("sub", ["", "x", "x/y"])
def test_rehearsal_refuses_frozen_dir_and_inside(sub):
    d = REAL_OUT / sub if sub else REAL_OUT
    with pytest.raises(SystemExit) as ei:
        h.main(["--rehearsal", "--rehearsal-dir", str(d)])
    assert "never write into artifacts/independent" in str(ei.value)
    assert not REAL_OUT.exists()


def test_rehearsal_refuses_symlink_into_frozen_dir(tmp_path):
    link = tmp_path / "lnk"
    link.symlink_to(REAL_OUT)
    with pytest.raises(SystemExit):
        h.main(["--rehearsal", "--rehearsal-dir", str(link)])
    assert not REAL_OUT.exists()


def test_rehearsal_refuses_with_patched_frozen_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "FROZEN_OUTDIR", tmp_path / "fz")
    with pytest.raises(SystemExit):
        h.main(["--rehearsal", "--rehearsal-dir", str(tmp_path / "fz" / "a")])
    assert not (tmp_path / "fz").exists()


def test_guards_both_directions(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "FROZEN_OUTDIR", tmp_path / "fz")
    with pytest.raises(SystemExit):
        h.check_writable(tmp_path / "fz" / "f.json", True)
    with pytest.raises(SystemExit):
        h.check_writable(tmp_path / "elsewhere.json", False)
    h.check_writable(tmp_path / "elsewhere.json", True)
    h.check_writable(tmp_path / "fz" / "f.json", False)
    h._MODE["rehearsal"] = True
    with pytest.raises(SystemExit):
        h.guarded_write(tmp_path / "fz" / "f.json", "x")
    assert not (tmp_path / "fz").exists()


def test_rehearsal_cannot_combine_with_score():
    with pytest.raises(SystemExit):
        h.main(["--rehearsal", "--score", "--confirm-frozen-run"])


def test_fixture_matches_stated_rule():
    fx = json.loads(h.FIXTURE.read_text())
    assert fx == h.fixture_from_rule()
    assert len(fx["base_ids"]) == 5 and fx["base_ids"] == sorted(fx["base_ids"])


def test_full_rehearsal_pipeline(tmp_path):
    out = tmp_path / "reh"
    rec = h.rehearsal(type("A", (), {"rehearsal_dir": str(out), "workers": 2})())
    assert not REAL_OUT.exists()
    assert {p.name for p in out.iterdir()} == {"fixture_pairs.jsonl", "pairs_independent_v6exp.jsonl", "INDEPENDENT_EVALUATION.json", "RUN_RECORD.json", "REHEARSAL_RECORD.json"}
    ev = json.loads((out / "INDEPENDENT_EVALUATION.json").read_text())
    assert ev["status"].startswith("REHEARSAL") and ev["n_programs"] == 5
    for k in ("RF_X", "RF_EX", "trace_hash_differs", "trace_hash_alpha_differs"):
        assert k in ev["predictors"]
    a1 = ev["amendment1_pre_stated"]
    assert "edit_minus_sbg_v5" in a1["paired_concordance_deltas"] and "trace_hash_differs" in a1["co_primary_matched_concordance"]
    assert rec["trace_hash_missing_on_evaluated_rows"] == 0 and rec["has_amendment1_block"]
    assert rec["evaluated_flag_mismatches_vs_frozen_v10"] == 0
    assert json.loads((out / "RUN_RECORD.json").read_text())["rehearsal"] is True


def test_rehearsal_refuses_nonempty_dir(tmp_path):
    (tmp_path / "f").write_text("x")
    with pytest.raises(SystemExit):
        h.main(["--rehearsal", "--rehearsal-dir", str(tmp_path)])


def test_forest_export_matches_record_and_predicts():
    rec = json.loads((REPO / "artifacts/readiness/P4_FOREST_EXPORT.json").read_text())
    assert fm.sha(h.FOREST) == rec["forest_json_sha256"]
    for v in rec["forests"].values():
        assert v["max_abs_diff_proba"] == 0.0 and v["n_bitwise_identical"] == v["n_v10_pairs_checked"] and v["chosen_matches_p2_1"]
    forest = h.load_forest()["forests"]["RF_X"]
    p = fp.forest_p1(forest, [0.0, 10.0, 5.0])
    assert 0.0 <= p <= 1.0


def test_forest_module_is_stdlib_only():
    src = (REPO / "experiments/readiness/p4_forest_predict.py").read_text()
    assert "import struct" in src and "numpy" not in src.replace("No numpy", "") and "import sklearn" not in src


def test_trace_hash_properties():
    a = [{"event_type": "call", "function_name": "f", "depth": 1}, {"event_type": "return", "function_name": "f", "depth": 1}]
    b = [{"event_type": "call", "function_name": "g", "depth": 1}, {"event_type": "return", "function_name": "g", "depth": 1}]
    ha, hb = h.event_hashes(a), h.event_hashes(b)
    assert ha["raw"] != hb["raw"] and ha["alpha"] == hb["alpha"]
    assert h.event_hashes(a) == ha


def _fake_manifest(tmp_path, monkeypatch, py):
    m = tmp_path / "m.json"
    m.write_text(json.dumps({"environment": {"interpreter_version": py, "image_digest": "sha256:" + "0" * 64}}))
    monkeypatch.setattr(fm, "MANIFEST", m)
    monkeypatch.setattr(fm, "verify", lambda quiet=False: [])
    monkeypatch.setattr(h, "FROZEN_OUTDIR", tmp_path / "fz")
    monkeypatch.setattr(h, "IND", REPO / "benchmark" / "independent")


def _args(**k):
    return type("A", (), {"confirm_frozen_run": True, "allow_host": True, "workers": 1, **k})()


def test_crash_before_any_file_leaves_dir_empty(tmp_path, monkeypatch):
    _fake_manifest(tmp_path, monkeypatch, platform.python_version())
    monkeypatch.setattr(h, "run_pipeline", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    with pytest.raises(RuntimeError):
        h.frozen_run(_args())
    assert list((tmp_path / "fz").iterdir()) == []                      # fix-and-rerun stays possible


def test_crash_after_a_score_file_blocks_rerun(tmp_path, monkeypatch):
    _fake_manifest(tmp_path, monkeypatch, platform.python_version())

    def partial(outdir, *a, **k):
        h._MODE["rehearsal"] = False
        h.guarded_write(outdir / "pairs_independent_v6exp.jsonl", "{}\n")
        raise RuntimeError("late crash")
    monkeypatch.setattr(h, "run_pipeline", partial)
    with pytest.raises(RuntimeError):
        h.frozen_run(_args())
    assert (tmp_path / "fz" / "RUN_ERROR.json").exists()
    with pytest.raises(SystemExit) as ei:                              # the rerun is refused
        h.frozen_run(_args())
    assert "not empty" in str(ei.value)


def test_interpreter_mismatch_refused(tmp_path, monkeypatch):
    _fake_manifest(tmp_path, monkeypatch, "3.0.0")
    with pytest.raises(SystemExit) as ei:
        h.frozen_run(_args())
    assert "interpreter" in str(ei.value)
    assert not (tmp_path / "fz").exists()


def test_manifest_environment_rules(monkeypatch):
    assert fm.check_env(None) and fm.check_env({}) and fm.check_env({"image_digest": "9c453e006918", "interpreter_version": "3.13.18"})
    assert fm.check_env({"image_digest": "sha256:" + "a" * 64, "interpreter_version": "3.13.18"}) == []
    with pytest.raises(SystemExit):
        fm.build({"image_digest": "", "interpreter_version": ""})
