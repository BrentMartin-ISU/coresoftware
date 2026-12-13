"""Verdicts on the analyzer sweep's hits: one audit file per package, matched against its last run.

    python3 ../coresoftware-devtools/tidy/audit.py --stub offline/packages/trackreco    (in the checkout, in WSL)

An audit file, audit/<package>.toml in dev-tools, holds one [[hit]] per hit key (format: audit/README.md). Brent writes
the verdicts by hand, or Claude drafts them with who = "Claude (draft)" for his review. --stub appends an empty entry
for every hit of the package's last run that has none; it never rewrites what is there. match() sorts every hit and
entry into one state: judged, needs re-check (more copies than the verdict covers), unjudged, draft, carried (an
entry whose message no longer matches, with exactly one candidate in the same file and check) or orphan (an entry
that matches no hit). Nothing is dropped silently.
"""

import argparse
import json
import sys
import tomllib
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import NamedTuple

import sweep
from sweep import LINE_NUMBER, Key

from tidy import check_checkout

VERDICTS = ("real", "false-alarm", "unsure")
DRAFT = "Claude (draft)"
FIELDS = ("file", "check", "message", "count", "verdict", "reason", "who", "date")
AUDIT = Path(__file__).resolve().parent.parent / "audit"


@dataclass(frozen=True)
class Entry:  # a dataclass, not a NamedTuple: tuple has a count() method
    file: str
    check: str
    message: str
    count: int  # how many identical hits the verdict covers
    verdict: str  # one of VERDICTS, or "" for a stub not judged yet
    reason: str
    who: str
    date: str

    @property
    def key(self) -> Key:
        return (self.file, self.check, self.message)


def audit_path(package: str) -> Path:
    return AUDIT / f"{package}.toml"


def _entry(raw: object) -> Entry:
    """One [[hit]] table, checked; ValueError says what is wrong."""
    if not isinstance(raw, dict):
        raise ValueError("not a table")
    if extra := sorted(set(raw) - set(FIELDS)):
        raise ValueError(f"unknown field {', '.join(extra)}")
    if missing := [f for f in FIELDS if f not in raw]:
        raise ValueError(f"missing {', '.join(missing)}")
    if type(raw["count"]) is not int or raw["count"] < 1:
        raise ValueError(f"count must be a whole number of at least 1, not {raw['count']!r}")
    if bad := [f for f in FIELDS if f != "count" and not isinstance(raw[f], str)]:
        raise ValueError(f"{', '.join(bad)} must be text in quotes")
    if raw["verdict"] not in (*VERDICTS, ""):
        raise ValueError(f"verdict {raw['verdict']!r} is not one of {', '.join(VERDICTS)}")
    if raw["verdict"] and not (raw["reason"] and raw["who"]):
        raise ValueError("a verdict needs a reason and who")
    return Entry(**{**raw, "message": LINE_NUMBER.sub("line N", raw["message"])})


def load(path: Path) -> list[Entry]:
    """The entries of an audit file; [] when there is none. RuntimeError names the file and the bad entry."""
    if not path.exists():
        return []
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise RuntimeError(f"{path}: {e}") from None
    if extra := sorted(set(data) - {"hit"}):
        raise RuntimeError(f"{path}: unknown table {', '.join(extra)} (each entry is [[hit]])")
    entries: list[Entry] = []
    for i, raw in enumerate(data.get("hit", []), 1):
        try:
            entry = _entry(raw)
        except ValueError as e:
            raise RuntimeError(f"{path}: entry {i}: {e}") from None
        if any(x.key == entry.key for x in entries):
            raise RuntimeError(f"{path}: entry {i}: a second entry for {entry.file} {entry.check} {entry.message!r}")
        entries.append(entry)
    return entries


class Match(NamedTuple):
    judged: dict[Key, Entry]
    recheck: dict[Key, tuple[Entry, int]]  # the entry, and how many copies the last run has now
    unjudged: Counter[Key]
    drafts: dict[Key, Entry]
    carried: dict[Key, Entry]  # new key -> the entry whose message it replaces
    orphans: list[Entry]


