"""tidy/cases.py for real: the rebuilt bug cases through the stack's analyzer in WSL. Slow (about a minute)."""

import subprocess
from pathlib import Path

import pytest

from devtools_config import distro, load_config

pytestmark = pytest.mark.slow

DEVTOOLS = Path(__file__).resolve().parent.parent


def test_every_case_as_expected():
    cmd = ["wsl.exe", "-d", distro(load_config()), "--cd", str(DEVTOOLS), "--", "python3", "tidy/cases.py"]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    assert p.returncode == 0, p.stdout + p.stderr
    n = len(list((DEVTOOLS / "tidy" / "cases").glob("*.cc")))
    assert p.stdout.splitlines()[-1] == f"cases: {n} ok, 0 failed"
