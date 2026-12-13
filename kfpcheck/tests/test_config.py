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


def test_paths():
    assert config.WORK == Path.home() / "kfpcheck"
    assert config.SHM.name == "kfpcheck" and str(config.SHM).startswith("/run/user/")
    assert config.LOCK == config.WORK / "check.lock"


@pytest.mark.parametrize(
    "line",
    [
        "KFPCHECK_CDB_TIMESTAMP = 'abc'",
        "KFPCHECK_PROXY_PORT = 70000",
        "KFPCHECK_PROXY_PORT = 0",
        "KFPCHECK_CDB_TIMESTAMP = '-5'",
    ],
)
def test_keys_validated(tmp_path, monkeypatch, line):
    f = tmp_path / "c.toml"
    f.write_text(line + "\n")
    monkeypatch.setenv("DEVTOOLS_CONFIG", str(f))
    with pytest.raises(config.ConfigError):
        config.load()


def test_conditions_keys_read(tmp_path, monkeypatch):
    f = tmp_path / "c.toml"
    f.write_text("KFPCHECK_CDB_TIMESTAMP = 12345\nKFPCHECK_PROXY_PORT = 4321\nKFPCHECK_TUNNEL_HINT = 'start it'\n")
    monkeypatch.setenv("DEVTOOLS_CONFIG", str(f))
    cfg = config.load()
    assert (cfg.cdb_timestamp, cfg.proxy_port, cfg.tunnel_hint) == (12345, 4321, "start it")


def test_check_paths():
    assert config.REPO == config.PACKAGE.parent.parent / "coresoftware"
    assert config.PKG == config.REPO / "offline" / "packages" / "KFParticle_sPHENIX"
    assert config.MACROS == config.PACKAGE / "macros"


def test_stress_repo_default():
    assert config.STRESS_REPO == config.PACKAGE.parent.parent / "coresoftware-stress"
