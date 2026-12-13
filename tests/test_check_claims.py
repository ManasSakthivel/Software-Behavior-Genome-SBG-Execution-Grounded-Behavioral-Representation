"""Tests for scripts/check_claims.py (C11), built on tests/fixtures/check_claims."""
import json
import pathlib
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_claims as cc  # noqa: E402

FIX = pathlib.Path(__file__).resolve().parent / "fixtures" / "check_claims"


@pytest.fixture
def repo(tmp_path):
    shutil.copytree(FIX, tmp_path / "r")
    r = tmp_path / "r"
    (r / "scripts").mkdir()
    shutil.move(str(r / "allowlist.txt"), str(r / "scripts" / "claims_allowlist.txt"))
    return r


def readme(repo, text):
    (repo / "README.md").write_text(text)


def test_fixture_passes(repo):
    res = cc.run(repo)
    assert res["ok"], res["failures"]
    assert res["pending_gate0"] == ["C2"]


def test_untraceable_decimal_fails(repo):
    readme(repo, "AUROC 0.898 on V10.\n")
    res = cc.run(repo)
    assert not res["ok"] and any("0.898" in f for f in res["failures"])


def test_printed_precision_rounding(repo):
    readme(repo, "AUROC 0.90 and 0.9 here.\n")
    assert cc.run(repo)["ok"]          # 0.897 rounds to 0.90 / 0.9
    readme(repo, "AUROC 0.89 here.\n")
    assert not cc.run(repo)["ok"]


def test_ci_pair_must_match_one_claim(repo):
    readme(repo, "x [0.863, 0.068]\n")      # endpoints exist, but not as a pair
    assert not cc.run(repo)["ok"]


def test_sign_matters(repo):
    readme(repo, "delta -0.006\n")
    assert not cc.run(repo)["ok"]
    readme(repo, "delta +0.006\n")
    assert cc.run(repo)["ok"]


def test_counts_next_to_metric_words(repo):
    readme(repo, "We use 640 pairs.\n")
    assert not cc.run(repo)["ok"]
    readme(repo, "We use 638 pairs and 19 programs.\n")
    assert cc.run(repo)["ok"]


def test_percentage_needs_claim(repo):
    readme(repo, "Holds in 77 % of sets.\n")
    assert not cc.run(repo)["ok"]


def test_allowlist_needs_reason_and_context(repo):
    readme(repo, "CPython 3.13 only.\n")
    assert cc.run(repo)["ok"]
    readme(repo, "Version 3.13 of something else.\n")      # context 'CPython' absent
    assert not cc.run(repo)["ok"]
    (repo / "scripts" / "claims_allowlist.txt").write_text("3.13 | CPython |\n")
    res = cc.run(repo)
    assert any("reason" in f for f in res["failures"])


def test_code_spans_and_urls_ignored(repo):
    readme(repo, "Run `make 12.5` see https://x.org/1.25 and ![i](a/9.99.png)\n")
    assert cc.run(repo)["ok"]


def test_withdrawn_block_exempt_only_when_marked(repo):
    readme(repo, "## Withdrawn claims\n\n- Reported 0.601 on 259 pairs (withdrawn).\n- Reported 0.777 here.\n")
    res = cc.run(repo)
    msgs = " ".join(res["failures"])
    assert "0.601" not in msgs and "0.777" in msgs


def test_source_hash_mismatch(repo):
    (repo / "artifacts" / "evidence.json").write_text(json.dumps({"h1": {"auroc": 0.5}}))
    res = cc.run(repo)
    assert any("sha256" in f for f in res["failures"])


def test_source_value_mismatch(repo):
    import hashlib
    p = repo / "artifacts" / "evidence.json"
    ev = json.loads(p.read_text())
    ev["h1"]["auroc"] = 0.9
    p.write_text(json.dumps(ev))
    claims = json.loads((repo / "claims.yaml").read_text())
    for c in claims["claims"]:
        c["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
    (repo / "claims.yaml").write_text(json.dumps(claims))
    res = cc.run(repo)
    assert any("C1" in f and "value" in f for f in res["failures"])


def test_missing_claims_file_fails(repo):
    (repo / "claims.yaml").unlink()
    assert not cc.run(repo)["ok"]


def test_claim_without_evidence_fails(repo):
    claims = json.loads((repo / "claims.yaml").read_text())
    claims["claims"][0]["source"] = None
    (repo / "claims.yaml").write_text(json.dumps(claims))
    assert any("no evidence" in f for f in cc.run(repo)["failures"])


def test_paper_scanned_archive_excluded(repo):
    (repo / "paper" / "archive").mkdir(parents=True)
    (repo / "paper" / "archive" / "old.md").write_text("AUROC 0.123\n")
    (repo / "paper" / "draft.md").write_text("AUROC 0.456\n")
    res = cc.run(repo)
    msgs = " ".join(res["failures"])
    assert "0.456" in msgs and "0.123" not in msgs


def test_cli_exit_codes_and_json(repo):
    script = ROOT / "scripts" / "check_claims.py"
    ok = subprocess.run([sys.executable, str(script), "--root", str(repo), "--json"],
                        capture_output=True, text=True)
    assert ok.returncode == 0 and json.loads(ok.stdout)["ok"] is True
    readme(repo, "AUROC 0.111\n")
    bad = subprocess.run([sys.executable, str(script), "--root", str(repo)],
                         capture_output=True, text=True)
    assert bad.returncode == 1 and "0.111" in bad.stdout


def _add_supporting(repo, **over):
    import hashlib
    cp = repo / "claims.yaml"
    d = json.loads(cp.read_text())
    ev = repo / "artifacts" / "evidence.json"
    sp = {"source": "artifacts/evidence.json", "json_path": "h1.auroc", "value": 0.897,
          "sha256": hashlib.sha256(ev.read_bytes()).hexdigest()}
    sp.update(over)
    d["claims"][0]["supporting"] = [sp]
    cp.write_text(json.dumps(d))


def test_supporting_value_makes_number_traceable(repo):
    d = json.loads((repo / "claims.yaml").read_text())
    d["claims"][0]["value"] = 0.5      # primary no longer prints 0.897; only the citation does
    d["claims"][0].pop("json_path"); d["claims"][0].pop("ci_json_path"); d["claims"][0]["ci"] = None
    (repo / "claims.yaml").write_text(json.dumps(d))
    _add_supporting(repo)
    readme(repo, "AUROC 0.897 on V10.\n")
    assert cc.run(repo)["ok"]


def test_supporting_wrong_value_fails(repo):
    _add_supporting(repo, value=0.123)
    res = cc.run(repo)
    assert not res["ok"] and any("supporting value" in f for f in res["failures"])


def test_supporting_bad_hash_or_path_fails(repo):
    _add_supporting(repo, sha256="0" * 64)
    assert any("supporting sha256" in f for f in cc.run(repo)["failures"])
    _add_supporting(repo, json_path="nope.key")
    assert any("supporting json_path" in f for f in cc.run(repo)["failures"])
