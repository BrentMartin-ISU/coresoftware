"""devtools_config.load_config: the private settings, from config.local.toml (git-ignored)."""
import pytest

from devtools_config import load_config

DEFAULTS = {"KFPCHECK_DST": "", "KFPCHECK_KAPPA_CSV": "", "WSL_DISTRO": "", "SPHENIX_RELEASE": "", "PRIVATE_PATTERNS": "",
            "KFPCHECK_CDB_TIMESTAMP": "", "KFPCHECK_PROXY_PORT": "", "KFPCHECK_TUNNEL_HINT": "",
            "KFPCHECK_CVMFS_KEY": "", "KFPCHECK_CVMFS_SERVER": ""}


def test_missing_file_gives_defaults(tmp_path):
    assert load_config(tmp_path / "none.toml") == DEFAULTS


def test_values_read(tmp_path):
    f = tmp_path / "c.toml"
    f.write_text("PRIVATE_PATTERNS = 'a[.]b'\n")
    assert load_config(f)["PRIVATE_PATTERNS"] == "a[.]b"


def test_unknown_key_refused(tmp_path):
    f = tmp_path / "c.toml"
    f.write_text('FOO = "x"\n')
    with pytest.raises(ValueError, match="unknown key"):
        load_config(f)


def test_env_override(tmp_path, monkeypatch):
    f = tmp_path / "other.toml"
    f.write_text('WSL_DISTRO = "Other"\n')
    monkeypatch.setenv("DEVTOOLS_CONFIG", str(f))
    assert load_config()["WSL_DISTRO"] == "Other"


def test_llvm_bin_retired(tmp_path):
    # the hooks use the pinned clang-format in .venv; a leftover LLVM_BIN line must be noticed, not silently ignored
    f = tmp_path / "c.toml"
    f.write_text('LLVM_BIN = "x"\n')
    with pytest.raises(ValueError, match="unknown key"):
        load_config(f)


def test_harness_keys_accepted(tmp_path):
    f = tmp_path / "c.toml"
    f.write_text("KFPCHECK_DST = '/data/x.root'\nKFPCHECK_KAPPA_CSV = '/data/k.csv'\n")
    assert load_config(f)["KFPCHECK_DST"] == "/data/x.root"
