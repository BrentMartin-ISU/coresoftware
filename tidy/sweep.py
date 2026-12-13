"""clang-analyzer over KFParticle_sPHENIX, reported against an accepted baseline (runs in WSL).

    python3 ../coresoftware-devtools/tidy/sweep.py [--accept] [--baseline PATH] [FILE.cc ...]

Run from the checkout root, by hand (never from a hook). It runs tidy.py's pipeline with only the clang-analyzer-*
checks, which follow paths through the code (null dereferences, use-after-free, leaks, uninitialised reads), and
compares the hits with the baseline. A hit's key is (file, checks, message) without the line, so a hit whose line
moved is not new. It prints:
  - each new hit as "path:line:col: warning: message [checks]", the form VS Code's $gcc problem matcher reads;
  - "fixed: ..." for baseline hits gone, "not checked: ..." for baseline hits it could not look for;
  - "sweep: N new, M fixed, K accepted, F files failed to compile, took Ts" on stderr.
--accept stores this run's hits as the baseline; it refuses when a file failed to compile. The baseline is never
changed otherwise. Exit 0 when the sweep ran (whatever it found), 2 when it could not.
"""

import argparse
import json
import re
import sys
import time
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple

import compile_commands
from tidy import Diagnostic, analyze, check_checkout

Key = tuple[str, str, str]  # (path, checks joined by ",", message with line numbers normalised)
LINE_NUMBER = re.compile(r"\bline \d+")
# the leading -* drops the repo's list: only the analyzer runs. Padding is dropped (Brent, 2026-12-13): struct layout,
# not a bug, and it fired on the one-per-module KFParticle_Config.
CHECKS = "-*,clang-analyzer-*,-clang-analyzer-optin.performance.Padding"
HEADER_FILTER = "KFParticle_sPHENIX"


def key(d: Diagnostic) -> Key:
    return (d.path, ",".join(d.checks), LINE_NUMBER.sub("line N", d.message))


def count(diagnostics: Iterable[Diagnostic]) -> Counter[Key]:
    """The analyzer warnings only: compile errors are failures, not hits, and other checks belong to tidy.py."""
    return Counter(
        key(d) for d in diagnostics if d.level == "warning" and any(c.startswith("clang-analyzer-") for c in d.checks)
    )


class Diff(NamedTuple):
    new: Counter[Key]
    fixed: Counter[Key]
    unchecked: Counter[Key]


def _only(hits: Counter[Key], checked: set[str] | None) -> Counter[Key]:
    return hits if checked is None else Counter({k: n for k, n in hits.items() if k[0] in checked})


def diff(baseline: Counter[Key], current: Counter[Key], checked: set[str] | None, failed: set[str]) -> Diff:
    """checked: None on a full run, else the .cc files of a subset run (a header's hits can't be pinned to one .cc,
    so a subset run compares no header). When any file failed to compile, no hit is reported fixed: an error is
    reported where it is (often a header), not in the .cc whose analysis it stopped, so which files were analysed
    is unknown. The hits gone are then unchecked."""
    baseline, current = _only(baseline, checked), _only(current, checked)
    gone = baseline - current
    if failed:
        return Diff(current - baseline, Counter(), gone)
    return Diff(current - baseline, gone, Counter())


def accept(baseline: Counter[Key], current: Counter[Key], checked: set[str] | None) -> Counter[Key]:
    if checked is None:
        return Counter(current)
    kept = Counter({k: n for k, n in baseline.items() if k[0] not in checked})
    return kept + _only(current, checked)


