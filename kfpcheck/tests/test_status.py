"""kfpcheck status: read-only, with the work folder, stack, lock and systemd faked; the lock holder is found
through the real /proc/locks."""

import os
import subprocess

import pytest

from kfpcheck import build, compare, config, jobs, status
from kfpcheck.lock import Lock


@pytest.fixture
def machine(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "WORK", tmp_path / "work")
    monkeypatch.setattr(config, "STACK", tmp_path / "cvmfs" / "stack")
    monkeypatch.setattr(config, "LOCK", tmp_path / "check.lock")
    monkeypatch.setattr(config, "SHM", tmp_path / "shm")
    cfg = config.Config(dst=None, kappa_csv=None, release="ana.10", distro="Ubuntu")
    monkeypatch.setattr(config, "load", lambda: cfg)
    calls = []

    def systemctl(*args):
        calls.append(args)
        return subprocess.CompletedProcess(args, 0, "", "")

    monkeypatch.setattr(jobs, "_systemctl", systemctl)
    fake = tmp_path / "bin"
    fake.mkdir()
    (fake / "pgrep").write_text("#!/bin/sh\nexit 1\n")
    (fake / "pgrep").chmod(0o755)
    monkeypatch.setenv("PATH", f"{fake}:{os.environ['PATH']}")
    (tmp_path / "work").mkdir()
    return tmp_path, calls


def line(kind: str) -> str:
    return next(x for x in status.report() if x.startswith(kind + ":"))


def test_status_leaves_running_check_alone(machine):
    _tmp, calls = machine
    (config.SHM / "run").mkdir(parents=True)
    with Lock() as held:
        assert line("running").startswith(f"running: a check holds the lock (pid {os.getpid()})")
        assert held.held
        try:  # still ours: another process cannot take it
            r = subprocess.run(["flock", "-n", str(config.LOCK), "true"])
            assert r.returncode != 0
        except FileNotFoundError:
            pass
    assert (config.SHM / "run").is_dir()
    assert calls and all(c[0] == "list-units" for c in calls)


def test_no_check_running(machine):
    assert line("running") == "running: no check; scopes: none; job processes: none"


def test_scopes_and_processes_listed(machine, monkeypatch):
    tmp, _calls = machine
    monkeypatch.setattr(
        jobs,
        "_systemctl",
        lambda *a: subprocess.CompletedProcess(a, 0, "kfpcheck-123-new.scope loaded active running x\n", ""),
    )
    (tmp / "bin" / "pgrep").write_text("#!/bin/sh\necho '41 root.exe -b'\necho '42 squashfuse_ll x'\n")
    assert line("running") == ("running: no check; scopes: kfpcheck-123-new.scope; job processes: 2 (41 42)")


def test_last_run_line(machine):
    runs = config.WORK / "runs"
    for ts, last in (("20261210-090000", "FAIL build new: build failed"), ("20261211-100000", "PASS base abc")):
        (runs / ts).mkdir(parents=True)
        (runs / ts / "check.log").write_text(f"preflight: ok\n{last}\n\n")
    assert line("last run") == f"last run: {runs / '20261211-100000'}: PASS base abc"


def test_last_run_without_log(machine):
    assert line("last run") == "last run: none"
    run = config.WORK / "runs" / "20261211-100000"
    run.mkdir(parents=True)
    assert line("last run") == f"last run: {run}: no check.log"


def test_builds_complete_and_incomplete(machine):
    builds = config.WORK / "builds"
    done = builds / "base-ana.10-abc"
    (done / "lib").mkdir(parents=True)
    (done / build.DONE).write_text("")
    (done / "lib" / "x.so").write_bytes(b"0" * 2048)
    (builds / "base-ana.10-def" / "lib").mkdir(parents=True)  # interrupted: no marker
    new = builds / "new"
    (new / "lib").mkdir(parents=True)
    (new / compare.LIB).write_bytes(b"")
    lines = [x for x in status.report() if x.startswith("  ")]
    assert any(x.startswith("  base-ana.10-abc: complete, ") and x.endswith(", 0 days old") for x in lines), lines
    assert any(x.startswith("  base-ana.10-def: incomplete, ") for x in lines), lines
    assert any(x.startswith("  new: complete, ") for x in lines), lines
    assert line("builds") == "builds: 3 in " + str(builds)


