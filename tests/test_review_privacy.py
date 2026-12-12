"""review/privacy.py: nothing private may leave — every line of the diff (added, removed, context, paths) and every
whole file sent is scanned with the R5 patterns and with detect-secrets."""

from pathlib import Path

import pytest

from privacy import check_outgoing, private_hits, private_patterns, secret_hits

ENV = {"USERPROFILE": r"C:\Users\someone.HOST", "COMPUTERNAME": "HOST-PC"}
NO_CONFIG = {"PRIVATE_PATTERNS": ""}
PRIVATE = "C:/Users/someone.HOST/data"
DETECT_SECRETS = Path(__file__).resolve().parent.parent / ".venv" / "Scripts" / "detect-secrets.exe"


def diff(*body: str) -> str:
    return "\n".join(["diff --git a/a.py b/a.py", "--- a/a.py", "+++ b/a.py", "@@ -1,3 +1,3 @@", *body]) + "\n"


def test_hit_on_context_line():
    hits = private_hits(
        {"change.diff": diff(f" x = '{PRIVATE}'", "-y = 1", "+y = 2")}, private_patterns(ENV, NO_CONFIG)
    )
    assert hits == ["R5 change.diff:5"]


def test_hit_on_removed_line_and_path():
    text = diff(f"-x = '{PRIVATE}'", "+x = 1").replace("+++ b/a.py", "+++ b/HOST-PC/a.py")
    assert private_hits({"change.diff": text}, private_patterns(ENV, NO_CONFIG)) == [
        "R5 change.diff:3",
        "R5 change.diff:5",
    ]


def test_hit_in_whole_file():
    assert private_hits({"a.py": f"x = '{PRIVATE}'\n"}, private_patterns(ENV, NO_CONFIG)) == ["R5 a.py:1"]


def test_private_patterns_include_config():
    assert r"secret\.host" in private_patterns(ENV, {"PRIVATE_PATTERNS": r"secret\.host"})


def test_clean_change_no_hits(tmp_path: Path):
    (tmp_path / "a.py").write_text("y = 2\n", encoding="utf-8")
    scratch = tmp_path / "scan"
    scratch.mkdir()
    assert check_outgoing(diff("-y = 1", "+y = 2"), {"a.py": "y = 2\n"}, tmp_path, scratch, ENV, NO_CONFIG) == []


@pytest.mark.skipif(not DETECT_SECRETS.is_file(), reason="detect-secrets not installed in .venv")
def test_secret_hits_finds_a_key(tmp_path: Path):
    key = "AKIA" + "QWERTYUIOPASDFGH"  # an AWS access key shape, built here so this file holds no key
    (tmp_path / "a.py").write_text(f"k = '{key}'\n", encoding="utf-8")
    assert secret_hits(tmp_path, ["a.py"]) == ["a.py:1: AWS Access Key"]


@pytest.mark.skipif(not DETECT_SECRETS.is_file(), reason="detect-secrets not installed in .venv")
def test_check_outgoing_scans_the_diff_for_secrets(tmp_path: Path):
    key = "AKIA" + "QWERTYUIOPASDFGH"
    hits = check_outgoing(diff(f"+k = '{key}'"), {}, tmp_path, tmp_path, ENV, NO_CONFIG)
    assert hits == ["change.diff:5: AWS Access Key"]


def test_file_named_change_diff_does_not_hide_the_diff(tmp_path: Path):
    """A changed file named change.diff must not replace the diff in the R5 scan."""
    (tmp_path / "change.diff").write_text("clean\n", encoding="utf-8")
    scratch = tmp_path / "scan"
    scratch.mkdir()
    hits = check_outgoing(
        diff(f"-x = '{PRIVATE}'", "+x = 1"), {"change.diff": "clean\n"}, tmp_path, scratch, ENV, NO_CONFIG
    )
    assert "R5 change.diff:5" in hits
