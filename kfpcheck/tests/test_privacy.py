"""No private value of this machine's config.local.toml is in a file dev-tools tracks (the spec's Privacy table)."""
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from kfpcheck import config

ROOT = config.PACKAGE.parent
LOCAL = ROOT / "config.local.toml"


def private_values() -> list[str]:
    cfg = config.load()
    values = [str(cfg.dst) if cfg.dst else "", str(cfg.kappa_csv) if cfg.kappa_csv else "",
              str(cfg.cdb_timestamp) if cfg.cdb_timestamp else "", cfg.tunnel_hint,
              str(cfg.cvmfs_key) if cfg.cvmfs_key else "", cfg.cvmfs_server or ""]
    if cfg.cvmfs_server:
        values.append(urlsplit(cfg.cvmfs_server).hostname or "")
    if cfg.dst:
        values.append(cfg.dst.name)
        runs = re.findall(r"-(\d{6,})-", cfg.dst.name)  # the run number in a DST name, zero-padded
        values += runs + [str(int(r)) for r in runs]
    return [v for v in values if v]


def private_numbers() -> list[str]:
    """Short numbers (the proxy port) are private too, but match only as a whole number."""
    cfg = config.load()
    numbers = [str(cfg.proxy_port)] if cfg.proxy_port else []
    return numbers


def private_ports() -> list[str]:
    """The CVMFS server's port, as it appears in a URL (":<port>"): the bare number is also the cache size."""
    cfg = config.load()
    port = urlsplit(cfg.cvmfs_server).port if cfg.cvmfs_server else None
    return [f":{port}"] if port else []


def test_no_private_values():
    if not LOCAL.is_file():
        pytest.skip("no config.local.toml on this machine")
    win = subprocess.run(["wslpath", "-w", str(ROOT)], capture_output=True, text=True, check=True).stdout.strip()
    tracked = subprocess.run(["git.exe", "--no-optional-locks", "-C", win, "ls-files", "-z"], capture_output=True,
                             check=True, timeout=60).stdout
    values = private_values()
    assert values, "config.local.toml has no private values to look for"
    found = []
    for name in tracked.decode().split("\0"):
        path = ROOT / name
        if not name or not path.is_file():
            continue
        text = path.read_text(errors="replace")
        found += [f"{name}: value #{i}" for i, v in enumerate(values) if v in text]
        found += [f"{name}: a private number" for v in private_numbers() if re.search(rf"\b{v}\b", text)]
        found += [f"{name}: a private port" for v in private_ports() if re.search(rf"{v}\b", text)]
    assert not found, found
