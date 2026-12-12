"""kfpcheck install, with stand-ins only: sudo, apt-get, apt-cache, dpkg, cvmfs_config, systemctl and ldd are fake
scripts first on PATH that record their calls; /etc/cvmfs and the apt sources are tmp folders; downloads come from
a fake fetch. Nothing here can change the machine: the fake sudo runs its command as this user."""

import hashlib
import os
import shutil
import subprocess

import pytest

from kfpcheck import config, install
from kfpcheck.errors import Fail

SERVER = "http://cvmfs.example.org/cvmfs/@fqrn@"
DEB = b"a pretend package\n"


def openssl(*args: str, data: bytes | None = None) -> bytes:
    return subprocess.run(["openssl", *args], input=data, capture_output=True, check=True).stdout


@pytest.fixture(scope="module")
def keys(tmp_path_factory):
    """A key pair, and a whitelist signed the way CVMFS signs one: text, '--', the body's sha1, the signature."""
    d = tmp_path_factory.mktemp("keys")
    priv, pub = d / "priv.pem", d / "repo.pub"
    openssl("genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048", "-out", str(priv))
    openssl("pkey", "-in", str(priv), "-pubout", "-out", str(pub))
    other = d / "other.pem"
    openssl("genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048", "-out", str(other))
    other_pub = d / "other.pub"
    openssl("pkey", "-in", str(other), "-pubout", "-out", str(other_pub))
    body = b"20261211000000\nE20270101000000\nNsphenix.sdcc.bnl.gov\nAB:CD:EF\n"
    digest = hashlib.sha1(body).hexdigest().encode()
    (d / "hash").write_bytes(digest)
    sig = openssl("pkeyutl", "-sign", "-inkey", str(priv), "-in", str(d / "hash"))
    (d / "other_hash").write_bytes(hashlib.sha1(b"another body").hexdigest().encode())
    other_sig = openssl("pkeyutl", "-sign", "-inkey", str(priv), "-in", str(d / "other_hash"))
    return {
        "pub": pub,
        "other_pub": other_pub,
        "body": body,
        "whitelist": body + b"--\n" + digest + b"\n" + sig,
        "other_sig": body + b"--\n" + digest + b"\n" + other_sig,
    }


def test_verify_key_good(keys):
    assert install.verify_key(keys["pub"], keys["whitelist"]) == "key signs the sphenix.sdcc.bnl.gov whitelist"


@pytest.mark.parametrize(
    "case, reason",
    [
        ("tampered", "hash line is not the hash of the whitelist body"),
        ("other key", "signature does NOT match"),
        ("signs another hash", "signature does NOT match"),
        ("no dashes", "no '--' line, not a whitelist"),
    ],
)
def test_verify_key_bad(keys, case, reason):
    wl, key = keys["whitelist"], keys["pub"]
    if case == "tampered":
        wl = wl.replace(b"AB:CD:EF", b"AB:CD:00")
    elif case == "other key":
        key = keys["other_pub"]
    elif case == "signs another hash":
        wl = keys["other_sig"]
    else:
        wl = wl.replace(b"\n--\n", b"\n-x\n")
    with pytest.raises(install.InstallError) as e:
        install.verify_key(key, wl)
    assert str(e.value) == reason


# ---- the stand-in machine

FAKES = {
    "sudo": 'echo "sudo $*" >> "$CALLS"; [ "$1" = -v ] && exit 0; exec "$@"',
    "apt-get": 'echo "apt-get $*" >> "$CALLS"',
    "dpkg": 'echo "dpkg $*" >> "$CALLS"',
    "cvmfs_config": 'echo "cvmfs_config $*" >> "$CALLS"',
    "apt-cache": 'cat "$FAKE_DIR/policy"',
    "systemctl": 'if [ "$1" = is-active ]; then cat "$FAKE_DIR/autofs"; else echo "systemctl $*" >> "$CALLS"; fi',
    "ldd": 'echo "ldd (Ubuntu GLIBC 2.39-0ubuntu8) 2.39"',
    "cvmfs2": 'echo "CernVM-FS version 2.14.2"',
    "apptainer": 'echo "apptainer version 1.6.0"',
}


