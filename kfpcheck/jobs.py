"""How the harness runs things: each stage in its own systemd scope, its files in a private RAM area, its ROOT work
in the sPHENIX container with only the folders it needs.

A scope is named kfpcheck-<owner pid>-<name>. Stopping it ends every process in it (the container and its image
mount included); a check stops its own scopes when it ends, and the next check stops scopes whose owner is gone.
config.SHM and config.WORK are read at call time, so tests can point them elsewhere.
"""

import os
import re
import shutil
import stat
import subprocess
import tempfile
import threading
import time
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


def scoped(
    name: str,
    seconds: int,
    argv: list[str],
    *,
    mem_max: str | None = None,
    kill_after: int = 15,
    stdout=None,
    env: dict | None = None,
    on_start=None,
) -> int:
    """Runs argv in scope kfpcheck-<pid>-NAME under `timeout`. Returns its exit code, 124 when it timed out.
    ON_START(pid), if given, is called once the scope's process exists (the load monitor of a job)."""
    if not valid_name(name):
        raise ValueError(f"bad scope name {name!r}")
    if type(seconds) is not int or seconds <= 0:
        raise ValueError(f"bad seconds {seconds!r}")
    u = unit(name)
    _stop(f"{u}.scope")
    limits = ["-p", "TimeoutStopSec=15", "-p", "MemorySwapMax=0"] + (["-p", f"MemoryMax={mem_max}"] if mem_max else [])
    cmd = [
        "systemd-run",
        "--user",
        "--scope",
        f"--unit={u}",
        "-q",
        *limits,
        "timeout",
        f"--kill-after={kill_after}",
        str(seconds),
        *argv,
    ]
    try:
        p = subprocess.Popen(
            cmd,
            start_new_session=True,
            stdout=stdout,
            env=env,
            stderr=subprocess.STDOUT if stdout is not None else None,
        )
        if on_start is not None:
            on_start(p.pid)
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
    listed = _systemctl(
        "list-units", "--plain", "--no-legend", "--state=active,activating,deactivating", "kfpcheck-*"
    ).stdout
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
        remove_tree(path)
    path.mkdir(parents=True)
    return path


def remove_tree(path: Path) -> None:
    """Removes a real folder and everything in it, including folders a job made unreadable (chmod 000): each
    folder is made the user's again (u+rwx) before it is entered. Never follows a link."""
    path = Path(path)
    if path.is_symlink() or not path.is_dir():
        raise ValueError(f"not a real folder: {path}")
    os.chmod(path, 0o700)
    for top, dirs, _ in os.walk(path):  # top-down: a folder is opened after its parent's turn
        for d in dirs:
            p = os.path.join(top, d)
            if not os.path.islink(p):
                os.chmod(p, 0o700)
    shutil.rmtree(path)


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
    return [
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
        *flags,
        str(config.SIF),
        "bash",
        str(script),
        *map(str, args),
    ]


def in_container(
    name: str,
    seconds: int,
    binds: list[tuple[str, Path]],
    script: Path,
    args: list,
    *,
    log: Path,
    env: dict | None = None,
    mem_max: str | None = None,
    kill_after: int = 15,
    on_start=None,
) -> int:
    """Runs SCRIPT ARGS in the container (BINDS only) in scope kfpcheck-<pid>-NAME, its output in LOG. The
    container's /tmp is a fresh SHM/ctmp-* folder, removed by its exact path afterwards, also when the job is
    killed. Returns the exit code, 124 when it timed out."""
    if not shm_ok():
        raise ValueError(f"RAM work area {config.SHM} is not a private folder of this user")
    ctmp = Path(tempfile.mkdtemp(prefix="ctmp-", dir=config.SHM))
    try:
        argv = container_argv(binds, ctmp, script, args)
        with Path(log).open("w") as out:
            return scoped(
                name, seconds, argv, mem_max=mem_max, kill_after=kill_after, stdout=out, env=env, on_start=on_start
            )
    finally:
        try:
            remove_tree(ctmp)
        except (OSError, ValueError):
            pass


# ---- one job of one side ----

MEM = re.compile(r"[1-9][0-9]*[KMG]")
JOB_SCRIPT = config.PACKAGE / "container" / "run_job.sh"


