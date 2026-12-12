"""kfpcheck.conditions: the conditions table, the tunnel's proxy and the dump. All fast but test_real_dump, which
runs only when the tunnel is up."""

import os
import time

import pytest

from kfpcheck import cli, conditions, config, jobs
from kfpcheck.errors import Fail

PORT = 4321
UP = f"LISTEN 0 128 127.0.0.1:{PORT} 0.0.0.0:*"
GOOD = "# comment\n\nTracking_Geometry /cvmfs/sphenix.sdcc.bnl.gov/calibrations/sphnxpro/cdb/a.root\n"


@pytest.fixture
def setup(tmp_path, monkeypatch):
    cfg = tmp_path / "c.toml"
    cfg.write_text(f"KFPCHECK_CDB_TIMESTAMP = 123\nKFPCHECK_PROXY_PORT = {PORT}\nKFPCHECK_TUNNEL_HINT = 'HINT'\n")
    monkeypatch.setenv("DEVTOOLS_CONFIG", str(cfg))
    monkeypatch.setattr(config, "WORK", tmp_path / "work")
    monkeypatch.setattr(config, "SHM", tmp_path / "shm")
    monkeypatch.setattr(config, "LOCK", tmp_path / "check.lock")
    return tmp_path


def ss(monkeypatch, lines: str):
    monkeypatch.setattr(conditions, "_ss_output", lambda port: lines)


def table(text=GOOD, days=0):
    t = conditions.table_path()
    t.parent.mkdir(parents=True, exist_ok=True)
    t.write_text(text)
    old = time.time() - days * 86400 - 60
    os.utime(t, (old, old))
    return t


@pytest.mark.parametrize(
    "lines, state",
    [
        (f"{UP}\nLISTEN 0 128 [::1]:{PORT} [::]:*", "loopback"),
        (f"LISTEN 0 128 0.0.0.0:{PORT} 0.0.0.0:*", "exposed"),
        (f"LISTEN 0 128 *:{PORT} *:*", "exposed"),
        (f"{UP}\nLISTEN 0 128 192.168.1.5:{PORT} 0.0.0.0:*", "exposed"),
        (f"LISTEN 0 128 [::]:{PORT} [::]:*", "exposed"),
        ("", "none"),
    ],
)
def test_proxy_state(setup, lines, state):
    assert conditions.proxy_state(lines) == state


@pytest.mark.parametrize(
    "text, ok",
    [
        (GOOD, True),
        ("X /cvmfs/sphenix.sdcc.bnl.gov/calibrations/../../etc/passwd\n", False),
        ("X /home/me/evil.root\n", False),
        ("X /cvmfs/sphenix.sdcc.bnl.gov/calibrationsX/a.root\n", False),
        ("X\n", False),
        ("X /cvmfs/sphenix.sdcc.bnl.gov/calibrations/a.root extra\n", False),
        ("", False),
        ("# only a comment\n", False),
    ],
)
def test_validate(tmp_path, text, ok):
    f = tmp_path / "t.txt"
    f.write_text(text)
    assert (conditions.validate(f) is None) == ok


def test_validate_missing(tmp_path):
    assert "no file" in conditions.validate(tmp_path / "none.txt")


def test_table_path(setup):
    assert conditions.table_path() == config.WORK / "conditions" / f"newcdbtag_123_{config.load().release}.txt"


@pytest.mark.parametrize(
    "days, lines, offline, refresh, want",
    [
        (0, UP, False, False, "use"),
        (0, "", False, False, "use"),
        (10, UP, False, False, "refresh"),
        (10, "", False, False, "stale"),
        (None, UP, False, False, "refresh"),
        (0, UP, False, True, "refresh"),
        (10, UP, True, False, "use"),
    ],
)
def test_plan(setup, monkeypatch, days, lines, offline, refresh, want):
    ss(monkeypatch, lines)
    if days is not None:
        table(days=days)
    assert conditions.plan(offline, refresh) == want


@pytest.mark.parametrize(
    "days, lines, offline, refresh, message",
    [
        (None, "", False, False, "FAIL conditions: no conditions table"),
        (0, "", False, True, "FAIL conditions: --refresh needs the tunnel"),
        (None, UP, True, False, "FAIL conditions: no conditions table"),
        (0, f"LISTEN 0 128 0.0.0.0:{PORT} 0.0.0.0:*", False, False, "not loopback-only"),
    ],
)
def test_plan_fails(setup, monkeypatch, days, lines, offline, refresh, message):
    ss(monkeypatch, lines)
    if days is not None:
        table(days=days)
    with pytest.raises(Fail) as e:
        conditions.plan(offline, refresh)
    assert message in str(e.value)
    if "tunnel" in message or "loopback" in message:
        assert str(e.value).endswith("HINT")


def test_plan_invalid_table(setup, monkeypatch):
    ss(monkeypatch, UP)
    table("X /home/me/evil.root\n")
    with pytest.raises(Fail, match="FAIL conditions: conditions table is invalid"):
        conditions.plan(False, False)


def test_age_days(setup):
    assert conditions.age_days(table(days=10)) == 10
    assert conditions.age_days(table(days=0)) == 0


