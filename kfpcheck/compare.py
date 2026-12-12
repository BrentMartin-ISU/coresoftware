"""Base against new: the completeness gate, the output guard, the nTuple comparison and the coverage line.

Good news must be earned: nothing is compared or graded unless both sides did the same complete work (exit 0, the
end of the macro, exactly the events asked for, their own library, a perf.txt). The comparison then needs the same
nTuple files on both sides, and its result counts only if both ROOT macros ran to the end (KFPPHYS_DONE). A
difference in the nTuples is a change (status 1), graded later; a comparison that could not be made is a failure
(status 2).
"""

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from kfpcheck import config, jobs

EVENT_LINE = "Fun4AllServer::run - processing event"
LIB = "lib/libkfparticle_sphenix.so"
RUN_ROOT = config.PACKAGE / "container" / "run_root.sh"
SUMMARY = re.compile(r"KFPCOMPARE pairs=(\d+) differing=(\d+) failed=(\d+) unpaired=(\d+) base_entries=(\d+)")
NOT_FINISHED = "the comparison did not finish"


@dataclass
class Compared:
    status: int  # 0 identical, 1 differences, 2 the comparison failed
    lines: list[str] = field(default_factory=list)  # differing files, or the reason


def _first(log: str, prefix: str) -> str | None:
    for line in log.splitlines():
        if line.startswith(prefix):
            return line[len(prefix) :]
    return None


def side_complete(side: str, d: Path, nevents: int, prefix: Path) -> list[str]:
    """One "<side> <reason>" per gap; none for a complete side."""
    path = Path(d) / "job.log"
    if not path.is_file():
        return [f"{side} has no job.log"]
    log = path.read_text(errors="replace")
    gaps = []
    exits = [line.split()[1] for line in log.splitlines() if line.startswith("KFPCHECK_JOB_EXIT ")]
    if not exits:
        gaps.append(f"{side} has no recorded exit code")
    elif exits[-1] != "0":
        gaps.append(f"{side} exited {exits[-1]}")
    if not any(line.startswith("Finished") for line in log.splitlines()):
        gaps.append(f"{side} did not reach the end of the macro")
    n = sum(EVENT_LINE in line for line in log.splitlines())
    if n != nevents:
        gaps.append(f"{side} processed {n} of {nevents} events")
    lib = (_first(log, "KFPCHECK_LIB ") or "").split(" ")[0]
    if not lib.startswith(f"{prefix}/{LIB}"):  # the library name follows PREFIX/lib/: ".../new2" is not ".../new"
        gaps.append(f"{side} loaded {lib or 'no KFParticle library'}, expected {prefix}")
    if not (Path(d) / "perf.txt").is_file():
        gaps.append(f"{side} wrote no perf.txt")
    return gaps


def complete_gate(base_dir: Path, new_dir: Path, nevents: int, base_prefix: Path, new_prefix: Path) -> list[str]:
    """The gaps of both sides; empty when both did the same complete work. Output file names are left to the
    comparison: a channel with no candidates writes no file, which can be a real change."""
    if type(nevents) is not int or nevents <= 0:
        raise ValueError(f"bad event count {nevents!r}")
    return side_complete("base", base_dir, nevents, base_prefix) + side_complete("new", new_dir, nevents, new_prefix)


def _root_files(d: Path) -> list[str]:
    return sorted(str(p.relative_to(d)) for p in Path(d).rglob("*.root"))


def guard_outputs(base_dir: Path, new_dir: Path) -> str | None:
    """The same nTuple files on both sides, and base has some; else the reason."""
    b, n = _root_files(base_dir), _root_files(new_dir)
    missing_new = [f for f in b if f not in n]
    if missing_new:
        return f"{', '.join(missing_new)} missing on new"
    missing_base = [f for f in n if f not in b]
    if missing_base:
        return f"{', '.join(missing_base)} missing on base"
    if not b:
        return "no candidates on base in any channel"
    return None


def parse_compare_log(text: str) -> Compared:
    """The comparison's result from its log: the last KFPCOMPARE summary, the KFPCOMPARE_FAILED and _DIFF lines,
    and KFPPHYS_DONE (the physics summary, which runs last, finished)."""
    lines = text.splitlines()
    summaries = [line for line in lines if line.startswith("KFPCOMPARE ")]
    m = SUMMARY.fullmatch(summaries[-1]) if summaries else None
    if "KFPPHYS_DONE" not in lines or m is None:
        return Compared(2, [NOT_FINISHED])
    _, differing, failed, unpaired, base_entries = map(int, m.groups())
    if failed:  # failures first, so they never read as a change listing the files
        names = [line.split(" ", 1)[1] for line in lines if line.startswith("KFPCOMPARE_FAILED ")]
        return Compared(2, [f"could not compare {', '.join(names) or f'{failed} pairs'} (see the log)"])
    if base_entries == 0:
        return Compared(2, ["no candidates on base in any channel"])
    diffs = [line.split(" ", 1)[1] for line in lines if line.startswith("KFPCOMPARE_DIFF ")]
    return Compared(1 if differing + unpaired else 0, diffs)


def compare(base_dir: Path, new_dir: Path, log: Path) -> Compared:
    """Compares every nTuple of the two sides (compareKFPBuilds.C, compiled) and writes the per-channel physics
    numbers (physicsSummary.C) to the same LOG. Each ROOT run is in its own scope with a time limit."""
    log = Path(log)
    reason = guard_outputs(base_dir, new_dir)
    if reason:
        log.write_text(reason + "\n")
        return Compared(1, [reason])
    ref = jobs.shmdir("macros-compare")
    try:
        for name in ("compareKFPBuilds.C", "physicsSummary.C", "channels.txt"):
            shutil.copy(config.MACROS / name, ref)
        for side, d in (("base", base_dir), ("new", new_dir)):
            (ref / f"{side}.txt").write_text("".join(f"{Path(d) / f}\n" for f in _root_files(d)))
        binds = [("ro", Path(base_dir)), ("ro", Path(new_dir)), ("rw", ref), ("ro", RUN_ROOT.parent)]
        setup = [config.SETUP, config.load().release, ref]
        jobs.in_container(
            "compare",
            1200,
            binds,
            RUN_ROOT,
            setup + ["compareKFPBuilds.C+", ref / "base.txt", ref / "new.txt", "DecayTree", 20, "base", "new"],
            log=log,
        )
        jobs.in_container(
            "physics",
            600,
            binds,
            RUN_ROOT,
            setup + ["physicsSummary.C", ref / "base.txt", ref / "new.txt", ref / "channels.txt"],
            log=ref / "physics.log",
        )
        with log.open("a") as out:
            out.write((ref / "physics.log").read_text(errors="replace"))
    finally:
        jobs.remove_tree(ref)
    return parse_compare_log(log.read_text(errors="replace"))


def coverage(base_dir: Path) -> str:
    """ "untested channels: A, B" for the channels in macros/channels.txt with no base nTuple (a channel with no
    candidates on base writes no file and is never compared), or ""."""
    missing = []
    for line in (config.MACROS / "channels.txt").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        channel = line.split()[0]
        if not any(Path(base_dir).rglob(f"outputKFParticle_{channel}_reco_*.root")):
            missing.append(channel)
    return f"untested channels: {', '.join(missing)}" if missing else ""
