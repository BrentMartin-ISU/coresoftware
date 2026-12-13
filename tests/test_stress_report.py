"""stress_report.py (StressInjector package): per-module verdicts from a Fun4All log plus exit code."""

import ast
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "coresoftware-stress"
    / "offline"
    / "packages"
    / "StressInjector"
    / "stress_report.py"
)


def load():
    if not SCRIPT.is_file():
        pytest.fail(f"stress worktree missing: {SCRIPT}")
    spec = importlib.util.spec_from_file_location("stress_report", SCRIPT)
    if spec is None or spec.loader is None:
        pytest.fail(f"stress worktree missing: {SCRIPT}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["stress_report"] = mod
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True  # no __pycache__ in the stress worktree
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = old
    return mod


@pytest.fixture(scope="module")
def sr():
    return load()


def reg(*names):
    return [f"Registering Subsystem {n}" for n in names]


def proc(name):
    return f"Fun4AllServer::process_event processing {name}"


def done(name):
    return f"Fun4AllServer::process_event processing {name} processing total time: 3 ms"


def event(n):
    return f"Fun4AllServer::run - processing event {n} from run 1"


def by_name(report):
    return {m.name: m for m in report.modules}


def test_all_survive(sr, tmp_path):
    log = [*reg("A", "B"), event(1), proc("A"), done("A"), proc("B"), done("B"), event(2), proc("A"), proc("B")]
    r = sr.classify(log, 0)
    assert [(m.name, m.verdict) for m in r.modules] == [("A", "survived"), ("B", "survived")]
    assert r.killer is None
    assert r.events == 2
    path = tmp_path / "ok.log"
    path.write_text("\n".join(log) + "\n")
    cli = subprocess.run([sys.executable, str(SCRIPT), str(path), "--exit-code", "0"], capture_output=True, text=True)
    assert cli.returncode == 0
    assert "survived" in cli.stdout


def test_exception(sr):
    log = [
        *reg("A", "B"),
        proc("A"),
        proc("B"),
        "file.cc:12 caught exception thrown during process_event from B",
        "error: vector::_M_range_check: __n (which is 7) >= this->size() (which is 3)",
    ]
    r = sr.classify(log, 0)
    m = by_name(r)
    assert m["B"].verdict == "exception"
    assert "vector::_M_range_check" in m["B"].detail
    assert m["A"].verdict == "survived"
    assert r.killer == "B"


def test_exception_in_initrun(sr):
    log = [
        *reg("A", "B"),
        "file.cc:955 caught exception thrown during SubsysReco::InitRun() from B",
        "error: no node",
    ]
    r = sr.classify(log, 1)
    m = by_name(r)["B"]
    assert m.verdict == "exception"
    assert m.detail == "InitRun: no node"
    assert by_name(r)["A"].verdict == "survived"
    assert r.killer == "B"


def test_exception_in_init(sr):
    # Init() throws before the server prints "Registering Subsystem" for that module
    log = [*reg("A"), "caught exception thrown during SubsysReco::Init() from B", "error: bad"]
    r = sr.classify(log, 1)
    assert [(m.name, m.verdict) for m in r.modules] == [("A", "survived"), ("B", "exception")]
    assert by_name(r)["B"].detail == "Init: bad"
    assert r.killer == "B"


def test_exception_without_any_registering_lines(sr):
    log = ["x caught exception thrown during SubsysReco::InitRun() from KFP", "error: no node"]
    r = sr.classify(log, 1)
    assert [(m.name, m.verdict, m.detail) for m in r.modules] == [("KFP", "exception", "InitRun: no node")]
    assert r.killer == "KFP"


def test_unknown_type_exception(sr):
    log = [
        *reg("A", "B"),
        proc("A"),
        proc("B"),
        "x caught unknown type exception thrown during process_event from B",
        "error: not mine",
    ]
    r = sr.classify(log, 1)
    m = by_name(r)["B"]
    assert m.verdict == "exception"
    assert m.detail == "unknown type exception (process_event)"
    assert r.killer == "B"


def test_exit_254_not_a_signal(sr):
    r = sr.classify([*reg("A"), proc("A")], 254)
    assert by_name(r)["A"].verdict == "survived"
    assert r.killer == "(unattributed: exit 254)"


def test_unexplained_nonzero_exit(sr, tmp_path):
    r = sr.classify([*reg("A"), proc("A")], 1)
    assert r.killer == "(unattributed: exit 1)"
    assert [m.verdict for m in r.modules] == ["survived"]
    assert "(unattributed: exit 1)" in sr.render(r)
    path = tmp_path / "u.log"
    path.write_text("\n".join([*reg("A"), proc("A")]) + "\n")
    cli = subprocess.run([sys.executable, str(SCRIPT), str(path), "--exit-code", "1"], capture_output=True, text=True)
    assert cli.returncode == 3


def test_explained_nonzero_exit_not_unattributed(sr):
    r = sr.classify([*reg("A"), proc("A"), "Fun4AllServer::Abort Run by A"], 1)
    assert r.killer is None


def test_abort_event_counted(sr):
    log = [*reg("A"), *[x for _ in range(3) for x in (proc("A"), "Fun4AllServer::Abort Event by A")]]
    m = by_name(sr.classify(log, 0))["A"]
    assert m.verdict == "aborted"
    assert m.detail == "Abort Event x3"


def test_abort_run_and_processing(sr):
    log = [
        *reg("A", "B"),
        proc("A"),
        "Fun4AllServer::Abort Run by A",
        proc("B"),
        "Fun4AllServer::Abort Processing by B",
    ]
    m = by_name(sr.classify(log, 0))
    assert m["A"].verdict == "aborted" and "Abort Run" in m["A"].detail
    assert m["B"].verdict == "aborted" and "Abort Processing" in m["B"].detail


def test_timeout_names_last(sr):
    r = sr.classify([*reg("A", "B"), proc("A"), proc("B"), "some output"], 124)
    m = by_name(r)
    assert m["B"].verdict == "timed out"
    assert m["A"].verdict == "survived"
    assert r.killer == "B"


def test_mem_killed(sr):
    r = sr.classify([*reg("A", "B"), proc("A"), proc("B")], 1, mem_killed=True)
    assert by_name(r)["B"].verdict == "memory cap"
    assert r.killer == "B"


def test_exit_137_is_memory_cap(sr):
    r = sr.classify([*reg("A"), proc("A")], 137)
    assert by_name(r)["A"].verdict == "memory cap"


def test_segv_break(sr):
    log = [*reg("A", "B"), proc("A"), proc("B"), " *** Break *** segmentation violation"]
    r = sr.classify(log, 139)
    m = by_name(r)["B"]
    assert m.verdict == "crashed"
    assert "segmentation violation" in m.detail
    assert "SIGSEGV" in m.detail
    assert r.killer == "B"


def test_break_line_alone_is_crash(sr):
    r = sr.classify([*reg("A"), proc("A"), " *** Break *** bus error"], 0)
    assert by_name(r)["A"].verdict == "crashed"


def test_signal_exit_without_break(sr):
    r = sr.classify([*reg("A"), proc("A")], 134)
    m = by_name(r)["A"]
    assert m.verdict == "crashed" and "SIGABRT" in m.detail


def test_not_registered(sr):
    r = sr.classify([*reg("A"), "Not Registering Subsystem KFP", proc("A")], 0)
    m = by_name(r)
    assert m["KFP"].verdict == "not registered"
    assert m["A"].verdict == "survived"
    assert r.killer is None


def test_warnings_attributed(sr):
    log = [
        *reg("A", "B"),
        proc("A"),
        "all fine",
        proc("B"),
        "WARNING: odd",
        "a Warning here",
        "no warnings",
        "unwarned",
    ]
    m = by_name(sr.classify(log, 0))
    assert m["A"].warnings == 0
    assert m["B"].warnings == 2


def test_warning_before_any_processing_ignored(sr):
    m = by_name(sr.classify([*reg("A"), "warning: early", proc("A")], 0))
    assert m["A"].warnings == 0


def test_injector_line_parsed(sr):
    line = (
        "STRESS_INJECTOR name=StressInjector family=tracks node=SvtxTrackMap mode=add "
        "count=5 multiplier=1 smear=0 poison=0 bad_ids=0 seed=42"
    )
    r = sr.classify([*reg("StressInjector"), line, "STRESS_INJECTOR_SKIP node=missing"], 0)
    [inj] = r.injectors
    assert inj.fields == {
        "name": "StressInjector",
        "family": "tracks",
        "node": "SvtxTrackMap",
        "mode": "add",
        "count": "5",
        "multiplier": "1",
        "smear": "0",
        "poison": "0",
        "bad_ids": "0",
        "seed": "42",
    }
    assert "reproduce: " in sr.render(r)
    assert "seed=42" in sr.render(r)


def test_truncated_log(sr):
    log = [*reg("A", "B"), proc("A"), proc("B"), "partial output then Fun4AllServer::process_ev"]
    r = sr.classify(log, 137)
    assert by_name(r)["B"].verdict == "memory cap"
    assert by_name(r)["A"].verdict == "survived"
    assert r.killer == "B"


def test_truncated_log_mid_processing_line(sr):
    r = sr.classify([*reg("A", "B"), proc("A"), "Fun4AllServer::process_event proces"], 137)
    assert by_name(r)["A"].verdict == "memory cap"


def test_duplicate_names(sr):
    log = [
        *reg("StressInjector", "KFP", "StressInjector"),
        event(1),
        proc("StressInjector"),
        proc("KFP"),
        proc("StressInjector"),
        "caught exception thrown during process_event from StressInjector",
        "error: boom",
    ]
    r = sr.classify(log, 0)
    assert [m.name for m in r.modules] == ["StressInjector", "KFP", "StressInjector"]
    assert [m.verdict for m in r.modules] == ["survived", "survived", "exception"]


def test_duplicate_names_across_events(sr):
    log = [*reg("X", "X"), event(1), proc("X"), proc("X"), event(2), proc("X"), proc("X"), "WARNING: w"]
    r = sr.classify(log, 0)
    assert [m.warnings for m in r.modules] == [0, 1]


def test_death_before_first_event(sr):
    r = sr.classify([*reg("A", "B")], 139)
    assert r.killer == "(before first event)"
    assert [m.verdict for m in r.modules] == ["survived", "survived"]
    assert "(before first event)" in sr.render(r)


def test_crlf_lines(sr):
    log = [
        x + "\r\n" for x in [*reg("A"), proc("A"), "caught exception thrown during process_event from A", "error: bad"]
    ]
    m = by_name(sr.classify(log, 0))["A"]
    assert m.verdict == "exception"
    assert m.detail == "bad"


def test_worse_verdict_wins(sr):
    log = [*reg("A"), proc("A"), "Fun4AllServer::Abort Event by A", proc("A")]
    m = by_name(sr.classify(log, 124))["A"]
    assert m.verdict == "timed out"


def test_render_table(sr):
    out = sr.render(sr.classify([*reg("A"), proc("A")], 0))
    assert out.splitlines()[0].replace(" ", "") == "module|verdict|warnings|detail"
    assert "survived" in out


@pytest.mark.usefixtures("sr")
def test_cli_json_roundtrip(tmp_path):
    log = [*reg("A", "B"), event(1), proc("A"), proc("B"), "warning: x", " *** Break *** segmentation violation"]
    path = tmp_path / "crash.log"
    path.write_text("\n".join(log) + "\n")
    cli = subprocess.run(
        [sys.executable, str(SCRIPT), str(path), "--exit-code", "139", "--json"], capture_output=True, text=True
    )
    assert cli.returncode == 3
    data = json.loads(cli.stdout)
    assert data["killer"] == "B"
    assert data["events"] == 1
    assert data["modules"][1]["verdict"] == "crashed"
    assert data["modules"][1]["warnings"] == 1
    assert data["modules"][0]["name"] == "A"


@pytest.mark.usefixtures("sr")
def test_cli_mem_killed_flag(tmp_path):
    path = tmp_path / "m.log"
    path.write_text("\n".join([*reg("A"), proc("A")]) + "\n")
    cli = subprocess.run(
        [sys.executable, str(SCRIPT), str(path), "--exit-code", "1", "--mem-killed"], capture_output=True, text=True
    )
    assert cli.returncode == 3
    assert "memory cap" in cli.stdout


@pytest.mark.usefixtures("sr")
def test_cli_bad_usage():
    cli = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
    assert cli.returncode == 2
    cli = subprocess.run(
        [sys.executable, str(SCRIPT), "no_such.log", "--exit-code", "0"], capture_output=True, text=True
    )
    assert cli.returncode == 2


def test_no_bytecode_written():
    cache = SCRIPT.parent / "__pycache__"
    if cache.is_dir():
        shutil.rmtree(cache)
    load()
    assert not cache.exists()


def test_python39_syntax():
    if not SCRIPT.is_file():
        pytest.fail(f"stress worktree missing: {SCRIPT}")
    ast.parse(SCRIPT.read_text(encoding="utf-8"), feature_version=(3, 9))
