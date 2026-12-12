"""ruff (lint + format) and pip-audit for dev-tools' own Python: the config, the hook scripts, and a clean repo."""

import json
import re
import subprocess
import tomllib
from pathlib import Path

import pip_audit_check

DEVTOOLS = Path(__file__).resolve().parent.parent
RUFF = DEVTOOLS / ".venv" / "Scripts" / "ruff.exe"
CODE = ["hooks", "tidy", "kfpcheck", "tests"]


def test_ruff_config():
    cfg = tomllib.loads((DEVTOOLS / "ruff.toml").read_text(encoding="utf-8"))
    assert cfg["line-length"] == 120 and cfg["target-version"] == "py312"
    assert cfg["lint"]["select"] == ["F", "B", "I", "RUF059"]


def test_repo_passes_ruff_check():
    p = subprocess.run([str(RUFF), "check", "--no-cache", *CODE], cwd=DEVTOOLS, capture_output=True, text=True)
    assert p.returncode == 0, p.stdout[-3000:]


def test_repo_is_ruff_formatted():
    p = subprocess.run(
        [str(RUFF), "format", "--no-cache", "--check", *CODE], cwd=DEVTOOLS, capture_output=True, text=True
    )
    assert p.returncode == 0, p.stdout[-3000:]


def report(*packages: dict) -> str:
    return json.dumps({"dependencies": list(packages), "fixes": []})


def test_audit_clean():
    code, lines = pip_audit_check.classify(report({"name": "a", "version": "1", "vulns": []}))
    assert code == 0 and lines == []


def test_audit_vulnerable_refused():
    vuln = {"id": "PYSEC-1", "fix_versions": ["2.0"], "aliases": [], "description": "bad"}
    code, lines = pip_audit_check.classify(report({"name": "a", "version": "1", "vulns": [vuln]}))
    assert code == 1 and lines == ["pip-audit: a 1: PYSEC-1 (fixed in 2.0)"]


def test_audit_unreachable_warns_only():
    code, lines = pip_audit_check.classify("")
    assert code == 0 and lines == ["pip-audit: WARNING no result (offline?), dependencies not checked"]


def test_audit_skipped_package_warns():
    code, lines = pip_audit_check.classify(report({"name": "a", "skip_reason": "not on PyPI"}))
    assert code == 0 and lines == ["pip-audit: WARNING a not checked: not on PyPI"]


def test_venv_has_only_pinned_packages():
    """Nothing in .venv that requirements-hooks.txt doesn't pin: installed-but-unused tools show up here."""

    def norm(name: str) -> str:
        return re.sub(r"[-_.]+", "-", name).lower()

    req = (DEVTOOLS / "requirements-hooks.txt").read_text(encoding="utf-8").splitlines()
    pinned = {norm(line.split("==")[0]) for line in req if line and not line.startswith("#")}
    site = DEVTOOLS / ".venv" / "Lib" / "site-packages"
    installed = {norm(d.name.split("-")[0]) for d in site.glob("*.dist-info")}
    assert installed - pinned == set()
