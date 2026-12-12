"""Forbidden-claim enforcement in scripts/check_claims.py."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import check_claims as cc  # noqa: E402


def scan(tmp_path, text, extra=()):
    (tmp_path / "README.md").write_text(text)
    return cc.scan_forbidden(tmp_path, [tmp_path / "README.md"], list(extra))


@pytest.mark.parametrize("text", [
    "SBG is a novel approach.",
    "This is the first execution-based tool.",
    "SBG shows a gain beyond execution statistics.",
    "The null result shows equivalence.",
    "SBG offers real-bug detection.",
    "SBG detects real bugs.",
    "It generalises to independent software.",
    "V6 outperforms V5.",
    "Improves developer productivity.",
    "Also works on COBOL.",
    "SBG outperforms output differential testing.",
    "Gives full recovery of the claim.",
    "The paper is ready for submission.",
    "The result is validated.",
])
def test_forbidden_phrase_detected(tmp_path, text):
    assert scan(tmp_path, text), text


@pytest.mark.parametrize("text", [
    "The H4 null does not show equivalence.",
    "SBG does not detect real bugs.",
    "The work is not ready for submission.",
    "QuixBugs (real bugs) scores 0.388.",
    "Validation split is used for model selection.",
    "The first 100 lines of the file.",
])
def test_innocent_text_not_flagged(tmp_path, text):
    assert not scan(tmp_path, text), text


def test_fence_exempts_block(tmp_path):
    text = ("<!-- FORBIDDEN-LIST-BEGIN -->\n- novel\n- ready for submission\n"
            "<!-- FORBIDDEN-LIST-END -->\nThis is novel.\n")
    hits = scan(tmp_path, text)
    assert [h["line"] for h in hits] == [5]


def test_withdrawn_section_only_marked_blocks(tmp_path):
    text = ("## Withdrawn claims\n\n- It was validated (withdrawn).\n- It was validated.\n\n"
            "## Other\nvalidated\n")
    assert [h["line"] for h in scan(tmp_path, text)] == [4, 7]


def test_yaml_forbidden_text_used(tmp_path):
    assert scan(tmp_path, "We claim magic transfer.", ["magic transfer"])


def test_archive_excluded_from_files(tmp_path):
    (tmp_path / "paper" / "archive").mkdir(parents=True)
    (tmp_path / "paper" / "archive" / "a.md").write_text("novel")
    (tmp_path / "README.md").write_text("ok")
    assert [p.name for p in cc.document_files(tmp_path)] == ["README.md"]