def job_timeout(nevents: int) -> int:
    """3 x the measured cost (about 100 s start-up + 0.4 s/event), at least 600 s."""
    return max(600, 3 * (100 + 4 * nevents // 10))


def _busy_ticks() -> int:
    with open("/proc/stat") as f:
        v = f.readline().split()
    return sum(int(v[i]) for i in (1, 2, 3, 6, 7, 8))  # user nice system irq softirq steal


def _job_usec(pid: int) -> int | None:
    try:
        group = Path(f"/proc/{pid}/cgroup").read_text().strip().split(":", 2)[2]
        for line in Path(f"/sys/fs/cgroup{group}/cpu.stat").read_text().splitlines():
            if line.startswith("usage_usec "):
                return int(line.split()[1])
    except (OSError, IndexError, ValueError):
        pass
    return None


class CpuMonitor(threading.Thread):
    """Every INTERVAL s while PID lives (at most MAX_SAMPLES times): machine-wide busy cores and the cores used
    by PID's cgroup, one row "t,machine_busy_cores,job_cores". Load inside WSL only (not Windows programs)."""

    def __init__(self, pid: int, csv: Path, max_samples: int, interval: float = 5.0):
        super().__init__(daemon=True)
        self.pid, self.csv, self.max_samples, self.interval = pid, Path(csv), max_samples, interval
        self._halt = threading.Event()

    def stop(self) -> None:
        self._halt.set()

    def run(self) -> None:
        hz = os.sysconf("SC_CLK_TCK")
        with self.csv.open("w") as f:
            f.write("t,machine_busy_cores,job_cores\n")
            t0, b0, j0 = time.time(), _busy_ticks(), _job_usec(self.pid)
            for _ in range(self.max_samples):
                if self._halt.wait(self.interval) or not _alive(self.pid):
                    break
                t1, b1, j1 = time.time(), _busy_ticks(), _job_usec(self.pid)
                if j1 is None:
                    break
                if j0 is not None and j1 >= j0:  # a job that just moved into its scope restarts its counter
                    dt = t1 - t0
                    f.write(f"{t1:.1f},{(b1 - b0) / hz / dt:.2f},{(j1 - j0) / 1e6 / dt:.2f}\n")
                    f.flush()
                t0, b0, j0 = t1, b1, j1


def _unsafe_entries(out: Path) -> list[str]:
    """Entries the job left that are not a regular file or a real folder (symlinks, pipes, devices)."""
    bad = []

    def unreadable(err: OSError) -> None:  # a folder the walk cannot open could hide anything
        bad.append(str(err.filename))

    for top, dirs, files in os.walk(out, onerror=unreadable):  # does not follow symlinks
        for name in dirs + files:
            mode = os.lstat(os.path.join(top, name)).st_mode
            if not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
                bad.append(os.path.join(top, name))
    return bad


def _perf_finish(out: Path, host: Path) -> None:
    """Adds to OUT/perf.txt the KFParticle modules' time and the ROOT process's peak memory (both printed by the
    macro) and the average machine load not used by the job (the monitor's samples)."""
    perf = out / "perf.txt"
    if not perf.is_file():
        return
    log = (host / "job.log").read_text(errors="replace")
    lines = []
    ms = re.findall(r"^KFPCHECK_KFP_MS ([0-9.e+-]+)$", log, re.M)
    if ms:
        try:
            lines.append(f"kfp_s={float(ms[-1]) / 1000:.3f}")
        except ValueError:
            pass
    kb = re.findall(r"^KFPCHECK_MAXRSS\s*([0-9]+) kB$", log, re.M)
    if kb:
        lines.append(f"mem_peak_bytes={int(kb[-1]) * 1024}")
    other = []
    try:
        with (host / "cpu_monitor.csv").open() as f:
            for row in list(f)[1:]:
                _, busy, job = row.strip().split(",")
                other.append(max(0.0, float(busy) - float(job)))
    except (OSError, ValueError):
        pass
    lines.append(f"other_load={sum(other) / len(other) if other else 0:.2f}")
    with perf.open("a") as f:
        f.write("".join(line + "\n" for line in lines))


def run_side(
    name: str,
    prefix: Path,
    nevents: int,
    conditions: Path,
    *,
    macros: Path | None = None,
    mem_max: str = "3200M",
    timeout: int | None = None,
    scenario: Path | None = None,
) -> int:
    """Runs the reference macro on NEVENTS events of the DST with the KFParticle build in PREFIX, in the container,
    in scope kfpcheck-<pid>-NAME (memory cap, no swap, time limit). Output in SHM/run/NAME, host files (log, load
    samples) in SHM/host/NAME. Returns 0 ok, 124 timed out, 3 unsafe output, otherwise the job's exit.
    SCENARIO: a failure scenario file; its folder's .C files are copied next to the macros and the macro loads it.
    Without it the job gets no KFPCHECK_SCENARIO, even if this process's environment has one."""
    if not valid_name(name) or type(nevents) is not int or nevents <= 0 or not MEM.fullmatch(mem_max):
        raise ValueError("bad job arguments")
    if timeout is not None and (type(timeout) is not int or timeout <= 0):
        raise ValueError(f"bad timeout {timeout!r}")
    cfg = config.load()
    config.require(cfg, "dst", "kappa_csv")
    if cfg.kappa_csv.parent != cfg.dst.parent:
        raise ValueError("KFPCHECK_KAPPA_CSV must be in the DST's folder (the only input folder the job sees)")
    prefix, conditions = Path(prefix), Path(conditions)
    out, host, ref = shmdir(f"run/{name}"), shmdir(f"host/{name}"), shmdir(f"macros-{name}")
    for macro in Path(macros or config.MACROS).glob("*.C"):
        shutil.copy(macro, ref)
    if scenario is not None:
        for macro in Path(scenario).parent.glob("*.C"):
            shutil.copy(macro, ref)
    seconds = timeout or job_timeout(nevents)
    monitor = None

    def start_monitor(pid: int) -> None:
        nonlocal monitor
        monitor = CpuMonitor(pid, host / "cpu_monitor.csv", seconds // 5 + 12)
        monitor.start()

    try:
        env = {**os.environ, "KFPCHECK_KAPPA_CSV": str(cfg.kappa_csv), "KFPCHECK_CONDITIONS": str(conditions)}
        for key in ("KFPCHECK_SCENARIO", "APPTAINERENV_KFPCHECK_SCENARIO", "SINGULARITYENV_KFPCHECK_SCENARIO"):
            env.pop(key, None)  # apptainer passes the prefixed names into the container too
        if scenario is not None:
            env["KFPCHECK_SCENARIO"] = str(ref / Path(scenario).name)
        rc = in_container(
            name,
            seconds,
            [
                ("ro", cfg.dst.parent),
                ("ro", ref),
                ("ro", JOB_SCRIPT.parent),
                ("ro", conditions.parent),
                ("ro", prefix),
                ("rw", out),
            ],
            JOB_SCRIPT,
            [config.SETUP, cfg.release, prefix, ref, nevents, cfg.dst, out],
            log=host / "job.log",
            env=env,
            mem_max=mem_max,
            kill_after=30,
            on_start=start_monitor,
        )
    finally:
        if monitor is not None:
            monitor.stop()
            monitor.join(timeout=10)
        try:
            remove_tree(ref)
        except (OSError, ValueError):
            pass
    # the job could write its output folder: before the host reads or writes there, nothing in it may be a
    # symlink, pipe or device, and job.log is the host's (the container is gone by now)
    with (host / "job.log").open("a") as log:
        unsafe = _unsafe_entries(out)
        if unsafe:
            log.write(f"KFPCHECK_UNSAFE_OUTPUT: {' '.join(unsafe[:3])}\n")
            rc = 3
        elif os.path.lexists(out / "job.log"):
            log.write("KFPCHECK_UNSAFE_OUTPUT: job wrote job.log\n")
            rc = 3
        log.write(f"KFPCHECK_JOB_EXIT {rc}\n")
    if rc != 3:
        shutil.copyfile(host / "job.log", out / "job.log")
        _perf_finish(out, host)
    return rc


def no_leftovers() -> bool:
    """No kfpcheck scope is active, activating or deactivating (waits up to 5 s for one that is stopping)."""
    for _ in range(5):
        listed = _systemctl(
            "list-units", "--plain", "--no-legend", "--state=active,activating,deactivating", "kfpcheck-*"
        ).stdout
        if not listed.strip():
            return True
        time.sleep(1)
    return False
