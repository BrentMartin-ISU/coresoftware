"""hooks/secrets_hook.py: detect-secrets on staged files, with dev-tools' .secrets.baseline as the list of accepted
false positives (matched by the secret's hash, so moving a line or a file does not matter)."""

import json
import subprocess
from pathlib import Path

import secrets_hook

DEVTOOLS = Path(__file__).resolve().parent.parent


def result(path: str, kind: str, line: int, hashed: str) -> dict:
    return {path: [{"type": kind, "filename": path, "hashed_secret": hashed, "line_number": line}]}


def test_findings_reported():
    lines = secrets_hook.findings({"results": result("a.py", "AWS Access Key", 3, "h1")}, allowed=set())
    assert lines == ["a.py:3: AWS Access Key"]


def test_allowed_hash_skipped():
    assert secrets_hook.findings({"results": result("a.py", "Hex High Entropy String", 3, "h1")}, allowed={"h1"}) == []


def test_allowed_hashes_read_from_baseline(tmp_path):
    base = tmp_path / "b.json"
    base.write_text(json.dumps({"results": result("x.cc", "Hex High Entropy String", 9, "h2")}))
    assert secrets_hook.allowed(base) == {"h2"}


def test_missing_baseline_allows_nothing(tmp_path):
    assert secrets_hook.allowed(tmp_path / "none.json") == set()


def test_devtools_has_no_unlisted_secret():
    """Every finding in dev-tools' own files is in the baseline (keeps the list current)."""
    files = subprocess.run(["git", "ls-files"], cwd=DEVTOOLS, capture_output=True, text=True, check=True).stdout.split()
    assert secrets_hook.main(["scan", *files], cwd=DEVTOOLS) == 0


def test_allow_adds_findings_then_scan_passes(tmp_path, monkeypatch):
    monkeypatch.setattr(secrets_hook, "BASELINE", tmp_path / ".secrets.baseline")
    report = {"version": "1.5.0", "plugins_used": [], "filters_used": [], "results": result("a\\b.py", "X", 1, "h3")}
    monkeypatch.setattr(secrets_hook, "scan", lambda files, cwd: report)
    assert secrets_hook.main(["scan", "a/b.py"]) == 1
    assert secrets_hook.main(["allow", "a/b.py"]) == 0
    assert list(json.loads(secrets_hook.BASELINE.read_text(encoding="utf-8"))["results"]) == ["a/b.py"]
    assert secrets_hook.main(["scan", "a/b.py"]) == 0