def match(entries: list[Entry], hits: Counter[Key]) -> Match:
    by_key = {x.key: x for x in entries}
    judged, recheck, drafts, carried = {}, {}, {}, {}
    unjudged: Counter[Key] = Counter()
    for k, n in hits.items():
        x = by_key.get(k)
        if x is None or not x.verdict:
            unjudged[k] = n
        elif x.who == DRAFT:
            drafts[k] = x
        elif n > x.count:
            recheck[k] = (x, n)
        else:
            judged[k] = x
    left = [x for x in entries if x.key not in hits]
    # a reworded message (LLVM upgrade): same file and check, a hit nobody has an entry for
    candidates = {x.key: [k for k in unjudged if k not in by_key and k[:2] == x.key[:2]] for x in left if x.verdict}
    claims = Counter(k for ks in candidates.values() for k in ks)
    orphans = []
    for x in left:
        ks = candidates.get(x.key, [])
        if len(ks) == 1 and claims[ks[0]] == 1:
            carried[ks[0]] = x
            del unjudged[ks[0]]
        else:
            orphans.append(x)
    return Match(judged, recheck, unjudged, drafts, carried, orphans)


def stub_text(items: Iterable[tuple[Key, int]], today: str) -> str:
    """Empty [[hit]] entries to fill in; json.dumps writes a valid TOML basic string."""
    blocks = []
    for (file, check, message), n in items:
        values = {"file": file, "check": check, "message": message}
        lines = [f"{f} = {json.dumps(v)}" for f, v in values.items()]
        lines += [f"count = {n}", 'verdict = ""', 'reason = ""', 'who = ""', f"date = {json.dumps(today)}"]
        blocks.append("[[hit]]\n" + "\n".join(lines) + "\n")
    return "\n".join(blocks)


def hits(run: dict) -> Counter[Key]:
    """A last-run file's hits as keys with their copies (as sweep.count makes them)."""
    return Counter((h["file"], h["check"], LINE_NUMBER.sub("line N", h["message"])) for h in run["hits"])


def without_verdict(m: Match, found: Counter[Key]) -> int:
    """Hits, in copies, that still need Brent: unjudged, re-check, carried and draft."""
    return sum(m.unjudged.values()) + sum(found[k] for k in (*m.recheck, *m.carried, *m.drafts))


def done_reasons(run: dict, cases_result: dict | None, m: Match) -> list[str]:
    """Why the package is not done yet; [] = done (the spec's "Success, per package")."""
    if "failed_built" not in run or "release" not in run:
        return ["rerun the sweep: its last run predates the done-check"]
    reasons = []
    if run["failed_built"]:
        reasons.append(f"{len(run['failed_built'])} built files failed to compile")
    if cases_result is None:
        reasons.append("cases never run")
    elif not cases_result["ok"]:
        reasons.append(f"cases failed: {', '.join(cases_result['failed'])}")
    elif cases_result["release"] != run["release"]:
        reasons.append(f"cases ran on {cases_result['release']}, the sweep on {run['release']}")
    if n := without_verdict(m, hits(run)):
        reasons.append(f"{n} hits without a verdict")
    if m.orphans:
        reasons.append(f"{len(m.orphans)} verdicts match no hit")
    return reasons


def read_run(repo: Path, package: str) -> dict | None:
    """The package's last-run file, None when it never ran; RuntimeError when it can't be read."""
    path = sweep.last_run(sweep.baseline_path(repo, package))
    if not path.exists():
        return None
    try:
        run = json.loads(path.read_text(encoding="utf-8"))
        hits(run)
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise RuntimeError(f"last run unreadable ({path}): {e}") from None
    return run


def stub(repo: Path, package: str) -> str:
    run = read_run(repo, package)
    if run is None:
        raise RuntimeError(f"{package} has no sweep run yet: run sweep.py --package {package} first")
    path = audit_path(package)
    entries = load(path)
    found = hits(run)
    # a carried hit keeps its old entry until Brent edits the message: a stub for it would orphan that verdict
    have = {x.key for x in entries} | set(match(entries, found).carried)
    missing = [(k, n) for k, n in sorted(found.items()) if k not in have]
    if missing:
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        path.parent.mkdir(parents=True, exist_ok=True)
        sep = "" if not old else ("\n" if old.endswith("\n") else "\n\n")
        path.write_text(old + sep + stub_text(missing, date.today().isoformat()), encoding="utf-8", newline="\n")
    return f"audit: {len(missing)} entries to fill in added to {path}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stub", metavar="PACKAGE", required=True, help="add empty entries for unjudged hits")
    args = parser.parse_args(argv)
    try:
        repo = Path.cwd()
        check_checkout(repo)
        print(stub(repo, args.stub.strip("/")))
    except RuntimeError as e:
        print(f"audit: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
