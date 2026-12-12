"""The conditions table: every CDB payload path for one global tag and timestamp, which the jobs always read (they
never use the tunnel). It is refreshed through the tunnel only when it is older than MAX_DAYS, missing (a new
release means a new file name), or --refresh is given, so most checks need no tunnel.

The tunnel is a SOCKS proxy on a loopback port. A listener on that port that is not loopback-only is a FAIL before
anything is dumped. A dump replaces the table only with a valid file that has every payload the old table had: a
failed or half dump leaves the old one.
The timestamp, port and tunnel hint are private (config.local.toml).
"""

import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from kfpcheck import config, jobs
from kfpcheck.errors import Fail

TAG = "newcdbtag"
MAX_DAYS = 7
PAYLOAD_PREFIX = "/cvmfs/sphenix.sdcc.bnl.gov/calibrations/"
KEY = re.compile(r"[A-Za-z0-9_.-]+")
DUMP_SCRIPT = config.PACKAGE / "container" / "dump_conditions.sh"


def _cfg(*required: str) -> config.Config:
    cfg = config.load()
    try:
        config.require(cfg, *required)
    except config.ConfigError as e:
        raise Fail("conditions", str(e)) from None
    return cfg


def table_path() -> Path:
    cfg = _cfg("cdb_timestamp")
    return config.WORK / "conditions" / f"{TAG}_{cfg.cdb_timestamp}_{cfg.release}.txt"


def _ss_output(port: int) -> str:
    return subprocess.run(["ss", "-ltnH", f"sport = :{port}"], capture_output=True, text=True, timeout=30).stdout


def proxy_state(ss_lines: str | None = None) -> str:
    """ "loopback", "exposed" (any listener on the port beyond 127.0.0.1 and ::1) or "none"."""
    port = _cfg("proxy_port").proxy_port
    if ss_lines is None:
        ss_lines = _ss_output(port)
    addresses = [line.split()[3] for line in ss_lines.splitlines() if len(line.split()) > 3]
    if not addresses:
        return "none"
    loopback = {f"127.0.0.1:{port}", f"[::1]:{port}"}
    return "loopback" if all(a in loopback for a in addresses) else "exposed"


def validate(path: Path) -> str | None:
    """Why the table at PATH is bad, or None. Every line that is not blank or a comment must be "<key> <path>",
    the path inside the calibrations area with no "..", and there must be at least one."""
    path = Path(path)
    if not path.is_file():
        return f"no file {path}"
    good = 0
    for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.split()
        if (
            len(fields) != 2
            or not KEY.fullmatch(fields[0])
            or not fields[1].startswith(PAYLOAD_PREFIX)
            or ".." in fields[1]
        ):
            return f"bad line {n}: {line}"
        good += 1
    return None if good else "no payload lines"


def _keys(path: Path) -> set[str]:
    return {
        line.split()[0]
        for line in Path(path).read_text(errors="replace").splitlines()
        if line.strip() and not line.startswith("#")
    }


def age_days(path: Path) -> int:
    return int((time.time() - Path(path).stat().st_mtime) // 86400)


def _tunnel_state(cfg: config.Config) -> str:
    state = proxy_state()
    if state == "exposed":
        raise Fail("conditions", f"proxy on port {cfg.proxy_port} is not loopback-only; {cfg.tunnel_hint}")
    return state


def plan(offline: bool, refresh: bool) -> str:
    """What to do about the table before the jobs: "use" (young enough, or --offline), "refresh" (old or missing,
    or --refresh, and the tunnel is up) or "stale" (old, the tunnel down: used with a warning)."""
    table = table_path()
    tunnel = False
    cfg = config.load()
    if not offline:
        cfg = _cfg("proxy_port")
        tunnel = _tunnel_state(cfg) == "loopback"
    if table.exists():
        reason = validate(table)
        if reason:
            raise Fail("conditions", f"conditions table is invalid: {table} ({reason})")
    if refresh:
        if not tunnel:
            raise Fail("conditions", f"--refresh needs the tunnel; {cfg.tunnel_hint}")
        return "refresh"
    if not table.exists():
        if not tunnel:
            raise Fail(
                "conditions",
                "no conditions table yet: run once with the tunnel up, without --offline; " + cfg.tunnel_hint,
            )
        return "refresh"
    if offline or age_days(table) < MAX_DAYS:
        return "use"
    return "refresh" if tunnel else "stale"


def dump(out: Path, log: Path) -> bool:
    """Writes every payload for the tag and timestamp through the tunnel and makes it the table at OUT, only if
    the result is valid. False (OUT unchanged) when the dump fails or is invalid; its log is LOG."""
    cfg = _cfg("cdb_timestamp", "proxy_port")
    if _tunnel_state(cfg) != "loopback":
        return False
    proxy = f"socks5h://127.0.0.1:{cfg.proxy_port}"
    env = {
        **os.environ,
        "ALL_PROXY": proxy,
        "HTTPS_PROXY": proxy,
        "https_proxy": proxy,
        "NO_PROXY": "localhost,127.0.0.1",
    }
    work = jobs.shmdir("conditions-dump")
    try:
        result = work / "table.txt"
        rc = jobs.in_container(
            "conditions-dump",
            1200,
            [("ro", config.MACROS), ("ro", DUMP_SCRIPT.parent), ("rw", work)],
            DUMP_SCRIPT,
            [config.SETUP, cfg.release, config.MACROS, TAG, cfg.cdb_timestamp, result],
            log=log,
            env=env,
        )
        if rc != 0:
            return False
        reason = validate(result)
        if reason:
            with Path(log).open("a") as f:
                f.write(f"KFPCHECK_INVALID_TABLE {reason}\n")
            return False
        out = Path(out)
        lost = sorted(_keys(out) - _keys(result)) if out.is_file() else []
        if lost:  # a dump cut short (the tunnel dropped) can still exit 0: never trade a full table for less
            with Path(log).open("a") as f:
                f.write(f"KFPCHECK_SHORT_TABLE missing {' '.join(lost)}\n")
            return False
        out.parent.mkdir(parents=True, exist_ok=True)
        staged = out.with_name(f"{out.name}.new.{os.getpid()}")  # same folder as OUT, so the replace is atomic
        shutil.copyfile(result, staged)
        os.chmod(staged, 0o644)
        os.replace(staged, out)
        return True
    finally:
        jobs.remove_tree(work)
