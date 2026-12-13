"""review/coderabbit.py: the command line and the --agent NDJSON parser. Also: no saved output holds this machine's
user folder or computer name."""

import os
import re
from pathlib import Path

import coderabbit
from rules import machine_patterns

FIXTURES = Path(__file__).resolve().parent / "review_fixtures"


def test_command_flags():
    assert coderabbit.command(Path("cr.exe"))[1:] == ["review", "--uncommitted", "--fresh", "--agent"]


def test_parse_trial_output():
    r = coderabbit.parse((FIXTURES / "coderabbit.ndjson").read_text(encoding="utf-8"))
    assert (r.reviewer, r.status, r.vendors) == ("coderabbit", "ok", "OpenAI, Anthropic")
    got = [(f.id, f.severity, f.file, f.line) for f in r.findings]
    assert got == [
        ("coderabbit-1", "unverified", "tests/test_python_tools.py", 66),
        ("coderabbit-2", "major", "kfpcheck/tests/test_status.py", 122),
        ("coderabbit-3", "minor", "kfpcheck/status.py", 148),
    ]
    assert r.findings[1].title == "Add `inventory` to the real-status assertion."
    assert not r.findings[0].title.startswith("Unverified")  # the concern's own bold line, not the banner
    assert "apt-mark showmanual" in r.findings[2].detail


def test_parse_finding_without_title_or_comment():
    # an empty comment used to raise IndexError, and the run lost every finding as "failed"
    r = coderabbit.parse('{"type": "finding", "fileName": "a.py", "startLine": 3, "comment": ""}\n{"type": "complete"}')
    assert r.status == "ok"
    assert [(f.file, f.title) for f in r.findings] == [("a.py", "")]


def test_parse_no_complete_line():
    text = (FIXTURES / "coderabbit.ndjson").read_text(encoding="utf-8")
    r = coderabbit.parse("\n".join(x for x in text.splitlines() if '"complete"' not in x))
    assert r.status == "failed"
    assert "no complete line" in r.note


def test_parse_quota():
    r = coderabbit.parse((FIXTURES / "coderabbit-quota.ndjson").read_text(encoding="utf-8"))
    assert r.status == "quota"
    assert "Rate limit" in r.note


def test_fixtures_scrubbed():
    patterns = machine_patterns(os.environ)
    assert patterns  # an empty list would make the regex match everything
    combined = re.compile("|".join(f"(?:{p})" for p in patterns))
    for f in FIXTURES.iterdir():
        assert not combined.search(f.read_text(encoding="utf-8", errors="replace")), f.name
