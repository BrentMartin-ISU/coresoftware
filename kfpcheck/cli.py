"""kfpcheck check [--events N] [--offline] [--refresh] [--no-scenarios] [--base SHA]
kfpcheck status
kfpcheck refresh-conditions
kfpcheck install

One line per stage ("stage: text") or "FAIL <stage>: <reason>"; exit 0 PASS, 3 CHANGED, 1 FAIL. This module holds
the arguments and the preflight; the stages after it are in check.py.
"""

import os
import re
import shutil
import time
from dataclasses import dataclass
from pathlib import Path

from kfpcheck import check as stages
from kfpcheck import conditions, config, install, jobs, lifetime, status
from kfpcheck.errors import Fail
from kfpcheck.lock import Busy, Lock

DST_EVENTS = 989
MIN_FREE = 20 * 1000**3
KEEP_RUNS = 10
COUNT = re.compile(r"[1-9][0-9]*")
SHA = re.compile(r"[0-9a-fA-F]{7,40}")


@dataclass
class Options:
    events: int = DST_EVENTS
    offline: bool = False
    refresh: bool = False
    scenarios: bool = True
    base: str | None = None


def parse(args: list[str]) -> Options:
    o, i = Options(), 0
    while i < len(args):
        a = args[i]
        if a == "--events":
            if i + 1 >= len(args) or not COUNT.fullmatch(args[i + 1]):
                raise Fail("args", "--events needs a positive whole number")
            o.events, i = int(args[i + 1]), i + 1
        elif a == "--base":
            if i + 1 >= len(args) or not SHA.fullmatch(args[i + 1]):
                raise Fail("args", "--base needs a commit sha (7-40 hex digits)")
            o.base, i = args[i + 1], i + 1
        elif a in ("--offline", "--refresh", "--no-scenarios"):
            setattr(
                o,
                {"--offline": "offline", "--refresh": "refresh", "--no-scenarios": "scenarios"}[a],
                a != "--no-scenarios",
            )
        else:
            raise Fail("args", "unknown argument (use --events N, --offline, --refresh, --no-scenarios, --base SHA)")
        i += 1
    if o.offline and o.refresh:
        raise Fail("args", "--offline and --refresh exclude each other")
    return o


def human(n: int) -> str:
    return f"{n / 2**30:.1f}GiB"


def free_bytes() -> int:
    """WSL's disk is a growable file on C:, so its own free space overstates the room: the smaller of the two."""
    config.WORK.mkdir(parents=True, exist_ok=True)
    return min(st.f_bavail * st.f_frsize for st in map(os.statvfs, (config.WORK, "/mnt/c")))


def new_run_folder():
    runs = config.WORK / "runs"
    run = runs / time.strftime("%Y%m%d-%H%M%S")
    run.mkdir(parents=True, exist_ok=True)
    old = sorted(p for p in runs.iterdir() if p.name.startswith("2") and p.is_dir() and not p.is_symlink())
    for p in old[:-KEEP_RUNS]:
        shutil.rmtree(p)
    return run


def preflight(lock: Lock) -> tuple[Path, str]:
    try:
        lock.__enter__()
    except Busy:
        raise Fail("preflight", "another check is running") from None
    free = free_bytes()
    if free < MIN_FREE:
        raise Fail("preflight", f"only {human(free)} free in WSL, need 20 GB")
    cfg = config.load()
    try:
        config.require(cfg, "dst", "kappa_csv")
    except config.ConfigError as e:
        raise Fail("preflight", str(e)) from None
    if not os.access(cfg.dst, os.R_OK):
        raise Fail("preflight", f"DST not readable: {cfg.dst}")
    if not os.access(cfg.kappa_csv, os.R_OK):
        raise Fail("preflight", f"kappa CSV not readable: {cfg.kappa_csv}")
    if not os.access(config.SIF, os.R_OK):
        raise Fail("preflight", f"container image not readable (is CVMFS mounted?): {config.SIF}")
    run = new_run_folder()
    try:
        jobs.shmdir("stage")
    except ValueError:
        raise Fail("preflight", f"RAM work area {config.SHM} is not a private folder of this user") from None
    return run, f"preflight: ok, {human(free)} free, logs in {run}"


def check(options: Options, lock: Lock) -> int:
    try:
        run, line = preflight(lock)
        lifetime.log_to(run / "check.log")
        lifetime._say(line)
        return stages.run(options, run)
    except Fail as f:
        lifetime._say(str(f))
        return 1
    finally:
        lifetime.log_to(None)


def refresh_conditions(lock: Lock) -> int:
    """Refreshes the conditions table through the tunnel, under the check's lock."""
    try:
        try:
            lock.__enter__()
        except Busy:
            raise Fail("conditions", "another check is running") from None
        conditions.plan(offline=False, refresh=True)
        table = conditions.table_path()
        log = table.parent / "refresh.log"
        table.parent.mkdir(parents=True, exist_ok=True)
        if not conditions.dump(table, log):
            raise Fail("conditions", f"the dump through the tunnel failed (log: {log})")
        lifetime._say("conditions: table refreshed through the tunnel")
        return 0
    except Fail as f:
        lifetime._say(str(f))
        return 1


def main(argv: list[str]) -> int:
    try:
        if not argv or argv[0] not in ("check", "status", "refresh-conditions", "install"):
            raise Fail("args", "unknown command (use: check, status, refresh-conditions, install)")
        if argv[0] != "check" and len(argv) > 1:
            raise Fail("args", f"{argv[0]} takes no arguments")
        options = parse(argv[1:]) if argv[0] == "check" else None
    except Fail as f:
        print(f)
        return 1
    if argv[0] == "status":  # reads only: not a check, never takes the lock
        for line in status.report():
            print(line)
        return 0
    if argv[0] == "install":  # changes the machine's setup, not a check: no lock, no RAM area
        try:
            return install.install(config.load(), install.urllib_fetch)
        except (Fail, config.ConfigError) as f:
            print(f if isinstance(f, Fail) else Fail("install", str(f)))
            return 1
    lock = Lock()
    if options is None:
        return lifetime.guarded(lambda: refresh_conditions(lock), lock)
    return lifetime.guarded(lambda: check(options, lock), lock)
