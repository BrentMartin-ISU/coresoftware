"""kfpcheck status: the setup, what is running, how the last check ended, the cached builds and the releases one
could pin. It only reads: it never takes the lock (a check starting at that moment would be refused), stops a
scope or touches the RAM area, so it is safe while a check runs.
"""
import os
import re
import subprocess
import time
from pathlib import Path

from kfpcheck import build, compare, config, jobs

JOB_PROCESSES = r"root\.exe|Fun4All_HF|run_job\.sh|squashfuse_ll|starter"  # the old list_jobs.sh pattern
NEWEST = 5
ANA = re.compile(r"ana\.(\d+)")


def _first_line(argv: list[str]) -> str:
    try:
        p = subprocess.run(argv, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return f"{argv[0]} missing"
    out = (p.stdout or p.stderr).strip().splitlines()
    return out[0] if out else f"{argv[0]} gave no version"


def setup_line() -> str:
    repo = config.STACK.parent
    try:
        mounted = repo.is_dir() and any(os.scandir(repo))
    except OSError:
        mounted = False
    return (f"setup: {_first_line(['cvmfs2', '--version'])}, {_first_line(['apptainer', '--version'])}, "
            f"{repo} {'mounted' if mounted else 'NOT mounted'}")


def lock_holder() -> int | None:
    """The pid holding the check's lock, from /proc/locks by the lock file's device and inode; None when free."""
    try:
        st = os.stat(config.OLD_LOCK)
        locks = Path("/proc/locks").read_text()
    except OSError:
        return None
    want = f"{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}:{st.st_ino}"
    for row in locks.splitlines():
        cols = row.split()
        if len(cols) >= 6 and cols[5] == want:
            return int(cols[4])
    return None


def running_line() -> str:
    pid = lock_holder()
    head = f"a check holds the lock (pid {pid})" if pid is not None else "no check"
    units = [row.split()[0] for row in jobs._systemctl("list-units", "--plain", "--no-legend",
                                                       "--state=active,activating,deactivating",
                                                       "kfpcheck-*").stdout.splitlines() if row.strip()]
    try:
        p = subprocess.run(["pgrep", "-a", "-u", str(os.getuid()), "-f", JOB_PROCESSES], capture_output=True,
                           text=True, timeout=20)
        pids = [row.split()[0] for row in p.stdout.splitlines() if row.strip()]
        procs = f"{len(pids)} ({' '.join(pids)})" if pids else "none"
    except (OSError, subprocess.TimeoutExpired):
        procs = "pgrep missing"
    return f"running: {head}; scopes: {' '.join(units) or 'none'}; job processes: {procs}"


def last_run_line() -> str:
    runs = config.WORK / "runs"
    folders = sorted(p for p in runs.iterdir() if p.name.startswith("2") and p.is_dir()) if runs.is_dir() else []
    if not folders:
        return "last run: none"
    log = folders[-1] / "check.log"
    lines = [x for x in log.read_text(errors="replace").splitlines() if x.strip()] if log.is_file() else []
    return f"last run: {folders[-1]}: {lines[-1] if lines else 'no check.log'}"


def _size(folder: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(folder):
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


def build_lines() -> list[str]:
    builds = config.WORK / "builds"
    folders = sorted(p for p in builds.iterdir() if p.is_dir() and not p.is_symlink()) if builds.is_dir() else []
    lines = [f"builds: {len(folders)} in {builds}"]
    for p in folders:
        done = (p / build.DONE).is_file() if p.name.startswith("base-") else (p / compare.LIB).is_file()
        age = int((time.time() - p.stat().st_mtime) // 86400)
        lines.append(f"  {p.name}: {'complete' if done else 'incomplete'}, {_size(p) / 2 ** 20:.0f}MiB, {age} days old")
    return lines


def releases_line() -> str:
    try:
        pinned = config.load().release
    except config.ConfigError as e:
        return f"releases: cannot read the pin ({e})"
    rel = config.STACK / "release"
    names = sorted((p for p in rel.iterdir() if ANA.fullmatch(p.name)), key=lambda p: int(p.name[4:])) \
        if rel.is_dir() else []
    complete = [p.name for p in names if (p / "lib64").is_dir()]
    pin = rel / pinned
    state = "complete" if (pin / "lib64").is_dir() else "incomplete" if pin.is_dir() else "missing"
    return f"releases: pinned {pinned} ({state}), newest complete: {' '.join(complete[-NEWEST:]) or 'none'}"


def report() -> list[str]:
    return [setup_line(), running_line(), last_run_line(), *build_lines(), releases_line()]