def test_releases(machine):
    rel = config.STACK / "release"
    for name, complete in (("ana.10", True), ("ana.9", False), ("ana.11", True), ("ana.8", True)):
        (rel / name).mkdir(parents=True)
        if complete:
            (rel / name / "lib64").mkdir()
    assert status.releases_line() == "releases: pinned ana.10 (complete), newest complete: ana.8 ana.10 ana.11"
    (rel / "ana.10" / "lib64").rmdir()
    assert status.releases_line().startswith("releases: pinned ana.10 (incomplete)")


@pytest.mark.slow
def test_status_real():
    p = subprocess.run(
        ["python3", "-m", "kfpcheck", "status"], cwd=config.PACKAGE.parent, capture_output=True, text=True, timeout=120
    )
    print(p.stdout)
    assert p.returncode == 0, p.stderr
    kinds = [x.split(":")[0] for x in p.stdout.splitlines() if not x.startswith(" ")]
    assert kinds == ["setup", "running", "last run", "builds", "releases", "inventory"], p.stdout
    assert p.stdout.splitlines()[0].endswith(" mounted")


def test_venv_extras(tmp_path):
    site = tmp_path / "lib" / "python3.14" / "site-packages"
    for d in ["Foo_Bar-1.0.dist-info", "pip-25.0.dist-info", "pytest-9.2.0.dist-info"]:
        (site / d).mkdir(parents=True)
    req = tmp_path / "req.txt"
    req.write_text("# pinned\nfoo-bar==1.0 --hash=sha256:aa\npytest==9.2.0 --hash=sha256:bb\n")
    assert status.venv_extras(tmp_path, req) == []
    (site / "Extra_Thing-2.0.dist-info").mkdir()
    assert status.venv_extras(tmp_path, req) == ["extra-thing"]


def test_apt_added():
    log = (
        "2026-08-27 14:10:49 install bash:amd64 <none> 5.2\n"  # the distribution's setup: the log's first day
        "2026-08-27 14:12:25 install wget:amd64 <none> 1.25\n"
        "2026-12-02 15:49:58 install cvmfs:amd64 <none> 2.14\n"  # dev-tools needs it
        "2026-12-02 15:49:58 install libfoo:amd64 <none> 1\n"  # a dependency (not manual)
        "2026-12-02 15:53:40 install valgrind:amd64 <none> 3.26\n"
        "2026-12-02 15:53:40 status installed vim:amd64 2\n"
    )
    assert status.apt_added(["bash", "cvmfs", "valgrind", "vim", "wget"], log) == ["valgrind"]


def test_apt_added_foreign_architecture():
    # apt-mark prints a foreign package with its architecture; dpkg's log line is matched by name
    log = "2026-08-27 14:10:49 install bash:amd64 <none> 5.2\n2026-12-02 15:53:40 install wine32:i386 <none> 9\n"
    assert status.apt_added(["bash", "wine32:i386", "cvmfs:amd64"], log) == ["wine32:i386"]


def test_inventory_line(tmp_path, monkeypatch):
    monkeypatch.setattr(status, "venv_extras", lambda venv, req: ["x"])
    monkeypatch.setattr(status, "_apt", lambda: (["wget"], ""))
    monkeypatch.setattr(status, "apt_added", lambda manual, log: manual)
    (tmp_path / "kfpcheck-test-abc").mkdir()
    (tmp_path / ".cache" / "pip").mkdir(parents=True)
    (tmp_path / ".cache" / "pip" / "f").write_bytes(b"0" * 3 * 2**20)
    monkeypatch.setattr(status.Path, "home", lambda: tmp_path)
    assert status.inventory_line() == (
        "inventory: venv packages not pinned: x; apt packages added by hand, not used by dev-tools: wget; "
        "leftover test folders: 1; pip cache 3MiB"
    )


def test_report_has_inventory(machine, monkeypatch):
    monkeypatch.setattr(status, "inventory_line", lambda: "inventory: stub")
    assert "inventory: stub" in status.report()