@pytest.fixture
def machine(tmp_path, monkeypatch, keys):
    fake = tmp_path / "bin"
    fake.mkdir()
    for name, body in FAKES.items():
        (fake / name).write_text(f"#!/bin/sh\n{body}\n")
        (fake / name).chmod(0o755)
    calls = tmp_path / "calls.txt"
    calls.write_text("")
    (tmp_path / "policy").write_text("cvmfs:\n  Installed: (none)\n  Candidate: 2.14.2~1+ubuntu24.04\n")
    (tmp_path / "autofs").write_text("active\n")
    monkeypatch.setenv("PATH", f"{fake}:{os.environ['PATH']}")
    monkeypatch.setenv("CALLS", str(calls))
    monkeypatch.setenv("FAKE_DIR", str(tmp_path))
    assert shutil.which("sudo") == str(fake / "sudo")  # never the real one
    monkeypatch.setattr(install, "ETC", tmp_path / "etc-cvmfs")
    monkeypatch.setattr(install, "APT_SOURCES", tmp_path / "sources.list.d")
    monkeypatch.setattr(install, "have", lambda tool: True)
    monkeypatch.setattr(config, "WORK", tmp_path / "work")
    stack = tmp_path / "cvmfs" / "sphenix.sdcc.bnl.gov" / "stack"
    (stack / "release" / "ana.590" / "lib64").mkdir(parents=True)
    monkeypatch.setattr(config, "STACK", stack)
    cfg = config.Config(
        dst=None, kappa_csv=None, release="ana.590", distro="Ubuntu", cvmfs_key=keys["pub"], cvmfs_server=SERVER
    )
    monkeypatch.setattr(install, "CVMFS_RELEASE_SHA256", hashlib.sha256(DEB).hexdigest())
    monkeypatch.setattr(install, "APPTAINER_SHA256_TRIXIE", hashlib.sha256(DEB).hexdigest())
    fetched = []

    def fetch(url: str) -> bytes:
        fetched.append(url)
        return keys["whitelist"] if url.endswith("/.cvmfswhitelist") else DEB

    return {"cfg": cfg, "calls": calls, "fetch": fetch, "fetched": fetched, "tmp": tmp_path}


def calls(m) -> list[str]:
    return m["calls"].read_text().splitlines()


