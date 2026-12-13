"""The StressInjector package (coresoftware-stress): its build and its ROOT unit-test macro, plus run_root.sh's
KFPCHECK_LOCAL_PREFIX, which loads the built library into a macro. The fast tests run run_root.sh with a fake stack;
the slow one builds the package in the container and runs tests/test_stressinjector.C."""

import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from kfpcheck import build, compare, config, jobs

PACKAGE = config.STRESS_REPO / "offline" / "packages" / "StressInjector"
MACRO = "test_stressinjector.C"


def run_root(tmp_path: Path, prefix: str | None) -> subprocess.CompletedProcess:
    """run_root.sh with a fake stack in TMP_PATH: setup_local.sh writes its argument to local.txt. The macro name is
    bad on purpose, so the script stops (exit 2) right after the setup, before it would start root."""
    (tmp_path / "setup.sh").write_text("")
    (tmp_path / "setup_local.sh").write_text(f'echo "$1" > {tmp_path}/local.txt\n')
    env = {k: v for k, v in os.environ.items() if k != "KFPCHECK_LOCAL_PREFIX"}
    if prefix is not None:
        env["KFPCHECK_LOCAL_PREFIX"] = prefix
    return subprocess.run(
        ["bash", str(compare.RUN_ROOT), str(tmp_path / "setup.sh"), "pin", str(tmp_path), "bad name"],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_run_root_loads_local_prefix(tmp_path):
    p = run_root(tmp_path, "/home/u/kfpcheck/builds/stress")
    assert p.returncode == 2 and "bad macro name" in p.stderr
    assert (tmp_path / "local.txt").read_text() == "/home/u/kfpcheck/builds/stress\n"


def test_run_root_without_prefix_skips_setup_local(tmp_path):
    p = run_root(tmp_path, None)
    assert p.returncode == 2 and "bad macro name" in p.stderr
    assert not (tmp_path / "local.txt").exists()


def test_run_root_unsafe_prefix_refused(tmp_path):
    p = run_root(tmp_path, "/x; rm -rf y")
    assert p.returncode == 2 and "unsafe KFPCHECK_LOCAL_PREFIX" in p.stderr
    assert not (tmp_path / "local.txt").exists()


@pytest.fixture(scope="module")
def stress_src():
    """A copy of the package: autogen.sh writes its files into the source it builds, and the worktree stays clean."""
    src = config.WORK / "test-stress-src"
    if src.exists():
        jobs.remove_tree(src)
    shutil.copytree(PACKAGE, src, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    yield src
    jobs.remove_tree(src)


@pytest.mark.slow
def test_stressinjector_macro(stress_src, tmp_path):
    t0 = time.time()
    log = tmp_path / "build.log"
    assert build.build_all([stress_src], build.STRESS_PREFIX, log, ["libstressinjector.so"]), log.read_text()[-3000:]
    print(f"build took {time.time() - t0:.0f}s")
    ref = jobs.shmdir("macros-stress-test")
    try:
        shutil.copy(PACKAGE / "tests" / MACRO, ref)
        env = {**os.environ, "KFPCHECK_LOCAL_PREFIX": str(build.STRESS_PREFIX)}
        for key in ("APPTAINERENV_KFPCHECK_LOCAL_PREFIX", "SINGULARITYENV_KFPCHECK_LOCAL_PREFIX"):
            env.pop(key, None)  # apptainer passes the prefixed names into the container too
        rc = jobs.in_container(
            "stress-test",
            600,
            [("ro", build.STRESS_PREFIX), ("rw", ref), ("ro", compare.RUN_ROOT.parent)],
            compare.RUN_ROOT,
            [config.SETUP, config.load().release, ref, MACRO],
            log=tmp_path / "macro.log",
            env=env,
            mem_max="2G",
        )
    finally:
        jobs.remove_tree(ref)
    text = (tmp_path / "macro.log").read_text(errors="replace")
    lines = [line for line in text.splitlines() if line.startswith("STRESS_TEST")]
    print("\n".join(lines))
    assert rc == 0 and lines and lines[-1] == f"STRESS_TESTS {len(lines) - 1}/{len(lines) - 1}", text[-4000:]
    assert len(lines) - 1 == 23, lines
