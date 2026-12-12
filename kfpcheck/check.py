"""The stages of a check after preflight, in order, one line each ("stage: text"); a stage that fails raises
Fail ("FAIL <stage>: <reason> (log: <path>)"), which cli.check prints. The last line is the verdict: PASS (exit 0)
or CHANGED (exit 3). Nothing earlier than the verdict can print PASS, and the verdict is reached only after both
sides passed the completeness gate and the comparison finished.
"""

import os
import re
import shutil
import time
from pathlib import Path

from kfpcheck import build, compare, conditions, config, jobs, repo, scenarios, verdict
from kfpcheck.errors import Fail
from kfpcheck.lifetime import _say as say

NTUPLE = re.compile(r"outputKFParticle_[A-Za-z0-9_.-]+")
MODE = "offline"  # the jobs always read the conditions table


def fail(stage: str, reason: str, log: Path | None = None) -> Fail:
    return Fail(stage, f"{reason} (log: {log})" if log is not None else reason)


def since(t0: float) -> str:
    return f"{int(time.time() - t0)}s"


def stage_conditions(options, run: Path) -> Path:
    plan = conditions.plan(options.offline, options.refresh)
    table = conditions.table_path()
    if plan == "refresh":
        log = run / "conditions.log"
        if conditions.dump(table, log):
            say("conditions: table refreshed through the tunnel")
        elif options.refresh:
            raise fail("conditions", "--refresh: the dump through the tunnel failed", log)
        elif not table.exists():
            raise fail("conditions", "the dump through the tunnel failed and there is no table", log)
        else:
            say(
                f"conditions: WARNING the dump through the tunnel failed, using the table from "
                f"{conditions.age_days(table)} days ago (log: {log})"
            )
    elif plan == "stale":
        say(
            f"conditions: WARNING the table is {conditions.age_days(table)} days old and the tunnel is down: using "
            "it (start the tunnel to refresh)"
        )
    else:
        say(f"conditions: table from {conditions.age_days(table)} days ago")
    return table


def stage_base(options) -> tuple[str, Path | None, str]:
    """The base SHA, the test source (KFPCHECK_NEW_SRC) or None, and the new side's label."""
    try:
        sha = repo.base_sha(options.base)
    except repo.RepoError:
        raise fail("base", f"cannot resolve {options.base or 'the merge-base of HEAD and upstream/master'}") from None
    if not options.base:
        fresh = repo.upstream_fresh()
        if fresh is False:
            raise fail("base", "upstream/master is stale, run git fetch upstream")
        if fresh is None:
            say("base: WARNING could not reach GitHub, upstream/master not checked for freshness")
    new_src = None
    if os.environ.get("KFPCHECK_NEW_SRC"):
        new_src = Path(os.environ["KFPCHECK_NEW_SRC"]).resolve()
        if not new_src.is_dir() or config.WORK.resolve() not in new_src.parents:
            raise fail("base", f"KFPCHECK_NEW_SRC must be a folder inside {config.WORK}")
        label = f"test source {new_src}"
    else:
        label = f"working tree ({repo.changed_files(sha)} files changed)"
    say(f"base: {sha[:7]} vs {label}")
    return sha, new_src, label


def stage_builds(sha: str, new_src: Path | None, run: Path) -> tuple[Path, Path]:
    try:
        say(f"build base: {build.ensure_base(sha, run / 'build-base.log')}")
    except build.BuildError:
        raise fail("build base", "build failed", run / "build-base.log") from None
    t0 = time.time()
    src = jobs.shmdir("src-new")
    try:
        try:
            repo.export_new(src, new_src)
        except (repo.RepoError, OSError):
            raise fail(
                "build new",
                f"cannot copy {new_src}" if new_src else "cannot copy the working tree (symlink in the package?)",
            ) from None
        if not build.build(src, build.NEW_PREFIX, run / "build-new.log"):
            raise fail("build new", "build failed", run / "build-new.log")
    finally:
        jobs.remove_tree(src)
    say(f"build new: ok {since(t0)}")
    return build.base_prefix(sha), build.NEW_PREFIX


def run_checked(name: str, stage: str, prefix: Path, events: int, table: Path, run: Path) -> Path:
    """One job of PREFIX's build as NAME, every check of its log, then its stage line. Returns its output folder."""
    t0 = time.time()
    try:
        rc = jobs.run_side(name, prefix, events, table)
    except (ValueError, config.ConfigError) as e:
        raise fail(stage, str(e)) from None
    out, host = config.SHM / "run" / name, config.SHM / "host" / name
    log = run / f"job-{name}.log"
    if (host / "job.log").is_file():
        shutil.copyfile(host / "job.log", log)
    if rc == 124:
        raise fail(stage, "timed out", log)
    if rc != 0:
        raise fail(stage, f"job exited {rc}", log)
    if not jobs.no_leftovers():
        raise fail(stage, "job processes left running", log)
    text = log.read_text(errors="replace") if log.is_file() else ""
    lib = next((line.split(" ")[1] for line in text.splitlines() if line.startswith("KFPCHECK_LIB ")), "")
    want = f"{prefix}/{compare.LIB}"
    if not lib.startswith(want):
        raise fail(stage, f"loaded {lib or 'no KFParticle library'}, expected {want}", log)
    if not any(line.startswith("Finished") for line in text.splitlines()):
        raise fail(stage, "job did not reach the end of the macro", log)
    for src, dst in (
        (out / "perf.txt", run / f"perf-{name}.txt"),
        (host / "cpu_monitor.csv", run / f"cpu_monitor-{name}.csv"),
    ):
        if src.is_file() and not src.is_symlink():
            shutil.copyfile(src, dst)
    say(f"{stage}: ok {since(t0)}")
    return out


