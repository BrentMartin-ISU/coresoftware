"""One check at a time: flock on the work folder's lock file."""

import subprocess
import sys
from pathlib import Path

import pytest

from kfpcheck.lock import Busy, Lock

ROOT = Path(__file__).resolve().parents[2]
TRY_LOCK = (
    "import sys; from pathlib import Path; from kfpcheck.lock import Busy, Lock\n"
    "try:\n    Lock(Path(sys.argv[1])).__enter__()\nexcept Busy:\n    sys.exit(75)"
)


def test_second_holder_refused(tmp_path):
    path = tmp_path / "sub" / "check.lock"
    with Lock(path) as lock:
        assert lock.held
        p = subprocess.run([sys.executable, "-c", TRY_LOCK, str(path)], cwd=ROOT, timeout=30)
    assert p.returncode == 75


def test_old_harness_lock_respected(tmp_path):
    path = tmp_path / "check.lock"
    old = subprocess.Popen(
        ["bash", "-c", 'exec 9>"$0"; flock -n 9 && echo held && exec sleep 30', str(path)],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert old.stdout.readline().strip() == "held"
        with pytest.raises(Busy):
            Lock(path).__enter__()
    finally:
        old.kill()
        old.wait(timeout=10)


def test_not_inherited_by_children(tmp_path):
    path = tmp_path / "check.lock"
    with Lock(path):
        child = subprocess.Popen(["sleep", "30"], close_fds=False)  # the lock fd itself must refuse to pass on
    try:
        with Lock(path) as again:  # a leaked descriptor in the sleep would keep the lock held after the close
            assert again.held
        assert child.poll() is None
    finally:
        child.kill()
        child.wait(timeout=10)


def test_default_path_read_at_call_time(tmp_path, monkeypatch):
    """Tests point config.LOCK elsewhere; a default bound at import would still take the real lock."""
    monkeypatch.setattr("kfpcheck.config.LOCK", tmp_path / "x.lock")
    with Lock() as lock:
        assert lock.path == tmp_path / "x.lock"


def test_lock_path():
    from kfpcheck import config

    assert config.LOCK == config.WORK / "check.lock"
    assert Lock().path == config.LOCK
