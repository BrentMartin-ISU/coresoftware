"""The two builds: the base (made once per release and base commit, then cached; other base builds pruned) and the
new side (rebuilt every check). A build runs build_kfp.sh in the container in its own scope, its build folder in
RAM; it counts only if the library was installed, and a failed build leaves no prefix. A build that finished writes
a marker file last, and only a prefix with that marker is "cached": a build stopped half-way (Ctrl+C during make
install, kill -9) may leave the library without the rest, and is rebuilt. Pruning touches only base-* folders under the work folder.
"""

import re
import subprocess
import time
from pathlib import Path

from kfpcheck import config, jobs, repo

BUILD_SCRIPT = config.PACKAGE / "container" / "build_kfp.sh"
LIB = Path("lib") / "libkfparticle_sphenix.so"
DONE = ".kfpcheck-complete"  # written last by a build that finished
MAKE_JOBS = 4
PLAIN = re.compile(r"[A-Za-z0-9._-]+")


class BuildError(Exception):
    pass


def _builds() -> Path:
    return config.WORK / "builds"


def base_prefix(sha: str) -> Path:
    """WORK/builds/base-<release>-<sha>. The release names a folder that is removed and rebuilt: plain names only."""
    release = config.load().release
    if not PLAIN.fullmatch(release) or ".." in release:
        raise BuildError(f"bad SPHENIX_RELEASE {release!r}")
    return _builds() / f"base-{release}-{sha}"


NEW_PREFIX = config.WORK / "builds" / "new"


STRESS_PREFIX = config.WORK / "builds" / "stress"


def build(src: Path, prefix: Path, log: Path) -> bool:
    """Builds SRC and installs it into PREFIX (removed first). True only if the library was installed."""
    return build_all([src], prefix, log, [LIB.name])


def build_all(srcs: list[Path], prefix: Path, log: Path, libs: list[str]) -> bool:
    """Builds each of SRCS in order into one PREFIX (removed once, first); a later source sees what the earlier ones
    installed. True only if every build succeeded and every lib/<name> in LIBS exists; the marker is written last,
    and a failed build leaves no prefix."""
    prefix = Path(prefix)
    if prefix.is_symlink():
        raise BuildError(f"refused: {prefix} is a symlink")
    if prefix.exists():
        jobs.remove_tree(prefix)
    prefix.mkdir(parents=True)
    for src in srcs:
        bdir = jobs.shmdir(f"build-{prefix.name}")
        try:
            rc = jobs.in_container(
                f"build-{prefix.name.replace('.', '_')}",
                1800,
                [("rw", Path(src)), ("rw", bdir), ("rw", prefix), ("ro", BUILD_SCRIPT.parent)],
                BUILD_SCRIPT,
                [config.SETUP, config.load().release, src, bdir, prefix, MAKE_JOBS],
                log=log,
            )
        finally:
            jobs.remove_tree(bdir)
        if rc != 0:
            break
    if rc != 0 or not all((prefix / "lib" / name).is_file() for name in libs):
        jobs.remove_tree(prefix)
        return False
    (prefix / DONE).write_text("")
    return True


def ensure_base(sha: str, log: Path) -> str:
    """The base build for SHA: "cached", or "built <N>s". BuildError when it can't be exported or built."""
    prefix = base_prefix(sha)
    if (prefix / LIB).is_file() and (prefix / DONE).is_file():
        prune_bases(prefix)
        return "cached"
    t0 = time.time()
    src = jobs.shmdir("src-base")
    try:
        repo.export_base(sha, src)
        ok = build(src, prefix, log)
    except repo.RepoError as e:
        raise BuildError(str(e)) from None
    finally:
        jobs.remove_tree(src)
    if not ok:
        raise BuildError("build failed")
    prune_bases(prefix)
    return f"built {time.time() - t0:.0f}s"


def prune_bases(in_use: Path | None) -> None:
    """Removes every base build but the current merge-base's and IN_USE. Nothing when the merge-base is unknown."""
    try:
        keep = base_prefix(repo.base_sha(None))
    except (repo.RepoError, BuildError, OSError, subprocess.TimeoutExpired):
        return
    builds = _builds()
    if builds.is_symlink() or not builds.is_dir():
        return
    for d in builds.glob("base-*"):
        if d.is_symlink() or not d.is_dir() or d in (keep, in_use):
            continue
        jobs.remove_tree(d)
