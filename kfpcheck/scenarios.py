"""The failure scenarios: each failure_scenarios/<name>.C runs inside the reference macro on the new build (job
scenario-<name>), and every line of <name>.expect must hold. A broken expectation is one line
"failed <name>: <why>", with the old harness's reasons.
"""

import shutil
from pathlib import Path

from kfpcheck import compare, config, jobs

DEFAULT_EVENTS = 20
LOADED = "KFPCHECK_SCENARIO loaded "  # printed by Fun4All_HF.C only when the scenario file loaded and ran


def read_expect(path: Path) -> list[tuple[str, str]]:
    """The (key, value) pairs of an .expect file in order; # lines and empty lines skipped. splitlines also ends a
    line at \r, so a file with Windows line ends reads the same."""
    pairs = []
    for line in Path(path).read_text(errors="replace").splitlines():
        if line and not line.startswith("#"):
            key, _, value = line.partition("=")
            pairs.append((key, value))
    return pairs


def nevents(expect: list[tuple[str, str]]) -> int:
    """How many events the scenario's job runs: its nevents= line, 20 without one. ValueError if not a count."""
    for key, value in expect:
        if key == "nevents":
            if not value.isdigit() or int(value) <= 0:
                raise ValueError(f"bad nevents {value!r}")
            return int(value)
    return DEFAULT_EVENTS


def _same_as(name: str, other: str, out: Path, run: Path) -> str | None:
    log = run / f"compare-{name}-{other}.log"
    folder = config.SHM / "run" / f"scenario-{other}"
    if not jobs.valid_name(other) or not folder.is_dir() or folder.is_symlink():
        log.write_text(f"no output folder {folder} (did scenario {other} run before {name}?)\n")
        return f"output differs from {other} (log: {log})"
    if compare.compare(folder, out, log).status != 0:
        return f"output differs from {other} (log: {log})"
    return None


def check_one(name: str, out: Path, rc: int, expect: list[tuple[str, str]], run: Path) -> list[str]:
    """The broken expectations of scenario NAME, whose job exited RC with its output in OUT."""
    path = Path(out) / "job.log"
    log = path.read_text(errors="replace") if path.is_file() and not path.is_symlink() else ""
    lines = log.splitlines()
    why = []
    if not any(line.startswith(LOADED) for line in lines):  # without it the job ran the plain macro
        why.append("scenario file not loaded")
    for key, value in expect:
        if key == "nevents":
            continue
        if key == "exit":
            if str(rc) != value:
                why.append(f"job exited {rc}, expected {value}")
        elif key == "contains":
            if value not in log:
                why.append(f'log lacks "{value}"')
        elif key == "lacks":
            if value in log:
                why.append(f'log has "{value}"')
        elif key == "absent":
            if next(Path(out).rglob(value), None) is not None:
                why.append(f"output {value} written")
        elif key == "present":
            if next(Path(out).rglob(value), None) is None:
                why.append(f"no output {value} written")
        elif key == "events":
            n = sum(compare.EVENT_LINE in line for line in lines)
            if str(n) != value:
                why.append(f"{n} events processed, expected {value}")
        elif key == "same_as":
            reason = _same_as(name, value, Path(out), run)
            if reason:
                why.append(reason)
        else:
            why.append(f"unknown expectation {key}")
    return [f"failed {name}: {w}" for w in why]


def run_all(prefix: Path, table: Path, run: Path, folder: Path | None = None) -> tuple[int, int, list[str]]:
    """Every scenario in FOLDER (default config.SCENARIOS), in name order, on the build in PREFIX → (scenarios that
    held, scenarios, the failure lines). A scenario counts as held only with no failure line at all."""
    folder = Path(folder or config.SCENARIOS)
    ok, n, failures = 0, 0, []
    expected = {p.stem for p in folder.glob("*.expect")}
    for c_file in sorted(folder.glob("*.C")):  # a scenario whose .expect went missing must not drop out silently
        if c_file.stem != "common" and c_file.stem not in expected:
            n += 1
            failures.append(f"failed {c_file.stem}: no {c_file.stem}.expect")
    for expect_file in sorted(folder.glob("*.expect")):
        name, n = expect_file.stem, n + 1
        job = f"scenario-{name}"
        if not jobs.valid_name(job):
            failures.append(f"failed {name}: bad scenario name")
            continue
        expect = read_expect(expect_file)
        try:
            events = nevents(expect)
        except ValueError as e:
            failures.append(f"failed {name}: {e}")
            continue
        rc = jobs.run_side(job, prefix, events, table, scenario=folder / f"{name}.C")
        host_log = config.SHM / "host" / job / "job.log"
        if host_log.is_file():
            shutil.copyfile(host_log, run / f"{job}.log")
        out = config.SHM / "run" / job
        mine = check_one(name, out, rc, expect, run)
        if not jobs.no_leftovers():
            mine.append(f"failed {name}: job processes left running")
        text = host_log.read_text(errors="replace") if host_log.is_file() else ""
        lib = next((line.split(" ")[1] for line in text.splitlines() if line.startswith("KFPCHECK_LIB ")), "")
        if not lib.startswith(f"{prefix}/{compare.LIB}"):
            mine.append(f"failed {name}: did not load the new build's KFParticle library")
        failures += mine
        ok += not mine
    return ok, n, failures