def load(path: Path) -> Counter[Key] | None:
    """None when there is no baseline yet. A file that exists but can't be read is an error, never "no baseline":
    that would report every hit as new, and the next --accept would overwrite the triage."""
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("hits"), list):
            raise ValueError("not a version 1 baseline")
        hits: Counter[Key] = Counter()
        for h in data["hits"]:
            fields = (h["file"], h["check"], h["message"])
            if not all(isinstance(f, str) for f in fields) or not isinstance(h["count"], int) or h["count"] < 1:
                raise ValueError(f"bad entry {h!r}")
            hits[fields] += h["count"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise RuntimeError(f"baseline {path} is unreadable ({e}); fix or delete it") from None
    return hits


def save(path: Path, hits: Counter[Key]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [{"file": f, "check": c, "message": m, "count": n} for (f, c, m), n in sorted(hits.items())]
    path.write_text(json.dumps({"version": 1, "hits": rows}, indent=1) + "\n", encoding="utf-8", newline="\n")


def summary(d: Diff, accepted: int, failed: int, seconds: float) -> str:
    new, fixed = sum(d.new.values()), sum(d.fixed.values())
    return (
        f"sweep: {new} new, {fixed} fixed, {accepted} accepted, {failed} files failed to compile, took {seconds:.0f}s"
    )


def _line(k: Key, n: int) -> str:
    path, checks, message = k
    return f"{path}: {message} [{checks}]" + (f" (x{n})" if n > 1 else "")


def _relative(repo: Path, name: str) -> str:
    """A file argument as the repo-relative POSIX path the diagnostics use; a file that is not there is an error,
    never a run that finds nothing."""
    path = (repo / name).resolve()
    if not path.is_file() or not path.is_relative_to(repo.resolve()):
        raise RuntimeError(f"{name} is not a file in this checkout (give its path from the checkout root)")
    return path.relative_to(repo.resolve()).as_posix()


def run(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="sweep.py")
    ap.add_argument("--accept", action="store_true")
    ap.add_argument("--baseline", type=Path)
    ap.add_argument("files", nargs="*")
    args = ap.parse_args(argv)

    repo = Path.cwd()
    check_checkout(repo)
    named = [_relative(repo, f) for f in args.files]
    files = named or compile_commands.kfp_sources(repo)
    checked = set(named) if named else None
    if args.baseline is not None and not args.baseline.is_absolute():
        raise RuntimeError(f"--baseline {args.baseline} must be an absolute path (a WSL path when run in WSL)")
    path = args.baseline or compile_commands.out_dir(repo) / "sweep-baseline.json"
    baseline = load(path)  # before the slow part: a corrupt baseline stops the run at once

    start = time.monotonic()
    diagnostics, _ = analyze(repo, files, CHECKS, HEADER_FILTER)
    seconds = time.monotonic() - start
    failed = {d.path for d in diagnostics if d.level == "error"}
    current = count(diagnostics)
    d = diff(baseline or Counter(), current, checked, failed)

    # which of N identical hits is the new one is unknowable; print the last d.new[k] of them, in line order
    left, shown = Counter(d.new), []
    for h in sorted((h for h in diagnostics if left[key(h)]), key=lambda h: (h.path, -h.line, -h.col)):
        if left[key(h)] > 0:
            left[key(h)] -= 1
            shown.append(h)
    for h in sorted(shown, key=lambda h: (h.path, h.line, h.col)):
        print(f"{h.path}:{h.line}:{h.col}: warning: {h.message} [{','.join(h.checks)}]")
    for k, n in sorted(d.fixed.items()):
        print("fixed: " + _line(k, n))
    for k, n in sorted(d.unchecked.items()):
        print("not checked: " + _line(k, n))
    for f in sorted(failed):
        print(f"sweep: {f} failed to compile, so it was not analysed", file=sys.stderr)
    if checked is not None:
        print("sweep: subset run, header hits not compared", file=sys.stderr)
    if baseline is None:
        print("sweep: no baseline yet, every hit is new (run with --accept to keep them)", file=sys.stderr)
    kept = sum(_only(baseline or Counter(), checked).values()) - sum(d.fixed.values()) - sum(d.unchecked.values())
    print(summary(d, kept, len(failed), seconds), file=sys.stderr)

    if args.accept:
        if failed:
            raise RuntimeError(f"not accepting: {', '.join(sorted(failed))} failed to compile, their hits are unknown")
        hits = accept(baseline or Counter(), current, checked)
        save(path, hits)
        print(f"sweep: accepted {sum(hits.values())} hits into {path}", file=sys.stderr)
    return 0


def main(argv: list[str]) -> int:
    try:
        return run(argv)
    except RuntimeError as e:
        print(f"sweep: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
