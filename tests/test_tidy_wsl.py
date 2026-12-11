"""tidy/tidy.py for real: WSL, the sPHENIX stack from CVMFS, a shared clone of ../coresoftware. Slow (minutes)."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tidy import parse_diagnostics

pytestmark = pytest.mark.slow

DEVTOOLS = Path(__file__).resolve().parent.parent
CORESOFTWARE = DEVTOOLS.parent / "coresoftware"
DST = "offline/packages/KFParticle_sPHENIX/KFParticle_DST.cc"


def to_wsl(p: Path) -> str:
    drive, rest = p.resolve().as_posix().split(":", 1)
    return f"/mnt/{drive.lower()}{rest}"


@pytest.fixture(scope="module")
def clone(tmp_path_factory) -> Path:
    repo = tmp_path_factory.mktemp("tidy-clone")
    subprocess.run(["git", "clone", "-q", "-c", "core.autocrlf=false", "--shared", str(CORESOFTWARE), str(repo)], check=True, timeout=300)
    return repo


def tidy_json(repo: Path, *files: str) -> dict:
    p = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--cd", str(repo), "--", "python3",
                        to_wsl(DEVTOOLS / "tidy" / "tidy.py"), "--json", *files],
                       capture_output=True, text=True, timeout=600)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)


def key(d) -> tuple:
    return (d["path"], d["line"], tuple(d["checks"])) if isinstance(d, dict) else (d.path, d.line, d.checks)


def test_same_findings_as_run_tidy(clone):
    """Parity with the bash runner it replaces (deleted with run_tidy.sh once it has passed)."""
    new = {key(d) for d in tidy_json(clone, DST)["diagnostics"]}
    git_bash = next(b for b in (d / "bin" / "bash.exe" for d in Path(shutil.which("git")).resolve().parents)
                    if b.is_file())  # Git for Windows' bash (not WSL's bash.exe in System32)
    subprocess.run([str(git_bash), str(DEVTOOLS / "tidy" / "run_tidy.sh"), DST], cwd=clone, check=True,
                   env={**os.environ, "CORESOFTWARE": clone.as_posix()}, capture_output=True,
                   timeout=600)
    log = (DEVTOOLS / "tidy" / "logs" / "KFParticle_DST.cc.log").read_text(errors="replace")
    old = {key(d) for d in parse_diagnostics(log, to_wsl(clone))}
    assert new == old and new


def test_deletion_breaks_compile(clone):
    path = clone / DST
    original = path.read_bytes()
    try:
        # a deletion-only change: no added line, yet unchanged lines no longer compile
        path.write_bytes(b"".join(row for row in original.splitlines(True) if not row.startswith(b"#include")))
        errors = [d for d in tidy_json(clone, DST)["diagnostics"] if d["level"] == "error"]
        assert any(d["path"] == DST for d in errors)
    finally:
        path.write_bytes(original)
