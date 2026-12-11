"""The harness's settings and folders.

Private values (the DST and kappa CSV paths) come only from config.local.toml, read through hooks/devtools_config.py,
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
SETUP = Path("/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/bin/sphenix_setup.sh")
PACKAGE = Path(__file__).resolve().parent

KEY_OF = {"dst": "KFPCHECK_DST", "kappa_csv": "KFPCHECK_KAPPA_CSV"}


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Config:
    dst: Path | None
    kappa_csv: Path | None
    release: str
    distro: str


def load() -> Config:
    raw = load_config()
    as_path = lambda key: Path(raw[key]) if raw.get(key) else None  # noqa: E731
    return Config(dst=as_path("KFPCHECK_DST"), kappa_csv=as_path("KFPCHECK_KAPPA_CSV"),
                  release=raw.get("SPHENIX_RELEASE") or "ana.590", distro=raw.get("WSL_DISTRO") or "Ubuntu")


def require(cfg: Config, *names: str) -> None:
    for name in names:
        if getattr(cfg, name) is None:
            raise ConfigError(f"set {KEY_OF[name]} in config.local.toml")