def gate(base_dir: Path, new_dir: Path, events: int, prefixes: tuple[Path, Path], run: Path) -> None:
    reasons = compare.complete_gate(base_dir, new_dir, events, *prefixes)
    if reasons:
        raise fail("complete", "; ".join(reasons), run)
    say(f"complete: both sides complete, {events} events each")


def stage_compare(base_dir: Path, new_dir: Path, run: Path) -> bool:
    """True when the nTuples differ (a change, graded later); FAIL when the comparison could not be made."""
    log = run / "compare.log"
    result = compare.compare(base_dir, new_dir, log)
    if result.status == 0:
        say("compare: identical")
        return False
    files = [f for f in result.lines if NTUPLE.fullmatch(f)]
    if result.status != 1 or not files:
        raise fail("compare", result.lines[-1] if result.lines else "the comparison did not run", log)
    for side, d in (("base", base_dir), ("new", new_dir)):  # the differing nTuples, kept for inspection
        keep = run / "ntuples" / side
        keep.mkdir(parents=True, exist_ok=True)
        for f in files:
            for p in Path(d).rglob(f):
                if p.is_file() and not p.is_symlink():
                    shutil.copyfile(p, keep / p.name)
    channels = ", ".join(re.sub(r"^outputKFParticle_(.*)_reco_.*", r"\1", f) for f in files)
    say(f"compare: differences in {channels} (nTuples kept in {run / 'ntuples'}, log: {log})")
    return True


def stage_perf(
    dirs: tuple[Path, Path], prefixes: tuple[Path, Path], events: int, table: Path, run: Path
) -> verdict.Grades:
    text = (run / "compare.log").read_text(errors="replace")
    phys = [line for line in text.splitlines() if line.startswith("KFPPHYS ")]
    g = verdict.grade(verdict.read_perf(dirs[0]), verdict.read_perf(dirs[1]), phys, events)
    if g.cpu_flag:
        # CPU time is noisy: both sides once more; the flag stands only if the repeat agrees in direction
        again = (
            run_checked("base-repeat", "run base (repeat)", prefixes[0], events, table, run),
            run_checked("new-repeat", "run new (repeat)", prefixes[1], events, table, run),
        )
        gate(*again, events, prefixes, run)
        g = verdict.confirm_cpu(g, verdict.grade(verdict.read_perf(again[0]), verdict.read_perf(again[1]), [], events))
    for line in g.flags + g.notes:
        say(f"  {line}")
    say(f"perf: {g.improved} improved, {g.degraded} degraded{', timing unreliable' if g.unreliable else ''}")
    return g


def stage_scenarios(prefix: Path, table: Path, run: Path) -> None:
    """The failure scenarios on the build in PREFIX (the new one): every expectation must hold."""
    try:
        ok, n, failures = scenarios.run_all(prefix, table, run)
    except (ValueError, config.ConfigError) as e:
        raise fail("scenarios", str(e)) from None
    if n == 0:
        raise Fail("scenarios", f"no scenarios found in {config.SCENARIOS}")
    if failures:
        for line in failures:
            say(f"  {line}")
        names = sorted({line.split(":")[0].removeprefix("failed ") for line in failures})
        raise fail("scenarios", f"{ok}/{n} ok, {' '.join(names)} failed", run)
    say(f"scenarios: {ok}/{n} ok")


def stage_history(sha: str, label: str, events: int, dirs: tuple[Path, Path], run: Path) -> None:
    hist = config.WORK / "perf_history.csv"
    phys = [
        line for line in (run / "compare.log").read_text(errors="replace").splitlines() if line.startswith("KFPPHYS ")
    ]
    verdict.append_history(
        hist,
        verdict.history_row(
            time.strftime("%Y%m%d-%H%M%S"),
            sha[:7],
            label,
            events,
            MODE,
            verdict.read_perf(dirs[0]),
            verdict.read_perf(dirs[1]),
            phys,
        ),
    )
    ratios = []
    for row in hist.read_text().splitlines()[1:][-5:]:
        cols = row.split(",")
        try:
            ratios.append(f"{float(cols[10]) / float(cols[6]):.2f}")
        except (IndexError, ValueError, ZeroDivisionError):
            ratios.append("n/a")
    say(f"history: kfp cpu new/base, last 5 checks: {' '.join(ratios)} ({hist})")


def run(options, run: Path) -> int:
    from kfpcheck import cli  # the disk numbers; cli imports this module

    t_start = time.time()
    table = stage_conditions(options, run)
    sha, new_src, label = stage_base(options)
    prefixes = stage_builds(sha, new_src, run)
    dirs = (
        run_checked("base", "run base", prefixes[0], options.events, table, run),
        run_checked("new", "run new", prefixes[1], options.events, table, run),
    )
    gate(*dirs, options.events, prefixes, run)
    changed = stage_compare(*dirs, run)
    cov = compare.coverage(dirs[0])
    if cov:
        say(f"coverage: {cov}")
    g = stage_perf(dirs, prefixes, options.events, table, run)
    if options.scenarios:
        stage_scenarios(prefixes[1], table, run)
    stage_history(sha, label, options.events, dirs, run)
    say(f"disk: {cli.human(cli.free_bytes())} free, took {since(t_start)}")
    line, code = verdict.verdict(changed, g, g.dropped, f"base {sha[:7]} vs {label} [{MODE}]")
    say(line)
    return code
