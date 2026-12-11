"""kfpcheck.check: the stages after preflight. Fast tests fake only what touches git, the builds and the container
(the jobs and the ROOT runs), with hand-made side folders and compare logs, so the gate, the comparison's parsing,
the grading and the verdict run for real. The slow ones run whole checks."""
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from kfpcheck import build, check, cli, compare, conditions, config, jobs, repo, scenarios

SHA = "a1b2c3d" + "0" * 33
CHANNELS = ("Kpi", "pipi")
IDENTICAL = "KFPCOMPARE pairs=2 differing=0 failed=0 unpaired=0 base_entries=40\n"
DIFFERS = ("KFPCOMPARE_DIFF outputKFParticle_Kpi_reco_00000.root\n"
           "KFPCOMPARE pairs=2 differing=1 failed=0 unpaired=0 base_entries=40\n")
PHYS = "".join(f"KFPPHYS {c} {s} total=50 window=40 mean_mass=1.86 median_massErr=0.01 fit_width=n/a\n"
               for c in CHANNELS for s in ("base", "new")) + "KFPPHYS_DONE\n"


def fake_job(break_: dict):
    """run_side as a job that writes a complete side, except what BREAK_ names for a side."""
    def run_side(name, prefix, nevents, conditions_table, **kw):
        out, host = jobs.shmdir(f"run/{name}"), jobs.shmdir(f"host/{name}")
        side = name.split("-")[0]
        b = break_.get(side, {})
        n = b.get("events", nevents)
        rc = b.get("rc", 0)
        lines = [f"KFPCHECK_LIB {prefix}/lib/libkfparticle_sphenix.so.0.0.0"]
        lines += [f"Fun4AllServer::run - processing event {i} from run 1" for i in range(1, n + 1)]
        lines += ["Finished", f"KFPCHECK_JOB_EXIT {rc}"]
        (host / "job.log").write_text("\n".join(lines) + "\n")
        shutil.copy(host / "job.log", out / "job.log")
        if not b.get("no_perf"):
            (out / "perf.txt").write_text("cpu_s=100\nmem_peak_bytes=1000\nother_load=0.1\nkfp_s=20\n")
        if not b.get("no_output"):
            for c in CHANNELS:
                (out / f"{c}_reco").mkdir()
                (out / f"{c}_reco" / f"outputKFParticle_{c}_reco_00000.root").write_text(f"{side} {c}")
        (host / "cpu_monitor.csv").write_text("t,machine_busy_cores,job_cores\n")
        return rc
    return run_side


def fake_root(compare_text: str, phys_text: str = PHYS):
    """in_container as the two ROOT runs of compare.compare: the comparison, then the physics summary."""
    def run(name, seconds, binds, script, args, *, log, **kw):
        Path(log).write_text(compare_text if name == "compare" else phys_text)
        return 0
    return run


@pytest.fixture
def stages(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "WORK", tmp_path / "work")
    monkeypatch.setattr(config, "SHM", tmp_path / "shm")
    monkeypatch.delenv("KFPCHECK_NEW_SRC", raising=False)
    table = tmp_path / "work" / "conditions" / "table.txt"
    table.parent.mkdir(parents=True)
    table.write_text("Tracking_Geometry /cvmfs/sphenix.sdcc.bnl.gov/calibrations/a.root\n")
    monkeypatch.setattr(conditions, "plan", lambda offline, refresh: "use")
    monkeypatch.setattr(conditions, "table_path", lambda: table)
    monkeypatch.setattr(repo, "base_sha", lambda override: SHA)
    monkeypatch.setattr(repo, "upstream_fresh", lambda: True)
    monkeypatch.setattr(repo, "changed_files", lambda sha: 3)
    monkeypatch.setattr(repo, "export_new", lambda dest, src=None: None)
    monkeypatch.setattr(build, "ensure_base", lambda sha, log: "cached")
    monkeypatch.setattr(build, "build", lambda src, prefix, log: True)
    monkeypatch.setattr(jobs, "no_leftovers", lambda: True)
    monkeypatch.setattr(jobs, "run_side", fake_job({}))
    monkeypatch.setattr(jobs, "in_container", fake_root(IDENTICAL))
    run = tmp_path / "work" / "runs" / "20261211-000000"
    run.mkdir(parents=True)
    return run


def run_check(run, capsys, events=20) -> tuple[int, list[str]]:
    rc = check.run(cli.Options(events=events, scenarios=False), run)
    return rc, capsys.readouterr().out.splitlines()


def stage_names(out: list[str]) -> list[str]:
    return [line.split(":")[0] for line in out if not line.startswith(" ")]