def fake_dump(calls: list, write: str | None, rc: int = 0):
    def run(name, seconds, binds, script, args, *, log, env=None, **kw):
        calls.append((name, seconds, env))
        if write is not None:
            open(args[-1], "w").write(write)
        log.write_text("dump log\n")
        return rc

    return run


@pytest.mark.parametrize("lines", [f"LISTEN 0 128 0.0.0.0:{PORT} 0.0.0.0:*", f"LISTEN 0 128 *:{PORT} *:*"])
def test_exposed_proxy_fails_before_dump(setup, monkeypatch, lines):
    ss(monkeypatch, lines)
    calls = []
    monkeypatch.setattr(jobs, "in_container", fake_dump(calls, GOOD))
    with pytest.raises(Fail, match="not loopback-only"):
        conditions.dump(conditions.table_path(), setup / "dump.log")
    assert calls == []


def test_dump_replaces_table(setup, monkeypatch):
    ss(monkeypatch, UP)
    calls = []
    monkeypatch.setattr(jobs, "in_container", fake_dump(calls, GOOD.replace("a.root", "new.root")))
    t = table()
    assert conditions.dump(t, setup / "dump.log") is True
    assert "new.root" in t.read_text() and oct(t.stat().st_mode & 0o777) == "0o644"
    name, seconds, env = calls[0]
    assert (name, seconds) == ("conditions-dump", 1200)
    proxy = f"socks5h://127.0.0.1:{PORT}"
    assert env["ALL_PROXY"] == env["HTTPS_PROXY"] == env["https_proxy"] == proxy
    assert env["NO_PROXY"] == "localhost,127.0.0.1"
    assert "ALL_PROXY" not in os.environ
    assert not list(config.SHM.glob("conditions-*"))


def test_failed_dump_keeps_table(setup, monkeypatch):
    ss(monkeypatch, UP)
    monkeypatch.setattr(jobs, "in_container", fake_dump([], GOOD.replace("a.root", "half.root"), rc=1))
    t = table()
    assert conditions.dump(t, setup / "dump.log") is False
    assert t.read_text() == GOOD


def test_short_dump_keeps_table(setup, monkeypatch):
    """A dump that exits 0 with fewer payloads than the table it would replace (a tunnel dropped half-way)."""
    ss(monkeypatch, UP)
    monkeypatch.setattr(jobs, "in_container", fake_dump([], GOOD))
    full = GOOD + "TPC_DEDX_FITPARAM /cvmfs/sphenix.sdcc.bnl.gov/calibrations/sphnxpro/cdb/b.root\n"
    t = table(full)
    assert conditions.dump(t, setup / "dump.log") is False
    assert t.read_text() == full
    assert (
        "KFPCHECK_SHORT_TABLE" in (setup / "dump.log").read_text()
        and "TPC_DEDX_FITPARAM" in (setup / "dump.log").read_text()
    )


def test_invalid_dump_keeps_table(setup, monkeypatch):
    ss(monkeypatch, UP)
    monkeypatch.setattr(jobs, "in_container", fake_dump([], "X /home/me/evil.root\n"))
    t = table()
    assert conditions.dump(t, setup / "dump.log") is False
    assert t.read_text() == GOOD
    assert "bad line" in (setup / "dump.log").read_text()


def test_refresh_command(setup, monkeypatch, capsys):
    ss(monkeypatch, UP)
    monkeypatch.setattr(jobs, "in_container", fake_dump([], GOOD))
    assert cli.main(["refresh-conditions"]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "conditions: table refreshed through the tunnel"
    assert conditions.validate(conditions.table_path()) is None


def test_refresh_command_without_tunnel(setup, monkeypatch, capsys):
    ss(monkeypatch, "")
    assert cli.main(["refresh-conditions"]) == 1
    last = capsys.readouterr().out.splitlines()[-1]
    assert last.startswith("FAIL conditions: --refresh needs the tunnel") and last.endswith("HINT")


def test_refresh_command_failed_dump(setup, monkeypatch, capsys):
    ss(monkeypatch, UP)
    monkeypatch.setattr(jobs, "in_container", fake_dump([], None, rc=1))
    assert cli.main(["refresh-conditions"]) == 1
    last = capsys.readouterr().out.splitlines()[-1]
    assert last.startswith("FAIL conditions: the dump through the tunnel failed (log: ")


@pytest.mark.slow
def test_real_dump(tmp_path):
    cfg = config.load()
    if cfg.proxy_port is None or conditions.proxy_state() != "loopback":
        pytest.skip("the conditions tunnel is down (or KFPCHECK_PROXY_PORT unset): real dump not tested")
    out = tmp_path / "table.txt"
    assert conditions.dump(out, tmp_path / "dump.log"), (tmp_path / "dump.log").read_text()[-2000:]
    assert conditions.validate(out) is None
    keys = {line.split()[0] for line in out.read_text().splitlines() if line and not line.startswith("#")}
    assert {
        "Tracking_Geometry",
        "TPC_DEDX_FITPARAM",
        "ACTSGEOMETRYCONFIG",
        "ACTSMATERIALMAP",
        "TRACKINGALIGNMENT",
        "FIELDMAP_TRACKING",
    } <= keys
