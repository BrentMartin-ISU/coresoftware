"""tidy/tidy.py for real: WSL, the sPHENIX stack from CVMFS, a shared clone of ../coresoftware. Slow (minutes)."""

import json
import subprocess
from pathlib import Path

import pytest

from devtools_config import distro, load_config

pytestmark = pytest.mark.slow

DEVTOOLS = Path(__file__).resolve().parent.parent
DISTRO = distro(load_config())
CORESOFTWARE = DEVTOOLS.parent / "coresoftware"
DST = "offline/packages/KFParticle_sPHENIX/KFParticle_DST.cc"


def to_wsl(p: Path) -> str:
    drive, rest = p.resolve().as_posix().split(":", 1)
    return f"/mnt/{drive.lower()}{rest}"


@pytest.fixture(scope="module")
def clone(tmp_path_factory) -> Path:
    repo = tmp_path_factory.mktemp("tidy-clone")
    subprocess.run(
        ["git", "clone", "-q", "-c", "core.autocrlf=false", "--shared", str(CORESOFTWARE), str(repo)],
        check=True,
        timeout=300,
    )
    return repo


def tidy_json(repo: Path, *files: str) -> dict:
    p = subprocess.run(
        [
            "wsl.exe",
            "-d",
            DISTRO,
            "--cd",
            str(repo),
            "--",
            "python3",
            to_wsl(DEVTOOLS / "tidy" / "tidy.py"),
            "--json",
            *files,
        ],
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)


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