def test_identical_gives_pass(stages, capsys):
    rc, out = run_check(stages, capsys)
    assert rc == 0, out
    assert out[-1] == "PASS base a1b2c3d vs working tree (3 files changed) [offline]"
    assert stage_names(out)[:-1] == ["conditions", "base", "build base", "build new", "run base", "run new",
                                     "complete", "compare", "coverage", "perf", "history", "disk"]
    assert "base: a1b2c3d vs working tree (3 files changed)" in out
    assert "compare: identical" in out
    assert (stages / "job-base.log").is_file() and (stages / "perf-new.txt").is_file()
    assert (config.WORK / "perf_history.csv").read_text().count("\n") == 2


def test_coverage_line(stages, capsys):
    rc, out = run_check(stages, capsys)
    cov = [line for line in out if line.startswith("coverage: ")]
    assert cov == ["coverage: untested channels: KK, KKpi, pKpi, ppi, ee"]


def test_difference_gives_changed(stages, capsys, monkeypatch):
    monkeypatch.setattr(jobs, "in_container", fake_root(DIFFERS))
    rc, out = run_check(stages, capsys)
    assert rc == 3, out
    assert out[-1].startswith("CHANGED: 0 improved, 0 degraded — base a1b2c3d")
    line = next(line for line in out if line.startswith("compare: "))
    assert line.startswith("compare: differences in Kpi (nTuples kept in ")
    for side in ("base", "new"):
        kept = stages / "ntuples" / side / "outputKFParticle_Kpi_reco_00000.root"
        assert kept.read_text() == f"{side} Kpi"


@pytest.mark.parametrize("how, where", [
    (lambda mp: mp.setattr(jobs, "run_side", fake_job({"new": {"no_perf": True}})), "FAIL complete: new wrote no"),
    (lambda mp: mp.setattr(jobs, "run_side", fake_job({"new": {"events": 19}})), "FAIL complete: new processed 19"),
    (lambda mp: mp.setattr(jobs, "in_container", fake_root(IDENTICAL, "KFPPHYS Kpi base total=1\n")),
     "FAIL compare: the comparison did not finish"),
    (lambda mp: mp.setattr(jobs, "run_side", fake_job({"base": {"no_output": True}, "new": {"no_output": True}})),
     "FAIL compare: no candidates on base in any channel"),
    (lambda mp: mp.setattr(jobs, "run_side", fake_job({"base": {"rc": 124}})), "FAIL run base: timed out"),
    (lambda mp: mp.setattr(jobs, "run_side", fake_job({"new": {"rc": 2}})), "FAIL run new: job exited 2 (log: "),
], ids=["no-perf", "short", "no-done", "no-candidates", "timeout", "exit-2"])
def test_no_unearned_pass(stages, capsys, monkeypatch, how, where):
    how(monkeypatch)
    with pytest.raises(check.Fail) as e:
        run_check(stages, capsys)
    out = capsys.readouterr().out.splitlines() + [str(e.value)]
    assert str(e.value).startswith(where), out
    assert not any(line.startswith("PASS") for line in out)


def test_cpu_repeat_runs_and_drops(stages, capsys, monkeypatch):
    """A CPU flag the repeat does not confirm is dropped, and the verdict line says so."""
    calls = []
    slow_new = fake_job({})

    def run_side(name, prefix, nevents, table, **kw):
        calls.append(name)
        rc = slow_new(name, prefix, nevents, table)
        if name == "new":  # +50 % CPU on the first run only
            (config.SHM / "run" / name / "perf.txt").write_text("cpu_s=150\nmem_peak_bytes=1000\nother_load=0.1\n")
        else:
            (config.SHM / "run" / name / "perf.txt").write_text("cpu_s=100\nmem_peak_bytes=1000\nother_load=0.1\n")
        return rc
    monkeypatch.setattr(jobs, "run_side", run_side)
    rc, out = run_check(stages, capsys)
    assert calls == ["base", "new", "base-repeat", "new-repeat"]
    assert rc == 0 and out[-1].endswith("— CPU change not confirmed by the repeat"), out
    assert any("dropped: cpu 100 → 150 (+50.0%) degraded" in line for line in out)


def test_stale_upstream_fails(stages, capsys, monkeypatch):
    monkeypatch.setattr(repo, "upstream_fresh", lambda: False)
    with pytest.raises(check.Fail, match="FAIL base: upstream/master is stale, run git fetch upstream"):
        run_check(stages, capsys)


def test_failed_new_build(stages, capsys, monkeypatch):
    monkeypatch.setattr(build, "build", lambda src, prefix, log: False)
    with pytest.raises(check.Fail) as e:
        run_check(stages, capsys)
    assert str(e.value) == f"FAIL build new: build failed (log: {stages / 'build-new.log'})"


