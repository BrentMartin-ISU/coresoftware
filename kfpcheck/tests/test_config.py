"""kfpcheck.config: the harness's settings from config.local.toml, and its folders (side by side with the old one)."""
from pathlib import Path

import pytest

from kfpcheck import config


@pytest.fixture
def empty(tmp_path, monkeypatch):
    monkeypatch.setenv("DEVTOOLS_CONFIG", str(tmp_path / "none.toml"))


def test_defaults_and_required(empty):
    cfg = config.load()
    assert cfg.release == "ana.590" and cfg.distro == "Ubuntu"
    with pytest.raises(config.ConfigError, match="KFPCHECK_DST"):
        config.require(cfg, "dst")


def test_values_read(tmp_path, monkeypatch):
    f = tmp_path / "c.toml"
    f.write_text("KFPCHECK_DST = '/data/x.root'\nKFPCHECK_KAPPA_CSV = '/data/k.csv'\nSPHENIX_RELEASE = 'ana.600'\n")
    monkeypatch.setenv("DEVTOOLS_CONFIG", str(f))
    cfg = config.load()
    assert (cfg.dst, cfg.kappa_csv, cfg.release) == (Path("/data/x.root"), Path("/data/k.csv"), "ana.600")
    config.require(cfg, "dst", "kappa_csv")


def test_paths_side_by_side():
    assert config.WORK == Path.home() / "kfpcheck"
    assert config.SHM.name == "kfpcheck" and str(config.SHM).startswith("/run/user/")
    assert config.OLD_LOCK == Path.home() / "kfp_check" / "check.lock"
