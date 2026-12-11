"""kfpcheck.scenarios: the .expect checks on hand-made job folders (the old test_scenarios.sh cases and one per
expectation), run_all with run_side faked, and one slow run of the real scenarios on the new build."""
import shutil
import time
from pathlib import Path

import pytest

from kfpcheck import build, check, compare, conditions, config, jobs, repo, scenarios

LOADED = "KFPCHECK_SCENARIO loaded /x/zz.C\n"
EVENT = "Fun4AllServer::run - processing event {} from run 1\n"


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SHM", tmp_path / "shm")
    run = tmp_path / "run"
    run.mkdir()
    return tmp_path, run


def job_dir(root: Path, text: str, name: str = "out") -> Path:
    out = root / name
    out.mkdir(parents=True)
    (out / "job.log").write_text(text)
    return out


def check_with(tmp_path: Path, run: Path, expect: str, text: str, rc: int = 0, out: Path | None = None):
    f = tmp_path / "zz.expect"
    f.write_text(expect)
    return scenarios.check_one("zz", out or job_dir(tmp_path, text), rc, scenarios.read_expect(f), run)


def test_present_and_lacks(env):
    tmp, run = env
    out = job_dir(tmp, LOADED + EVENT.format(1) + "[INFO] all good\n")
    assert check_with(tmp, run, "present=*.root\n", "", out=out) == ["failed zz: no output *.root written"]
    (out / "out.root").touch()
    assert check_with(tmp, run, "present=*.root\n", "", out=out) == []
    assert check_with(tmp, run, "lacks=all good\n", "", out=out) == ['failed zz: log has "all good"']
    assert check_with(tmp, run, "lacks=can't parse\n", "", out=out) == []


def test_exit(env):
    tmp, run = env
    out = job_dir(tmp, LOADED)
    assert check_with(tmp, run, "exit=0\n", "", rc=0, out=out) == []
    assert check_with(tmp, run, "exit=0\n", "", rc=2, out=out) == ["failed zz: job exited 2, expected 0"]


def test_contains(env):
    tmp, run = env
    out = job_dir(tmp, LOADED + "no decay descriptor set\n")
    assert check_with(tmp, run, "contains=no decay descriptor set\n", "", out=out) == []
    assert check_with(tmp, run, "contains=something else\n", "", out=out) == ['failed zz: log lacks "something else"']


def test_absent(env):
    tmp, run = env
    out = job_dir(tmp, LOADED)
    assert check_with(tmp, run, "absent=*.root\n", "", out=out) == []
    (out / "sub").mkdir()
    (out / "sub" / "x.root").touch()
    assert check_with(tmp, run, "absent=*.root\n", "", out=out) == ["failed zz: output *.root written"]


def test_events(env):
    tmp, run = env
    out = job_dir(tmp, LOADED + "".join(EVENT.format(i) for i in range(1, 21)))
    assert check_with(tmp, run, "events=20\n", "", out=out) == []
    assert check_with(tmp, run, "events=50\n", "", out=out) == ["failed zz: 20 events processed, expected 50"]


def test_unknown_key(env):
    tmp, run = env
    assert check_with(tmp, run, "exits=0\n", LOADED) == ["failed zz: unknown expectation exits"]


def test_crlf_expect_file(env):
    tmp, run = env
    out = job_dir(tmp, LOADED + "abc\n")
    assert check_with(tmp, run, "# comment\r\n\r\nexit=0\r\ncontains=abc\r\nnevents=5\r\n", "", out=out) == []
    f = tmp / "c.expect"
    f.write_bytes(b"nevents=50\r\nexit=0\r\n")
    assert scenarios.nevents(scenarios.read_expect(f)) == 50
    f.write_bytes(b"exit=0\n")
    assert scenarios.nevents(scenarios.read_expect(f)) == 20


def test_not_loaded_fails(env):
    tmp, run = env
    text = "".join(EVENT.format(i) for i in range(1, 21))
    assert check_with(tmp, run, "exit=0\nevents=20\n", text) == ["failed zz: scenario file not loaded"]


def test_same_as_missing_output_fails(env, monkeypatch):
    tmp, run = env
    monkeypatch.setattr(compare, "compare", lambda a, b, log: pytest.fail("compare must not run"))
    r = check_with(tmp, run, "same_as=05a-good-alone\n", LOADED)
    log = run / "compare-zz-05a-good-alone.log"
    assert r == [f"failed zz: output differs from 05a-good-alone (log: {log})"]
    assert "no output folder" in log.read_text()


def test_same_as_compares(env, monkeypatch):
    tmp, run = env
    other = config.SHM / "run" / "scenario-05a-good-alone"
    other.mkdir(parents=True)
    seen = []
    monkeypatch.setattr(compare, "compare", lambda a, b, log: seen.append((a, b, log)) or compare.Compared(0, []))
    out = job_dir(tmp, LOADED)
    assert check_with(tmp, run, "same_as=05a-good-alone\n", "", out=out) == []
    assert seen == [(other, out, run / "compare-zz-05a-good-alone.log")]
    monkeypatch.setattr(compare, "compare", lambda a, b, log: compare.Compared(1, ["x.root"]))
    assert check_with(tmp, run, "same_as=05a-good-alone\n", "", out=out) == [
        f"failed zz: output differs from 05a-good-alone (log: {run / 'compare-zz-05a-good-alone.log'})"]


# ---- run_all, with the jobs faked

PREFIX = Path("/home/u/kfpcheck/builds/new")


