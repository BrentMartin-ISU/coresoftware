"""The harness's own suite (kfpcheck/tests) runs in WSL, in ~/kfpcheck/venv; this runs it from Windows so one
pytest run covers both sides. Slow: it pays WSL start-up, and later tasks add tests that start real scopes."""

import subprocess
import time
from pathlib import Path

import pytest

from devtools_config import distro, load_config

pytestmark = pytest.mark.slow

DEVTOOLS = Path(__file__).resolve().parent.parent
DISTRO = distro(load_config())


def test_kfpcheck_suite_in_wsl():
    p = subprocess.run(
        [
            "wsl.exe",
            "-d",
            DISTRO,
            "--cd",
            str(DEVTOOLS),
            "--",
            "bash",
            "-c",
            "~/kfpcheck/venv/bin/python -m pytest -q -p no:cacheprovider kfpcheck/tests",
        ],
        capture_output=True,
        text=True,
        timeout=3600,
    )
    assert p.returncode == 0, p.stdout[-3000:] + p.stderr[-2000:]


def wsl(*cmd: str) -> subprocess.CompletedProcess:
    return subprocess.run(["wsl.exe", "-d", DISTRO, "--", *cmd], capture_output=True, text=True, timeout=60)


def sleeper_scopes() -> str:
    return wsl("systemctl", "--user", "list-units", "--plain", "--no-legend", "kfpcheck-*-sleeper.scope").stdout


def test_hup_by_killing_wsl_exe():
    """What stopping a VS Code task does: the wsl.exe running the check is killed, and the check gets HUP."""
    check = subprocess.Popen(
        ["wsl.exe", "-d", DISTRO, "--cd", str(DEVTOOLS), "--", "python3", "kfpcheck/tests/sleeper.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    try:
        for _ in range(60):
            if sleeper_scopes().strip():
                break
            time.sleep(0.5)
        else:
            raise AssertionError("the sleeper's scope never started")
        check.kill()
        check.wait(timeout=10)
        for _ in range(30):
            gone = not sleeper_scopes().strip()
            ram = wsl(
                "bash", "-c", "ls -d /run/user/$(id -u)/kfpcheck/run /run/user/$(id -u)/kfpcheck/stage 2>/dev/null"
            ).stdout
            lock = wsl("bash", "-c", "flock -n ~/kfpcheck/check.lock true && echo free").stdout
            if gone and not ram.strip() and lock.strip() == "free":
                return
            time.sleep(1)
        raise AssertionError(f"left after 30 s: scopes {sleeper_scopes()!r}, RAM {ram!r}, lock {lock!r}")
    finally:
        if check.poll() is None:
            check.kill()
