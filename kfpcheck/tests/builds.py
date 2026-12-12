"""What the slow tests need on this machine, from the new harness's own work folder only: the new build and the
conditions table."""

import shutil
from pathlib import Path

import pytest

from kfpcheck import build, compare, conditions, jobs, repo


def new_prefix(log: Path) -> Path:
    """The new build, built from the working tree when its library is missing (a failed-build test removes it)."""
    if not (build.NEW_PREFIX / compare.LIB).is_file():
        src = jobs.shmdir("src-new")
        try:
            repo.export_new(src)
            assert build.build(src, build.NEW_PREFIX, log), log.read_text()[-2000:]
        finally:
            jobs.remove_tree(src)
    print(f"new build: {build.NEW_PREFIX}")
    return build.NEW_PREFIX


def table() -> Path:
    """The conditions table; the slow tests never dump one themselves (that needs the tunnel)."""
    path = conditions.table_path()
    if not path.is_file():
        pytest.fail("no conditions table: run python3 -m kfpcheck refresh-conditions")
    return path


def copy_tree(src: Path, dest: Path) -> None:
    shutil.copytree(src, dest, symlinks=True)
