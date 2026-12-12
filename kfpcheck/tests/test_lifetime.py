"""A check that is stopped (TERM from kill, INT from Ctrl+C, HUP when its terminal or wsl.exe goes away) leaves
no scope, no RAM folder and no held lock; one killed with -9 leaves scopes the next check sweeps."""

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from kfpcheck import jobs
from kfpcheck.lock import Lock

SLEEPER = Path(__file__).with_name("sleeper.py")


def active(pattern: str) -> list[str]:
    p = subprocess.run(
        ["systemctl", "--user", "list-units", "--plain", "--no-legend", pattern],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return [line.split()[0] for line in p.stdout.splitlines() if line.strip()]


def start_sleeper(base: Path) -> subprocess.Popen:
    p = subprocess.Popen([sys.executable, str(SLEEPER), str(base)], stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == "ready"
    for _ in range(100):
        if active(f"kfpcheck-{p.pid}-sleeper.scope"):
            return p
        time.sleep(0.1)
    p.kill()
    raise AssertionError("the sleeper's scope never started")


def lock_free(base: Path) -> bool:
    try:
        with Lock(base / "check.lock"):
            return True
    except Exception:
        return False


def test_lock_not_inherited(tmp_path):
    p = start_sleeper(tmp_path)
    p.kill()
    p.wait(timeout=10)
    try:
        assert lock_free(tmp_path)  # at once: the orphan scope's sleep does not hold the lock
        assert jobs.sweep_orphans() == [f"kfpcheck-{p.pid}-sleeper"]
        assert jobs.no_leftovers()
    finally:
        jobs.stop_scopes(p.pid)


@pytest.mark.parametrize("sig, code", [(signal.SIGTERM, 143), (signal.SIGINT, 130), (signal.SIGHUP, 129)])
def test_signals_clean_up(sig, code, tmp_path):
    p = start_sleeper(tmp_path)
    p.send_signal(sig)
    assert p.wait(timeout=30) == code
    assert active(f"kfpcheck-{p.pid}-*") == []
    assert not (tmp_path / "shm" / "run").exists() and not (tmp_path / "shm" / "stage").exists()
    assert (tmp_path / "shm").is_dir()  # the sleeper really used the test folder
    assert lock_free(tmp_path)


def test_second_signal_ignored_from_the_first(monkeypatch):
    """From the moment the first signal is handled, a second one must not cut the cleanup short."""
    from kfpcheck import lifetime

    monkeypatch.setattr(jobs, "sweep_orphans", lambda: [])
    monkeypatch.setattr(jobs, "stop_scopes", lambda owner=None: None)
    seen = {}

    def body():
        try:
            os.kill(os.getpid(), signal.SIGTERM)
            time.sleep(1)
        except SystemExit:
            seen.update({s: signal.getsignal(s) for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)})
            raise

    with pytest.raises(SystemExit) as e:
        lifetime.guarded(body)
    assert e.value.code == 143
    assert set(seen.values()) == {signal.SIG_IGN}