def test_scenario_failure_gives_fail(stages, capsys, monkeypatch):
    monkeypatch.setattr(scenarios, "run_all", lambda prefix, table, run: (
        4, 6, ['failed 04-missing-track-map: log lacks "x"', "failed 02-unparsable-descriptor: job exited 1, "
               "expected 0", "failed 04-missing-track-map: job processes left running"]))
    with pytest.raises(check.Fail) as e:
        check.run(cli.Options(events=20, scenarios=True), stages)
    out = capsys.readouterr().out.splitlines()
    assert out[-3:] == ['  failed 04-missing-track-map: log lacks "x"',
                        "  failed 02-unparsable-descriptor: job exited 1, expected 0",
                        "  failed 04-missing-track-map: job processes left running"]
    assert str(e.value) == (f"FAIL scenarios: 4/6 ok, 02-unparsable-descriptor 04-missing-track-map failed "
                            f"(log: {stages})")
    assert not any(line.startswith("PASS") for line in out)


def test_scenarios_pass_line(stages, capsys, monkeypatch):
    seen = []
    monkeypatch.setattr(scenarios, "run_all", lambda prefix, table, run: seen.append(prefix) or (6, 6, []))
    rc = check.run(cli.Options(events=20, scenarios=True), stages)
    out = capsys.readouterr().out.splitlines()
    assert "scenarios: 6/6 ok" in out and rc == 0 and seen == [build.NEW_PREFIX]


def test_no_scenarios_skips(stages, capsys, monkeypatch):
    monkeypatch.setattr(scenarios, "run_all", lambda *a: pytest.fail("scenarios must not run"))
    rc, out = run_check(stages, capsys)
    assert rc == 0 and not any(line.startswith("scenarios") for line in out)


# ---- slow: whole checks on this machine (real builds, jobs, comparison); the old harness's conditions table
# seeds the new work folder when it has none

OLD_TABLES = Path(__file__).resolve().parents[3] / "coresoftware" / "Claude outputs" / "kfp_check" / "conditions"
DEVTOOLS = config.PACKAGE.parent


def seed_table() -> None:
    table = conditions.table_path()
    if not table.exists():
        old = OLD_TABLES / table.name
        if not old.is_file():
            pytest.fail(f"no conditions table: run kfpcheck refresh-conditions, or provide {old}")
        table.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(old, table)


def whole_check(*args: str, env: dict | None = None) -> tuple[int, list[str], float]:
    seed_table()
    t0 = time.time()
    p = subprocess.run(["python3", "-m", "kfpcheck", "check", *args], cwd=DEVTOOLS, capture_output=True, text=True,
                       timeout=5400, env={**os.environ, **(env or {})})
    return p.returncode, p.stdout.splitlines() + p.stderr.splitlines(), time.time() - t0


def nothing_left() -> None:
    assert jobs.no_leftovers()
    left = [p.name for p in config.SHM.iterdir()] if config.SHM.is_dir() else []
    assert not [n for n in left if n in ("run", "host", "stage") or n.startswith(("src-", "macros-", "ctmp-",
                                                                                    "build-", "conditions-"))], left


@pytest.mark.slow
def test_check_end_to_end():
    # --base: the merge-base as it is, so the test does not depend on when upstream was last fetched
    rc, out, took = whole_check("--events", "20", "--no-scenarios", "--base", repo.base_sha(None))
    print(f"whole check took {took:.0f}s")
    assert rc in (0, 3), out
    order = ["preflight", "conditions", "base", "build base", "build new", "run base", "run new", "complete",
             "compare", "perf", "history", "disk"]
    seen = [n for n in stage_names(out) if n in order]
    assert [n for n in order if n in seen] == seen and set(seen) == set(order), out
    assert out[-1].startswith("PASS ") or out[-1].startswith("CHANGED: "), out
    nothing_left()


@pytest.mark.slow
def test_broken_new_build():
    src = config.WORK / "test-check-broken"
    if src.exists():
        jobs.remove_tree(src)
    repo.export_new(src)
    (src / "KFParticle_sPHENIX.cc").write_text("this is not C++\n")
    try:
        rc, out, took = whole_check("--events", "20", "--no-scenarios", "--base", repo.base_sha(None),
                                    env={"KFPCHECK_NEW_SRC": str(src)})
        print(f"broken-build check took {took:.0f}s")
        assert rc == 1 and out[-1].startswith("FAIL build new: build failed (log: "), out
        nothing_left()
    finally:
        jobs.remove_tree(src)
