"""pre-commit hook "project-rules": refuses rule breaks on the ADDED lines of the staged diff.

  R1 KFParticle_sPHENIX returns only Fun4AllReturnCodes::EVENT_OK or DONOTREGISTERSUBSYSTEM
  R2 KFParticle_sPHENIX: no DONOTREGISTERSUBSYSTEM inside InitRun (Fun4AllServer exits on it there)
  R3 KFParticle_sPHENIX: no exit/abort (a failing KFP must not kill a production job)
  R5 everywhere: this machine's user folder and computer name, and PRIVATE_PATTERNS from config.local.toml

Only added lines count, so a merge from master is never refused for upstream's own code (master KFP has an exit(1)).
Run from the root of the repository being committed (pre-commit does). Skip once: git commit --no-verify.
"""

import os
import re
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import NamedTuple

from devtools_config import load_config

KFP = "offline/packages/KFParticle_sPHENIX/"
ALLOWED_CODES = {"EVENT_OK", "DONOTREGISTERSUBSYSTEM"}
RETURN_CODE = re.compile(r"Fun4AllReturnCodes::([A-Z_]+)")
EXIT_CALL = re.compile(r"(^|[^A-Za-z0-9_])(std::)?(exit|abort|_Exit|quick_exit)\s*\(|gSystem->Exit\s*\(")
# a function's first line: starts at column 0 with a name, has a "(", is not a declaration ending in ";"
FUNCTION_START = re.compile(r"[A-Za-z_].*\(")
HUNK = re.compile(r"^@@ -\S+ \+(\d+)")


class AddedLine(NamedTuple):
    file: str
    line: int
    text: str
    function: str  # the enclosing function's first line, as far as the diff shows it


def unquote_path(path: str) -> str:
    """Git quotes a path with spaces or non-ASCII characters: "b/a b.cc", with C escapes (octal for UTF-8 bytes)."""
    if len(path) >= 2 and path[0] == path[-1] == '"':
        path = path[1:-1].encode("latin-1").decode("unicode_escape").encode("latin-1").decode("utf-8")
    return path


def parse_added(diff: str) -> list[AddedLine]:
    added = []
    file, line, function = None, 0, ""
    for row in diff.splitlines():
        if row.startswith("+++ "):
            # a name with a space is not quoted but ends in a tab; one with non-ASCII characters is quoted
            name = unquote_path(row[4:].rstrip("\t"))
            file = name[2:] if name.startswith("b/") else None  # "/dev/null" for a deleted file
        elif row.startswith("--- "):
            continue
        elif m := HUNK.match(row):
            line, function = int(m.group(1)) - 1, ""
        elif file and row[:1] in (" ", "+"):
            line += 1
            code = row[1:]
            if FUNCTION_START.match(code) and not code.rstrip().endswith(";"):
                function = code
            if row[0] == "+":
                added.append(AddedLine(file, line, code, function))
    return added


def kfp_rule_hits(lines: list[AddedLine]) -> list[str]:
    hits = []
    for a in lines:
        if not a.file.startswith(KFP):
            continue
        code = a.text.split("//", 1)[0]
        where = f"{a.file}:{a.line}"
        for name in RETURN_CODE.findall(code):
            if name not in ALLOWED_CODES:
                hits.append(
                    f"R1 {where}: Fun4AllReturnCodes::{name} (KFParticle returns only EVENT_OK or DONOTREGISTERSUBSYSTEM)"
                )
            elif name == "DONOTREGISTERSUBSYSTEM" and re.search(r"::InitRun\s*\(", a.function):
                hits.append(
                    f"R2 {where}: DONOTREGISTERSUBSYSTEM in InitRun (Fun4AllServer exits on any non-EVENT_OK code "
                    "there; disable the module instead)"
                )
        if EXIT_CALL.search(code):
            hits.append(
                f"R3 {where}: exit/abort in KFParticle (a failing KFP must not end the job; return "
                "DONOTREGISTERSUBSYSTEM from Init)"
            )
    return hits


def machine_patterns(env: Mapping[str, str]) -> list[str]:
    """This machine's user folder (Windows and Linux) and computer name, read at run time: never written in a file."""
    patterns = []
    home = Path(env.get("USERPROFILE") or env.get("HOME") or "").name
    if home:
        patterns.append(r"[Uu]sers[/\\]+" + re.escape(home))
    if env.get("USERNAME"):
        patterns.append("/home/" + re.escape(env["USERNAME"]) + r"""([/"' ]|$)""")
    if env.get("COMPUTERNAME"):
        patterns.append(re.escape(env["COMPUTERNAME"]))
    return patterns


def private_rule_hits(lines: list[AddedLine], patterns: list[str]) -> list[str]:
    if not patterns:
        return []
    combined = re.compile("|".join(f"(?:{p})" for p in patterns))  # one search per line: fast on huge merges
    return [
        f"R5 {a.file}:{a.line}: a private path or host (this machine, or PRIVATE_PATTERNS in the config)"
        for a in lines
        if combined.search(a.text)
    ]


def staged_diff(*args: str) -> str:
    cmd = ["git", "diff", "--cached", "--no-color", "--no-ext-diff", *args]
    return subprocess.run(cmd, check=True, capture_output=True, encoding="utf-8", errors="replace").stdout


def main() -> int:
    config = load_config()
    # --function-context puts each change inside its whole function, so R2 can see which function a line is in
    kfp_lines = parse_added(staged_diff("--function-context", "--", KFP))
    all_lines = parse_added(staged_diff("-U0"))
    patterns = machine_patterns(os.environ)
    if config["PRIVATE_PATTERNS"]:
        patterns.append(config["PRIVATE_PATTERNS"])
    hits = kfp_rule_hits(kfp_lines) + private_rule_hits(all_lines, patterns)
    if not hits:
        return 0
    print("pre-commit: project rules broken by added lines:", file=sys.stderr)
    for hit in hits:
        print(f"    {hit}", file=sys.stderr)
    print("pre-commit: commit refused (fix the files above, or skip once with git commit --no-verify)", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
