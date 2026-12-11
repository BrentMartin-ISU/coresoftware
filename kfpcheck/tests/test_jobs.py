"""One job of one side. The slow tests run the real container on the configured DST with the old harness's
build, conditions table and reference macros, copied (the old harness's folders are only read)."""
import csv
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from kfpcheck import config, jobs

OLD_HOME = Path(__file__).resolve().parents[3] / "coresoftware" / "Claude outputs" / "kfp_check"
OLD_PREFIX = Path.home() / "kfp_check" / "builds" / "new"


def test_job_timeout():
    assert jobs.job_timeout(10) == 600
    assert jobs.job_timeout(989) >= 1400


def test_cpu_monitor_columns(tmp_path):
    busy = subprocess.Popen([sys.executable, "-c", "import time\nt = time.time()\nwhile time.time() - t < 4: pass"])
    monitor = jobs.CpuMonitor(busy.pid, tmp_path / "cpu.csv", max_samples=10, interval=1.0)
    monitor.start()
    busy.wait(timeout=30)
    monitor.join(timeout=10)
    rows = list(csv.DictReader((tmp_path / "cpu.csv").open()))
    assert list(rows[0]) == ["t", "machine_busy_cores", "job_cores"]
    assert any(float(r["job_cores"]) > 0.5 for r in rows), rows


@pytest.fixture(scope="module")
def side():
    """The old harness's build, conditions table and macros, copied into the new work folder."""
    cfg = config.load()
    if cfg.dst is None or not OLD_PREFIX.is_dir():
        pytest.fail("needs KFPCHECK_DST in config.local.toml and the old harness's build in ~/kfp_check/builds/new")
    base = config.WORK / "test-side"
    shutil.rmtree(base, ignore_errors=True)
    shutil.copytree(OLD_PREFIX, base / "prefix", symlinks=True)
    shutil.copytree(OLD_HOME / "reference", base / "reference")
    (base / "conditions").mkdir()
    [table] = (OLD_HOME / "conditions").glob(f"*_{cfg.release}.txt")
    shutil.copy(table, base / "conditions")
    yield base / "prefix", base / "conditions" / table.name, base / "reference"
    shutil.rmtree(base, ignore_errors=True)


def log_of(name: str) -> str:
    return (config.SHM / "host" / name / "job.log").read_text(errors="replace")


def scopes_listed(name: str) -> list[str]:
    p = subprocess.run(["systemctl", "--user", "list-units", "--all", "--plain", "--no-legend",
                        f"kfpcheck-{os.getpid()}-{name}*"], capture_output=True, text=True, timeout=30)
    return p.stdout.split()


def no_ctmp() -> bool:
    return not list(config.SHM.glob("ctmp-*"))


@pytest.mark.slow
def test_normal_job(side):
    prefix, conditions, macros = side
    assert jobs.run_side("t-normal", prefix, 20, conditions, macros=macros) == 0
    log = log_of("t-normal")
    assert f"KFPCHECK_LIB {prefix}/lib/libkfparticle_sphenix.so" in log and "Finished" in log
    assert log.rstrip().splitlines()[-1] == "KFPCHECK_JOB_EXIT 0"
    perf = (config.SHM / "run" / "t-normal" / "perf.txt").read_text()
    assert all(f"{key}=" in perf for key in ("kfp_s", "mem_peak_bytes", "other_load")), perf
    assert (config.SHM / "run" / "t-normal" / "job.log").read_text(errors="replace") == log
    assert no_ctmp() and not (config.SHM / "macros-t-normal").exists()


@pytest.mark.slow
def test_timeout_job(side):
    prefix, conditions, macros = side
    assert jobs.run_side("t-timeout", prefix, 20, conditions, macros=macros, timeout=20) == 124
    assert jobs.no_leftovers() and no_ctmp()
    assert log_of("t-timeout").rstrip().splitlines()[-1] == "KFPCHECK_JOB_EXIT 124"


@pytest.mark.slow
def test_memory_cap(side):
    prefix, conditions, macros = side
    assert jobs.run_side("t-mem", prefix, 20, conditions, macros=macros, mem_max="300M") != 0
    assert "Finished" not in log_of("t-mem")
    assert scopes_listed("t-mem") == [] and jobs.no_leftovers()


@pytest.mark.slow
def test_symlink_in_output_refuses(side, tmp_path):
    prefix, conditions, macros = side
    decoy = tmp_path / "decoy"
    decoy.write_text("untouched\n")
    result = {}
    job = threading.Thread(target=lambda: result.setdefault("rc", jobs.run_side(
        "t-unsafe", prefix, 20, conditions, macros=macros, timeout=40)))
    job.start()
    out = config.SHM / "run" / "t-unsafe"
    for _ in range(300):  # the output folder is fresh once the container's /tmp exists
        if list(config.SHM.glob("ctmp-*")) and out.is_dir():
            break
        time.sleep(0.1)
    (out / "link").symlink_to(decoy)
    job.join(timeout=300)
    assert result["rc"] == 3
    assert decoy.read_text() == "untouched\n"
    assert "KFPCHECK_UNSAFE_OUTPUT" in log_of("t-unsafe")
    assert not (out / "job.log").exists()  # the host writes nothing into an unsafe folder


def test_in_container_cleans_ctmp(tmp_path, monkeypatch):
    fake = tmp_path / "bin"
    fake.mkdir()
    record = tmp_path / "argv.txt"
    (fake / "apptainer").write_text(f'#!/bin/sh\nprintf "%s\\n" "$@" > {record}\necho hello\nexit 7\n')
    (fake / "apptainer").chmod(0o755)
    monkeypatch.setenv("PATH", f"{fake}:{os.environ['PATH']}")
    monkeypatch.setattr(config, "SIF", tmp_path / "image.sif")
    script = config.PACKAGE / "container" / "run_job.sh"
    log = tmp_path / "log.txt"
    rc = jobs.in_container("t-fake", 60, [("ro", script.parent)], script, ["a", 2], log=log)
    assert rc == 7
    assert no_ctmp()
    assert record.read_text().splitlines()[-4:] == ["bash", str(script), "a", "2"]
    assert "hello" in log.read_text()
