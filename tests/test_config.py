"""devtools_config.load_config: the private settings, from config.local.toml (git-ignored)."""

import pytest

from devtools_config import load_config

DEFAULTS = {
    "KFPCHECK_DST": "",
    "KFPCHECK_KAPPA_CSV": "",
    "WSL_DISTRO": "",
    "SPHENIX_RELEASE": "",
    "PRIVATE_PATTERNS": "",
    "KFPCHECK_CDB_TIMESTAMP": "",
    "KFPCHECK_PROXY_PORT": "",
    "KFPCHECK_TUNNEL_HINT": "",
    "KFPCHECK_CVMFS_KEY": "",
    "KFPCHECK_CVMFS_SERVER": "",
}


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


def test_stack_settings_shared():
    """The stack, its setup script, the default release and the WSL distro live here once; tidy and kfpcheck read them from here."""
    import devtools_config as dc

    assert dc.STACK == "/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0"
    assert dc.SETUP == dc.STACK + "/opt/sphenix/core/bin/sphenix_setup.sh"
    assert dc.release({"SPHENIX_RELEASE": ""}) == dc.DEFAULT_RELEASE == "ana.590"
    assert dc.release({"SPHENIX_RELEASE": "ana.600"}) == "ana.600"
    assert dc.distro({"WSL_DISTRO": ""}) == dc.DEFAULT_DISTRO == "Ubuntu"
    assert dc.distro({"WSL_DISTRO": "Other"}) == "Other"


def test_no_second_copy_of_the_stack_settings():
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    for p in [
        root / "tidy" / "stack.py",
        root / "kfpcheck" / "config.py",
        root / "hooks" / "pre_push.py",
        root / "tests" / "test_kfpcheck_wsl.py",
        root / "tests" / "test_tidy_wsl.py",
    ]:
        text = p.read_text(encoding="utf-8")
        assert "/cvmfs/sphenix.sdcc.bnl.gov/alma9.2" not in text and '"ana.590"' not in text, p
        assert '"Ubuntu"' not in text, p