def scenario_folder(tmp: Path, expects: dict) -> Path:
    folder = tmp / "scen"
    folder.mkdir()
    for name, text in expects.items():
        (folder / f"{name}.expect").write_text(text)
        (folder / f"{name}.C").write_text("void kfpcheck_scenario() {}\n")
    return folder


def fake_runs(logs: dict, ran: list):
    def run_side(name, prefix, nevents, table, *, scenario=None, **kw):
        ran.append((name, nevents, scenario.name))
        out, host = jobs.shmdir(f"run/{name}"), jobs.shmdir(f"host/{name}")
        text = logs.get(name, f"KFPCHECK_LIB {prefix}/{compare.LIB}.0.0.0\n{LOADED}")
        (host / "job.log").write_text(text)
        shutil.copy(host / "job.log", out / "job.log")
        return 0
    return run_side


def test_run_all_counts(env, monkeypatch):
    tmp, run = env
    folder = scenario_folder(tmp, {"a1": "exit=0\n", "b2": "nevents=7\ncontains=nope\n", "c3": "exit=0\n"})
    ran = []
    monkeypatch.setattr(jobs, "run_side", fake_runs({}, ran))
    monkeypatch.setattr(jobs, "no_leftovers", lambda: True)
    ok, n, lines = scenarios.run_all(PREFIX, tmp / "table.txt", run, folder)
    assert (ok, n, lines) == (2, 3, ['failed b2: log lacks "nope"'])
    assert ran == [("scenario-a1", 20, "a1.C"), ("scenario-b2", 7, "b2.C"), ("scenario-c3", 20, "c3.C")]
    assert (run / "scenario-c3.log").is_file()


def test_scenario_without_expect_fails(env, monkeypatch):
    tmp, run = env
    folder = scenario_folder(tmp, {"a1": "exit=0\n"})
    (folder / "b2.C").write_text("void kfpcheck_scenario() {}\n")
    (folder / "common.C").write_text("// helpers\n")
    monkeypatch.setattr(jobs, "run_side", fake_runs({}, []))
    monkeypatch.setattr(jobs, "no_leftovers", lambda: True)
    assert scenarios.run_all(PREFIX, tmp / "t", run, folder) == (1, 2, ["failed b2: no b2.expect"])


def test_wrong_library_fails(env, monkeypatch):
    tmp, run = env
    folder = scenario_folder(tmp, {"a1": "exit=0\n"})
    monkeypatch.setattr(jobs, "run_side", fake_runs({"scenario-a1": f"KFPCHECK_LIB /cvmfs/x/{compare.LIB}\n{LOADED}"},
                                                    []))
    monkeypatch.setattr(jobs, "no_leftovers", lambda: True)
    assert scenarios.run_all(PREFIX, tmp / "t", run, folder) == (
        0, 1, ["failed a1: did not load the new build's KFParticle library"])


def test_leftovers_fail(env, monkeypatch):
    tmp, run = env
    folder = scenario_folder(tmp, {"a1": "exit=0\n"})
    monkeypatch.setattr(jobs, "run_side", fake_runs({}, []))
    monkeypatch.setattr(jobs, "no_leftovers", lambda: False)
    assert scenarios.run_all(PREFIX, tmp / "t", run, folder) == (0, 1, ["failed a1: job processes left running"])


def test_no_scenarios_found_fails(env, monkeypatch):
    tmp, run = env
    empty = tmp / "empty"
    empty.mkdir()
    monkeypatch.setattr(config, "SCENARIOS", empty)
    with pytest.raises(check.Fail) as e:
        check.stage_scenarios(PREFIX, tmp / "t", run)
    assert str(e.value) == f"FAIL scenarios: no scenarios found in {empty}"


# ---- slow: the real scenarios on the new build

def new_prefix(log: Path) -> Path:
    """The new build, built from the working tree when it is missing (a failed-build test before this one removes
    it; the old harness's build cannot be used: the jobs may not bind its folder)."""
    if not (build.NEW_PREFIX / compare.LIB).is_file():
        src = jobs.shmdir("src-new")
        try:
            repo.export_new(src)
            assert build.build(src, build.NEW_PREFIX, log), log.read_text()[-2000:]
        finally:
            jobs.remove_tree(src)
    print(f"scenarios on {build.NEW_PREFIX}")
    return build.NEW_PREFIX


@pytest.mark.slow
def test_real_scenarios(tmp_path):
    from kfpcheck.tests.test_check import seed_table
    seed_table()
    run = tmp_path / "run"
    run.mkdir()
    table, prefix = conditions.table_path(), new_prefix(run / "build-new.log")
    t0 = time.time()
    try:
        assert scenarios.run_all(prefix, table, run) == (6, 6, [])
        print(f"6 scenarios took {time.time() - t0:.0f}s")
        broken = tmp_path / "scen"
        shutil.copytree(config.SCENARIOS, broken)
        f = broken / "01-empty-descriptor.expect"
        f.write_text(f.read_text().replace("contains=no decay descriptor set", "contains=KFPCHECK_EDITED text"))
        for p in [*broken.glob("*.expect"), *broken.glob("*.C")]:  # keep only scenario 01 (and common.C)
            if p.stem not in ("01-empty-descriptor", "common"):
                p.unlink()
        ok, n, lines = scenarios.run_all(prefix, table, run, broken)
        want = ('failed 01-empty-descriptor: log lacks "KFPCHECK_EDITED text (setDecayDescriptor), '
                'KFParticle is not registered"')
        assert (ok, n, lines) == (0, 1, [want])
    finally:
        for d in ("run", "host"):
            if (config.SHM / d).is_dir():
                jobs.remove_tree(config.SHM / d)
