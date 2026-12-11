"""A check that is stopped (TERM from kill, INT from Ctrl+C, HUP when its terminal or wsl.exe goes away) leaves
no scope, no RAM folder and no held lock; one killed with -9 leaves scopes the next check sweeps."""
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from kfpcheck import config, jobs
from kfpcheck.lock import Lock

SLEEPER = Path(__file__).with_name("sleeper.py")


def active(pattern: str) -> list[str]:
    p = subprocess.run(["systemctl", "--user", "list-units", "--plain", "--no-legend", pattern],
                       capture_output=True, text=True, timeout=30)
    return [line.split()[0] for line in p.stdout.splitlines() if line.strip()]


def start_sleeper() -> subprocess.Popen:
    p = subprocess.Popen([sys.executable, str(SLEEPER)], stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == "ready"
    for _ in range(100):
        if active(f"kfpcheck-{p.pid}-sleeper.scope"):
            return p
        time.sleep(0.1)
    p.kill()
    raise AssertionError("the sleeper's scope never started")


def lock_free() -> bool:
    try:
        with Lock():
            return True
    except Exception:
        return False


def test_lock_not_inherited():
    p = start_sleeper()
    p.kill()
    p.wait(timeout=10)
    try:
        assert lock_free()  # at once: the orphan scope's sleep does not hold the lock
        assert jobs.sweep_orphans() == [f"kfpcheck-{p.pid}-sleeper"]
        assert jobs.no_leftovers()
    finally:
        jobs.stop_scopes(p.pid)


@pytest.mark.parametrize("sig, code", [(signal.SIGTERM, 143), (signal.SIGINT, 130), (signal.SIGHUP, 129)])
def test_signals_clean_up(sig, code):
    p = start_sleeper()
    p.send_signal(sig)
    assert p.wait(timeout=30) == code
    assert active(f"kfpcheck-{p.pid}-*") == []
    assert not (config.SHM / "run").exists() and not (config.SHM / "stage").exists()
    assert lock_free()
