"""Scopes (every process of a stage, stopped as one), the RAM work area, and the container command."""

import os
import subprocess
import time
from pathlib import Path

import pytest

from kfpcheck import config, jobs


def units(pattern: str, *flags: str) -> list[str]:
    p = subprocess.run(
        ["systemctl", "--user", "list-units", "--plain", "--no-legend", *flags, pattern],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return [line.split()[0] for line in p.stdout.splitlines() if line.strip()]


@pytest.fixture
def areas(tmp_path, monkeypatch):
    """A private WORK and RAM area per test, so tests never touch a real check's folders."""
    work, shm = tmp_path / "work", tmp_path / "shm"
    work.mkdir()
    monkeypatch.setattr(config, "WORK", work)
    monkeypatch.setattr(config, "SHM", shm)
    monkeypatch.setattr(
        config,
        "load",
        lambda: config.Config(dst=tmp_path / "dst" / "f.root", kappa_csv=None, release="ana.590", distro="Ubuntu"),
    )
    (tmp_path / "dst").mkdir()
    return work, shm


def test_scoped_exit_and_timeout():
    assert jobs.scoped("t1", 600, ["true"]) == 0
    start = time.monotonic()
    assert jobs.scoped("t2", 2, ["sleep", "30"]) == 124
    assert time.monotonic() - start < 25
    assert units(f"kfpcheck-{os.getpid()}-t*", "--all") == []


def test_bad_names_refused(areas):
    with pytest.raises(ValueError):
        jobs.scoped("a b", 10, ["true"])
    with pytest.raises(ValueError):
        jobs.scoped("x", 0, ["true"])
    with pytest.raises(ValueError):
        jobs.shmdir("../x")
    assert not jobs.valid_name("") and not jobs.valid_name("a/b") and jobs.valid_name("build-new_1")


def test_sweep_only_dead_owners():
    reaped = subprocess.Popen(["true"])
    reaped.wait(timeout=10)
    live = subprocess.Popen(["sleep", "60"])
    dead_unit, live_unit = f"kfpcheck-{reaped.pid}-s", f"kfpcheck-{live.pid}-s"
    started = [
        subprocess.Popen(
            ["systemd-run", "--user", "--scope", f"--unit={u}", "-q", "sleep", "60"], start_new_session=True
        )
        for u in (dead_unit, live_unit)
    ]
    try:
        for _ in range(50):
            if len(units("kfpcheck-*-s.scope")) >= 2:
                break
            time.sleep(0.1)
        assert jobs.sweep_orphans() == [dead_unit]
        assert units(f"{live_unit}.scope") == [f"{live_unit}.scope"]
        assert units(f"{dead_unit}.scope") == []
    finally:
        jobs.stop_scopes(live.pid)
        live.kill()
        for p in [live, *started]:
            p.wait(timeout=30)


def test_planted_names(areas, tmp_path):
    _, shm = areas
    assert jobs.shm_ok()
    victim = tmp_path / "victim"
    victim.mkdir()
    (victim / "keep-me").write_text("x")
    (shm / "ctmp-zz *").mkdir()
    (shm / "run").symlink_to(victim)
    with pytest.raises(ValueError, match="symlink"):
        jobs.shmdir("run")
    with pytest.raises(ValueError, match="symlink"):
        jobs.shmdir("run/new")
    jobs.stop_scopes()
    assert (victim / "keep-me").exists() and (shm / "ctmp-zz *").is_dir()
    made = jobs.shmdir("host/new")
    assert made == shm / "host" / "new" and made.is_dir() and not any(made.iterdir())


def test_shm_refused_when_symlink(areas, tmp_path):
    _, shm = areas
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    shm.symlink_to(elsewhere)
    assert not jobs.shm_ok()
    with pytest.raises(ValueError):
        jobs.shmdir("x")


def test_bind_allow_list(areas, tmp_path):
    work, _ = areas
    (work / "ok").mkdir()
    (work / "to-etc").symlink_to("/etc")
    for bad in [
        "/etc",
        "relative/path",
        f"{work}/a,b",
        f"{work}/ok/../ok",
        f"{work}/a:b",
        f"{work}/to-etc",
        f"{work}/missing",
    ]:
        assert jobs.bind_ok(bad) is None, bad
    assert jobs.bind_ok(work / "ok") == (work / "ok").resolve()
    assert jobs.bind_ok(tmp_path / "dst") == (tmp_path / "dst").resolve()
    assert jobs.bind_ok(config.PACKAGE) == config.PACKAGE.resolve()


def test_container_argv_shape(areas):
    work, shm = areas
    a, b = work / "a", work / "b"
    a.mkdir()
    b.mkdir()
    jobs.shm_ok()
    ctmp = shm / "ctmp-abcd1234"
    ctmp.mkdir()
    assert jobs.container_argv([("ro", a), ("rw", b)], ctmp, a / "run_job.sh", ["x", "1"]) == [
        "apptainer",
        "exec",
        "--no-home",
        "--no-mount",
        "tmp,cwd",
        "--pwd",
        "/tmp",
        "-B",
        "/cvmfs",
        "-B",
        f"{ctmp}:/tmp",
        "-B",
        f"{a.resolve()}:{a}:ro",
        "-B",
        f"{b.resolve()}:{b}:rw",
        str(config.SIF),
        "bash",
        str(a / "run_job.sh"),
        "x",
        "1",
    ]
    with pytest.raises(ValueError):
        jobs.container_argv([("rx", a)], ctmp, a / "s.sh", [])
    with pytest.raises(ValueError):
        jobs.container_argv([("ro", Path("/etc"))], ctmp, a / "s.sh", [])
    with pytest.raises(ValueError):
        jobs.container_argv([], work, a / "s.sh", [])  # the container's /tmp must be a ctmp- folder in the RAM area


def test_unreadable_folder_is_unsafe_and_removable(areas, tmp_path):
    """A job can chmod 000 a folder in its output: the check must see it as unsafe, and still clear it."""
    _, _shm = areas
    out = jobs.shmdir("run/j")
    hidden = out / "d"
    hidden.mkdir()
    (hidden / "link").symlink_to(tmp_path)
    hidden.chmod(0)
    try:
        assert jobs._unsafe_entries(out) != []
        assert jobs.shmdir("run/j") == out and not any(out.iterdir())
    finally:
        if hidden.exists():
            hidden.chmod(0o700)
