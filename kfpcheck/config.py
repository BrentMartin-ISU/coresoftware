"""The harness's settings and folders.

Private values (the DST and kappa CSV paths, the conditions timestamp, proxy port and tunnel hint) come only from config.local.toml, read through hooks/devtools_config.py,
so the hooks and the harness share one file. The folders sit beside the old harness's (~/kfp_check), which keeps
running until the cutover; the two share only its lock file, so they never run at the same time.
"""
import os
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
from devtools_config import load_config  # noqa: E402  (hooks/ is not a package)

WORK = Path.home() / "kfpcheck"                       # builds, runs, history, the conditions table
SHM = Path(f"/run/user/{os.getuid()}/kfpcheck") if hasattr(os, "getuid") else Path("/run/user/0/kfpcheck")
OLD_LOCK = Path.home() / "kfp_check" / "check.lock"   # the old harness's lock: one check at a time, old or new
SIF = Path("/cvmfs/sphenix.sdcc.bnl.gov/singularity/sdcc_a9.sif")
STACK = Path("/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0")  # the sPHENIX stack: releases in STACK/release
SETUP = STACK / "opt" / "sphenix" / "core" / "bin" / "sphenix_setup.sh"
PACKAGE = Path(__file__).resolve().parent
REPO = PACKAGE.parent.parent / "coresoftware"          # the checkout beside dev-tools (Part 1's side-by-side contract)
PKG = REPO / "offline" / "packages" / "KFParticle_sPHENIX"
MACROS = PACKAGE / "macros"                            # the reference and analysis macros the jobs run
SCENARIOS = PACKAGE / "failure_scenarios"             # the failure scenarios and their .expect files

KEY_OF = {"dst": "KFPCHECK_DST", "kappa_csv": "KFPCHECK_KAPPA_CSV", "cdb_timestamp": "KFPCHECK_CDB_TIMESTAMP",
          "proxy_port": "KFPCHECK_PROXY_PORT", "cvmfs_key": "KFPCHECK_CVMFS_KEY",
          "cvmfs_server": "KFPCHECK_CVMFS_SERVER"}


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Config:
    dst: Path | None
    kappa_csv: Path | None
    release: str
    distro: str
    cdb_timestamp: int | None = None    # the conditions timestamp (a run number)
    proxy_port: int | None = None       # the loopback SOCKS port of the conditions tunnel
    tunnel_hint: str = ""               # how to start the tunnel, shown when it is down
    cvmfs_key: Path | None = None       # the CVMFS repository key (install)
    cvmfs_server: str | None = None     # the CVMFS server URL with @fqrn@ (install)


def _number(raw: dict, key: str, low: int, high: int | None = None) -> int | None:
    text = raw.get(key) or ""
    if not text:
        return None
    if not text.isdigit() or int(text) < low or (high is not None and int(text) > high):
        raise ConfigError(f"{key} in config.local.toml must be a whole number"
                          + (f" from {low} to {high}" if high else f" of at least {low}"))
    return int(text)


def load() -> Config:
    raw = load_config()
    as_path = lambda key: Path(raw[key]) if raw.get(key) else None  # noqa: E731
    return Config(dst=as_path("KFPCHECK_DST"), kappa_csv=as_path("KFPCHECK_KAPPA_CSV"),
                  release=raw.get("SPHENIX_RELEASE") or "ana.590", distro=raw.get("WSL_DISTRO") or "Ubuntu",
                  cdb_timestamp=_number(raw, "KFPCHECK_CDB_TIMESTAMP", 1),
                  proxy_port=_number(raw, "KFPCHECK_PROXY_PORT", 1, 65535),
                  tunnel_hint=raw.get("KFPCHECK_TUNNEL_HINT") or "",
                  cvmfs_key=as_path("KFPCHECK_CVMFS_KEY"), cvmfs_server=raw.get("KFPCHECK_CVMFS_SERVER") or None)


def require(cfg: Config, *names: str) -> None:
    for name in names:
        if getattr(cfg, name) is None:
            raise ConfigError(f"set {KEY_OF[name]} in config.local.toml")
