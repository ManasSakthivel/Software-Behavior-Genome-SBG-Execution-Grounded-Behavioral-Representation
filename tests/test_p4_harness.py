"""Phase 4 harness tests: refusal paths and a dry-run reproduction on EXISTING V10 data only (no tracer, no new-data scoring)."""
import json
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "experiments" / "readiness"))
import p4_score_independent as h          # noqa: E402
import p4_freeze_manifest as fm           # noqa: E402


def test_score_refuses_without_confirm_flag():
    with pytest.raises(SystemExit) as ei:
        h.main(["--score"])
    assert "confirm-frozen-run" in str(ei.value)


def test_score_refuses_outside_container_without_allow_host(monkeypatch):
    monkeypatch.setattr(pathlib.Path, "exists", lambda self: False)
    with pytest.raises(SystemExit) as ei:
        h.main(["--score", "--confirm-frozen-run"])
    assert "container" in str(ei.value)


def test_score_refuses_on_manifest_mismatch(monkeypatch):
    monkeypatch.setattr(fm, "verify", lambda quiet=False: ["dataset_files: hash differs: x"])
    with pytest.raises(SystemExit) as ei:
        h.main(["--score", "--confirm-frozen-run", "--allow-host"])
    assert "mismatch" in str(ei.value).lower()


def test_worker_mode_is_internal(monkeypatch):
    monkeypatch.delenv("P4_FROZEN_WORKER", raising=False)
    with pytest.raises(SystemExit):
        h.main(["--worker", "anything"])


def test_tie_variants_ordering():
    s, y = [0, 0, 1, 0], [1, 0, 1, 0]
    p, a, o = (h.auroc_ties(s, y, m) for m in ("pessimistic", "average", "optimistic"))
    assert p <= a <= o and a == h.auroc(s, y)


def test_dry_run_reproduces_frozen_v10(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "DRYRUN_OUT", tmp_path / "dry.json")
    res = h.dry_run_v10()
    assert res["dry_run_check"]["mismatches"] == []
    assert res["dry_run_check"]["reproduces_frozen_0.897_at_3dp"] is True
    assert res["predictors"]["sbg_v5"]["auroc"] == pytest.approx(0.896768)
