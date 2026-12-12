"""kfpcheck status: the setup, what is running, how the last check ended, the cached builds and the releases one
could pin, and an inventory of what is installed but unused. It only reads: it never takes the lock (a check starting at that moment would be refused), stops a
scope or touches the RAM area, so it is safe while a check runs.
"""

import glob
import gzip
import os
import re
import subprocess
import time
from pathlib import Path

from kfpcheck import build, compare, config, jobs

JOB_PROCESSES = r"root\.exe|Fun4All_HF|run_job\.sh|squashfuse_ll|starter"  # the old list_jobs.sh pattern
NEWEST = 5
ANA = re.compile(r"ana\.(\d+)")
# the apt packages dev-tools needs: install.py's, plus python3-venv for the harness's own venv
APT_NEEDED = {"lsb-release", "fuse3", "autofs", "cvmfs", "cvmfs-release", "apptainer", "python3-venv"}
DPKG_INSTALL = re.compile(r"^(\S+) \S+ install (\S+?)(?::\S+)? <none> ", re.M)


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
    return (
        f"setup: {_first_line(['cvmfs2', '--version'])}, {_first_line(['apptainer', '--version'])}, "
        f"{repo} {'mounted' if mounted else 'NOT mounted'}"
    )


def lock_holder() -> int | None:
    """The pid holding the check's lock, from /proc/locks by the lock file's device and inode; None when free."""
    try:
        st = os.stat(config.LOCK)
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
    units = [
        row.split()[0]
        for row in jobs._systemctl(
            "list-units", "--plain", "--no-legend", "--state=active,activating,deactivating", "kfpcheck-*"
        ).stdout.splitlines()
        if row.strip()
    ]
    try:
        p = subprocess.run(
            ["pgrep", "-a", "-u", str(os.getuid()), "-f", JOB_PROCESSES], capture_output=True, text=True, timeout=20
        )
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
        lines.append(f"  {p.name}: {'complete' if done else 'incomplete'}, {_size(p) / 2**20:.0f}MiB, {age} days old")
    return lines


def releases_line() -> str:
    try:
        pinned = config.load().release
    except config.ConfigError as e:
        return f"releases: cannot read the pin ({e})"
    rel = config.STACK / "release"
    names = (
        sorted((p for p in rel.iterdir() if ANA.fullmatch(p.name)), key=lambda p: int(p.name[4:]))
        if rel.is_dir()
        else []
    )
    complete = [p.name for p in names if (p / "lib64").is_dir()]
    pin = rel / pinned
    state = "complete" if (pin / "lib64").is_dir() else "incomplete" if pin.is_dir() else "missing"
    return f"releases: pinned {pinned} ({state}), newest complete: {' '.join(complete[-NEWEST:]) or 'none'}"


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def venv_extras(venv: Path, requirements: Path) -> list[str]:
    """Packages in the venv that the requirements file doesn't pin (pip itself comes with every venv)."""
    lines = requirements.read_text(encoding="utf-8").splitlines() if requirements.is_file() else []
    pinned = {_norm(x.split("==")[0]) for x in lines if x.strip() and not x.startswith("#")} | {"pip"}
    found = {_norm(d.name.split("-")[0]) for d in venv.glob("lib/python3*/site-packages/*.dist-info")}
    return sorted(found - pinned)


def apt_added(manual: list[str], dpkg_log: str) -> list[str]:
    """Packages someone asked apt for (manual) after the distribution was set up, that dev-tools doesn't need.
    The log's first day is taken as the setup (if the log no longer reaches back that far, that day is missed)."""
    installs = DPKG_INSTALL.findall(dpkg_log)
    setup_day = min((day for day, _ in installs), default="")
    installed_later = {name for day, name in installs if day != setup_day}
    name = lambda p: p.split(":")[0]  # noqa: E731  apt-mark keeps a foreign package's architecture (wine32:i386)
    return sorted(p for p in manual if name(p) in installed_later and name(p) not in APT_NEEDED)


def _apt() -> tuple[list[str], str]:
    try:
        manual = subprocess.run(["apt-mark", "showmanual"], capture_output=True, text=True, timeout=20).stdout.split()
    except (OSError, subprocess.TimeoutExpired):
        manual = []
    log = []
    for f in sorted(glob.glob("/var/log/dpkg.log*")):
        try:
            opener = gzip.open if f.endswith(".gz") else open
            with opener(f, "rt", errors="replace") as fh:
                log.append(fh.read())
        except OSError:
            pass
    return manual, "".join(log)


def inventory_line() -> str:
    """What is installed but unused: unpinned venv packages, apt packages added by hand that dev-tools doesn't need,
    test folders a stopped test left in the home folder, and the pip cache."""
    home = Path.home()
    extras = venv_extras(config.WORK / "venv", config.PACKAGE.parent / "requirements-wsl.txt")
    apt = apt_added(*_apt())
    leftovers = len(list(home.glob("kfpcheck-test-*")))
    cache = _size(home / ".cache" / "pip") / 2**20
    return (
        f"inventory: venv packages not pinned: {', '.join(extras) or 'none'}; "
        f"apt packages added by hand, not used by dev-tools: {', '.join(apt) or 'none'}; "
        f"leftover test folders: {leftovers}; pip cache {cache:.0f}MiB"
    )


def report() -> list[str]:
    return [setup_line(), running_line(), last_run_line(), *build_lines(), releases_line(), inventory_line()]
