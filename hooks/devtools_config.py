"""The private settings of dev-tools: config.local.toml next to this repo's root (git-ignored).

Every key is optional and defaults to "". An unknown key is refused, so a typo can't silently switch a check off.
DEVTOOLS_CONFIG names another file (the tests use it).
"""
import os
import tomllib
from pathlib import Path

KEYS = ("WSL_DISTRO", "SPHENIX_RELEASE", "PRIVATE_PATTERNS", "KFPCHECK_DST", "KFPCHECK_KAPPA_CSV",
        "KFPCHECK_CDB_TIMESTAMP", "KFPCHECK_PROXY_PORT", "KFPCHECK_TUNNEL_HINT", "KFPCHECK_CVMFS_KEY",
        "KFPCHECK_CVMFS_SERVER")
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config.local.toml"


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