def set_up(m) -> None:
    """The machine as a finished install leaves it."""
    for path, content in install.desired_files(m["cfg"]).items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def test_installed_machine_changes_nothing(machine, capsys):
    set_up(machine)
    times = {p: p.stat().st_mtime_ns for p in install.desired_files(machine["cfg"])}
    assert install.plan(machine["cfg"]) == []
    assert install.install(machine["cfg"], machine["fetch"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert "install: nothing to change" in out, out
    assert not [c for c in calls(machine) if c.startswith("sudo")], calls(machine)
    assert {p: p.stat().st_mtime_ns for p in times} == times
    assert out[-1] == "install: releases: pinned ana.590 (complete), newest complete: ana.590"
    assert not (config.WORK / "install-tmp").exists()


def test_fresh_machine(machine, monkeypatch, capsys):
    monkeypatch.setattr(install, "have", lambda tool: False)
    (machine["tmp"] / "autofs").write_text("inactive\n")
    assert install.plan(machine["cfg"]) == ["cvmfs client", "cvmfs config", "autofs", "apptainer"]
    assert install.install(machine["cfg"], machine["fetch"]) == 0
    for path, content in install.desired_files(machine["cfg"]).items():
        assert path.read_bytes() == content
    assert calls(machine).count("cvmfs_config setup") == 1
    assert "systemctl enable --now autofs" in calls(machine)
    assert any("apptainer_1.6.0-trixie%2B_amd64.deb" in u for u in machine["fetched"])  # glibc 2.39
    assert install.CVMFS_RELEASE_URL in machine["fetched"]
    assert not (config.WORK / "install-tmp").exists()


def test_one_file_differs(machine, capsys):
    set_up(machine)
    local = install.ETC / "default.local"
    local.write_text(local.read_text().replace("8000", "20000"))
    assert install.plan(machine["cfg"]) == ["cvmfs config"]
    assert install.install(machine["cfg"], machine["fetch"]) == 0
    written = [c for c in calls(machine) if c.startswith("sudo install ")]
    assert len(written) == 1 and written[0].endswith(str(local)), written
    assert local.read_bytes() == install.desired_files(machine["cfg"])[local]
    assert calls(machine)[-1] == "cvmfs_config setup"


def test_client_only_runs_setup(machine, monkeypatch, capsys):
    """The cvmfs package was removed but its config files stayed (they are not package files): reinstalling the
    client must run cvmfs_config setup again, or the mount never comes back."""
    monkeypatch.setattr(install, "have", lambda tool: tool != "cvmfs2")
    set_up(machine)
    assert install.plan(machine["cfg"]) == ["cvmfs client"]
    assert install.install(machine["cfg"], machine["fetch"]) == 0
    assert calls(machine).count("cvmfs_config setup") == 1


def test_checksum_mismatch_installs_nothing(machine, monkeypatch, capsys):
    monkeypatch.setattr(install, "have", lambda tool: tool != "cvmfs2")
    set_up(machine)
    monkeypatch.setattr(install, "CVMFS_RELEASE_SHA256", "0" * 64)
    with pytest.raises(Fail) as e:
        install.install(machine["cfg"], machine["fetch"])
    assert str(e.value) == f"FAIL install: checksum mismatch for {install.CVMFS_RELEASE_URL}: not installing"
    assert not [c for c in calls(machine) if c.startswith(("dpkg", "apt-get install"))], calls(machine)
    assert not (config.WORK / "install-tmp").exists()


def test_missing_key_config(machine):
    cfg = config.Config(dst=None, kappa_csv=None, release="ana.590", distro="Ubuntu", cvmfs_server=SERVER)
    with pytest.raises(Fail) as e:
        install.install(cfg, machine["fetch"])
    assert str(e.value) == "FAIL install: set KFPCHECK_CVMFS_KEY in config.local.toml"


def test_bad_key_installs_nothing(machine, keys, monkeypatch):
    monkeypatch.setattr(install, "have", lambda tool: False)
    cfg = config.Config(
        dst=None, kappa_csv=None, release="ana.590", distro="Ubuntu", cvmfs_key=keys["other_pub"], cvmfs_server=SERVER
    )
    with pytest.raises(Fail) as e:
        install.install(cfg, machine["fetch"])
    assert str(e.value) == "FAIL install: key: signature does NOT match"
    assert calls(machine) == []


def test_noble_fallback(machine, monkeypatch, capsys):
    monkeypatch.setattr(install, "have", lambda tool: tool != "cvmfs2")
    set_up(machine)
    (machine["tmp"] / "policy").write_text("cvmfs:\n  Installed: (none)\n  Candidate: (none)\n")
    install.APT_SOURCES.mkdir()
    src = install.APT_SOURCES / "cvmfs.list"
    src.write_text("deb https://cvmrepo.example/apt/ questing-prod main\n")
    assert install.install(machine["cfg"], machine["fetch"]) == 0
    assert src.read_text() == "deb https://cvmrepo.example/apt/ noble-prod main\n"
    c = calls(machine)
    sed = next(i for i, x in enumerate(c) if x.startswith("sudo sed "))
    assert c.index("apt-get install -y -qq cvmfs") > sed


def test_cli_install(machine, monkeypatch, capsys):
    from kfpcheck import cli

    set_up(machine)
    monkeypatch.setattr(config, "load", lambda: machine["cfg"])
    monkeypatch.setattr(install, "urllib_fetch", machine["fetch"])
    assert cli.main(["install"]) == 0
    assert "install: nothing to change" in capsys.readouterr().out
    assert cli.main(["install", "--yes"]) == 1
    assert capsys.readouterr().out.splitlines() == ["FAIL args: install takes no arguments"]
