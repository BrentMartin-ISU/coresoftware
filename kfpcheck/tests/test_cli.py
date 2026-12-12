"""kfpcheck check: arguments and preflight, with the old harness's messages."""

import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

import pytest

from kfpcheck import check, cli, config, jobs
from kfpcheck.errors import Fail
from kfpcheck.tests.test_lock import ROOT, TRY_LOCK


@contextmanager
def scratch_work():
    """A work folder on disk (/tmp is RAM, too small), removed on the way out even if setup fails."""
    work = Path(tempfile.mkdtemp(prefix="kfpcheck-test-", dir=Path.home()))
    try:
        yield work
    finally:
        shutil.rmtree(work, ignore_errors=True)


def test_scratch_work_removed_when_setup_fails():
    """A fixture that fails after making its folder must not leave it in the home folder (15 did, 2026-12-11)."""
    with pytest.raises(RuntimeError), scratch_work() as work:
        assert work.is_dir()
        raise RuntimeError("setup failed")
    assert not work.exists()


@pytest.fixture(autouse=True)
def private_paths(tmp_path, monkeypatch):
    """The real work folder, RAM area and lock are never touched: a check may be running, and run folders hold
    real logs that preflight would prune."""
    with scratch_work() as work:
        monkeypatch.setattr(config, "WORK", work)  # for the free-space check
        monkeypatch.setattr(config, "SHM", tmp_path / "shm")
        monkeypatch.setattr(config, "LOCK", tmp_path / "check.lock")
        yield


@pytest.mark.parametrize(
    "argv, line",
    [
        (["check", "--events"], "FAIL args: --events needs a positive whole number"),
        (["check", "--events", "0"], "FAIL args: --events needs a positive whole number"),
        (["check", "--events", "1e3"], "FAIL args: --events needs a positive whole number"),
        (["check", "--base", "abc"], "FAIL args: --base needs a commit sha (7-40 hex digits)"),
        (["check", "--base", "g" * 7], "FAIL args: --base needs a commit sha (7-40 hex digits)"),
        (["check", "--offline", "--refresh"], "FAIL args: --offline and --refresh exclude each other"),
        (
            ["check", "--memcheck"],
            "FAIL args: unknown argument (use --events N, --offline, --refresh, --no-scenarios, --base SHA)",
        ),
        ([], "FAIL args: unknown command (use: check, status, refresh-conditions, install)"),
        (["stat"], "FAIL args: unknown command (use: check, status, refresh-conditions, install)"),
        (["status", "-v"], "FAIL args: status takes no arguments"),
    ],
)
def test_args(argv, line, capsys):
    assert cli.main(argv) == 1
    assert capsys.readouterr().out.splitlines() == [line]


def test_lock_busy(capsys):
    jobs.shm_ok()
    (config.SHM / "run").mkdir(exist_ok=True)
    marker = config.SHM / "run" / "marker"
    marker.write_text("x")
    holder = subprocess.Popen(
        [sys.executable, "-c", TRY_LOCK + "\nimport time; print('held', flush=True); time.sleep(30)", str(config.LOCK)],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout.readline().strip() == "held"
        assert cli.main(["check", "--events", "5"]) == 1
        assert capsys.readouterr().out.splitlines()[-1] == "FAIL preflight: another check is running"
        assert marker.read_text() == "x"
    finally:
        holder.kill()
        holder.wait(timeout=10)
        marker.unlink()


def test_preflight_then_stages(capsys, monkeypatch):
    got = {}

    def stages(options, run):
        got["run"] = run
        print("stages ran")
        return 3

    monkeypatch.setattr(check, "run", stages)
    assert cli.main(["check", "--events", "5"]) == 3
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("preflight: ok, ") and "free, logs in " in out[0], out
    assert out[-1] == "stages ran"
    runs = sorted((config.WORK / "runs").iterdir())
    assert out[0].endswith(str(runs[-1])) and got["run"] == runs[-1] and len(runs) <= 10
    assert not (config.SHM / "stage").exists()


def test_stage_fail_printed(capsys, monkeypatch):
    def stages(options, run):
        raise Fail("compare", "broken")

    monkeypatch.setattr(check, "run", stages)
    assert cli.main(["check", "--events", "5"]) == 1
    assert capsys.readouterr().out.splitlines()[-1] == "FAIL compare: broken"


def test_check_writes_check_log(capsys, monkeypatch):
    def stages(options, run):
        print("stage one: from print, not kept")
        from kfpcheck.lifetime import _say

        _say("compare: identical")
        _say("PASS base abc")
        return 0

    monkeypatch.setattr(check, "run", stages)
    assert cli.main(["check", "--events", "5"]) == 0
    out = capsys.readouterr().out.splitlines()
    run = sorted((config.WORK / "runs").iterdir())[-1]
    kept = (run / "check.log").read_text().splitlines()
    assert kept == [line for line in out if not line.startswith("stage one")] and kept[-1] == "PASS base abc"
    assert kept[0].startswith("preflight: ok")
    from kfpcheck import lifetime

    lifetime._say("after the check")  # the log ends with the check
    assert (run / "check.log").read_text().splitlines()[-1] == "PASS base abc"


def test_status_runs_outside_the_check(capsys, monkeypatch):
    from kfpcheck import lifetime, status

    monkeypatch.setattr(status, "report", lambda: ["setup: x", "running: no check"])
    monkeypatch.setattr(lifetime, "guarded", lambda *a, **k: pytest.fail("status must not run as a check"))
    assert cli.main(["status"]) == 0
    assert capsys.readouterr().out.splitlines() == ["setup: x", "running: no check"]
