"""How the harness runs things: each stage in its own systemd scope, its files in a private RAM area, its ROOT work
in the sPHENIX container with only the folders it needs.

A scope is named kfpcheck-<owner pid>-<name>. Stopping it ends every process in it (the container and its image
mount included); a check stops its own scopes when it ends, and the next check stops scopes whose owner is gone.
config.SHM and config.WORK are read at call time, so tests can point them elsewhere.
"""
import os
import re
import shutil
import subprocess
from pathlib import Path

from kfpcheck import config

NAME = re.compile(r"[A-Za-z0-9_-]+")
REL = re.compile(r"[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)?")
UNIT = re.compile(r"kfpcheck-(\d+)-[A-Za-z0-9_-]+\.scope")


def valid_name(s: str) -> bool:
    return bool(NAME.fullmatch(s))


def unit(name: str, owner: int | None = None) -> str:
    return f"kfpcheck-{os.getpid() if owner is None else owner}-{name}"


def _systemctl(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True, timeout=60)


def _stop(pattern: str) -> None:
    """Stopped, and forgotten if it ended failed (a job killed at its memory cap leaves its scope failed)."""
    _systemctl("stop", pattern)
    _systemctl("reset-failed", pattern)


def scoped(name: str, seconds: int, argv: list[str], *, mem_max: str | None = None, kill_after: int = 15,
           stdout=None) -> int:
    """Runs argv in scope kfpcheck-<pid>-NAME under `timeout`. Returns its exit code, 124 when it timed out."""
    if not valid_name(name):
        raise ValueError(f"bad scope name {name!r}")
    if type(seconds) is not int or seconds <= 0:
        raise ValueError(f"bad seconds {seconds!r}")
    u = unit(name)
    _stop(f"{u}.scope")
    limits = ["-p", "TimeoutStopSec=15", "-p", "MemorySwapMax=0"] + (["-p", f"MemoryMax={mem_max}"] if mem_max else [])
    cmd = ["systemd-run", "--user", "--scope", f"--unit={u}", "-q", *limits,
           "timeout", f"--kill-after={kill_after}", str(seconds), *argv]
    try:
        p = subprocess.Popen(cmd, start_new_session=True, stdout=stdout,
                             stderr=subprocess.STDOUT if stdout is not None else None)
        return p.wait()
    finally:
        _stop(f"{u}.scope")


def stop_scopes(owner: int | None = None) -> None:
    _stop(f"{unit('*', owner)}.scope")


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def sweep_orphans() -> list[str]:
    """Stops the kfpcheck scopes whose owner process is gone (a check killed with -9). Returns their names."""
    listed = _systemctl("list-units", "--plain", "--no-legend", "--state=active,activating,deactivating",
                        "kfpcheck-*").stdout
    swept = []
    for line in listed.splitlines():
        m = UNIT.fullmatch(line.split()[0]) if line.strip() else None
        if m and not _alive(int(m.group(1))):
            _stop(m.group(0))
            swept.append(m.group(0).removesuffix(".scope"))
    return swept


def shm_ok() -> bool:
    """The RAM area exists, is a real folder (not a symlink), belongs to this user and is private (700)."""
    shm = config.SHM
    try:
        shm.mkdir(mode=0o700, exist_ok=True)
    except OSError:
        return False
    st = os.lstat(shm)
    if shm.is_symlink() or not shm.is_dir() or st.st_uid != os.getuid():
        return False
    os.chmod(shm, 0o700)
    return True


def shmdir(rel: str) -> Path:
    """A new, empty folder SHM/REL. Refuses a symlink anywhere on the way, so nothing outside SHM is touched."""
    if not REL.fullmatch(rel) or any(part in (".", "..") for part in rel.split("/")):
        raise ValueError(f"bad RAM folder name {rel!r}")
    if not shm_ok():
        raise ValueError(f"RAM work area {config.SHM} is not a private folder of this user")
    path = config.SHM
    for part in rel.split("/"):
        path = path / part
        if path.is_symlink():
            raise ValueError(f"refused: {path} is a symlink")
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


def _roots() -> list[str]:
    roots = [config.WORK, config.SHM, config.PACKAGE]
    dst = config.load().dst
    if dst is not None:
        roots.append(dst.parent)
    return [os.path.realpath(r) for r in roots]


def bind_ok(path) -> Path | None:
    """The resolved path if PATH may be bound into the container, else None (the old kc_bind_ok, rule for rule)."""
    p = str(path)
    if not p.startswith("/") or any(bad in p for bad in ("..", ",", ":")) or not os.path.exists(p):
        return None
    real = os.path.realpath(p)
    if "," in real or ":" in real:
        return None
    if any(real == root or real.startswith(root + "/") for root in _roots()):
        return Path(real)
    return None


def container_argv(binds: list[tuple[str, Path]], ctmp: Path, script: Path, args: list[str]) -> list[str]:
    """The apptainer command: no home, no host /tmp or working folder; /cvmfs, a private /tmp and BINDS only."""
    ctmp = Path(ctmp)
    if ctmp.parent != config.SHM or not ctmp.name.startswith("ctmp-") or ctmp.is_symlink() or not ctmp.is_dir():
        raise ValueError(f"bad container /tmp {ctmp}")
    flags = []
    for mode, path in binds:
        if mode not in ("ro", "rw"):
            raise ValueError(f"bad bind mode {mode!r}")
        real = bind_ok(path)
        if real is None:
            raise ValueError(f"bind refused: {path}")
        flags += ["-B", f"{real}:{path}:{mode}"]
    return ["apptainer", "exec", "--no-home", "--no-mount", "tmp,cwd", "--pwd", "/tmp", "-B", "/cvmfs",
            "-B", f"{ctmp}:/tmp", *flags, str(config.SIF), "bash", str(script), *map(str, args)]
