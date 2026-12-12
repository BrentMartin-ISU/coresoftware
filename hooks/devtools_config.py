"""The settings of dev-tools: the private ones from config.local.toml next to this repo's root (git-ignored), and
the sPHENIX stack's location and the WSL distribution, which the hooks, tidy and kfpcheck share.

Every key is optional and defaults to "". An unknown key is refused, so a typo can't silently switch a check off.
DEVTOOLS_CONFIG names another file (the tests use it).
"""

import os
import tomllib
from pathlib import Path

KEYS = (
    "WSL_DISTRO",
    "SPHENIX_RELEASE",
    "PRIVATE_PATTERNS",
    "KFPCHECK_DST",
    "KFPCHECK_KAPPA_CSV",
    "KFPCHECK_CDB_TIMESTAMP",
    "KFPCHECK_PROXY_PORT",
    "KFPCHECK_TUNNEL_HINT",
    "KFPCHECK_CVMFS_KEY",
    "KFPCHECK_CVMFS_SERVER",
)
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config.local.toml"

# The sPHENIX stack on CVMFS (WSL paths, kept as text so they read the same on Windows): releases in STACK/release.
STACK = "/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0"
SETUP = STACK + "/opt/sphenix/core/bin/sphenix_setup.sh"
DEFAULT_RELEASE = "ana.590"
DEFAULT_DISTRO = "Ubuntu"  # the WSL distribution that has the stack


def load_config(path: Path | None = None) -> dict[str, str]:
    path = Path(path or os.environ.get("DEVTOOLS_CONFIG") or DEFAULT_PATH)
    config = dict.fromkeys(KEYS, "")
    if not path.is_file():
        return config
    with open(path, "rb") as f:
        values = tomllib.load(f)
    for key, value in values.items():
        if key not in KEYS:
            raise ValueError(f"unknown key in {path}: {key}")
        config[key] = str(value)
    return config


def release(config: dict[str, str]) -> str:
    """The pinned release: SPHENIX_RELEASE, else DEFAULT_RELEASE."""
    return config.get("SPHENIX_RELEASE") or DEFAULT_RELEASE


def distro(config: dict[str, str]) -> str:
    """The WSL distribution: WSL_DISTRO, else DEFAULT_DISTRO."""
    return config.get("WSL_DISTRO") or DEFAULT_DISTRO
