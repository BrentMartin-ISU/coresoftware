"""clang-tidy with the repo's .clang-tidy and the CI job's flags, on one coresoftware checkout (runs in WSL).

    python3 ../coresoftware-devtools/tidy/tidy.py [--json] [--checks LIST] [--header-filter RE] [FILE.cc ...]

Run from the checkout root. Default files: every .cc of KFParticle_sPHENIX; default header filter: KFParticle_sPHENIX.
It writes compile_commands.json (compile_commands.py), runs the stack's run-clang-tidy (LLVM 20, as CI) on it, and
prints each warning or error once, with its path relative to the checkout:
  - text (default): "path:line:col: level: message [checks]", the form VS Code's $gcc problem matcher reads;
  - --json: {"version", "ci_checks" (the checks the repo's .clang-tidy enables), "diagnostics"} for the pre-push hook.
--checks adds checks to the repo's list (clang-tidy appends command-line checks), e.g. the stricter ones.
Exit 0 when clang-tidy ran (whatever it found), 2 when it could not run.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

import compile_commands
import stack

LINE = re.compile(r"^(?P<path>.+?):(?P<line>\d+):(?P<col>\d+): (?P<level>warning|error): (?P<rest>.*)$")
CHECKS = re.compile(r"^(?P<message>.*) \[(?P<checks>[^\[\] ]+)\]$")


class Diagnostic(NamedTuple):
    path: str
    line: int
    col: int
    level: str  # "warning" or "error"
    message: str
    checks: tuple[str, ...]


def parse_diagnostics(text: str, repo: str) -> list[Diagnostic]:
    """Warnings and errors from clang-tidy output, paths made relative to repo, each once, in first-seen order."""
    prefix = repo.replace("\\", "/").rstrip("/").lower() + "/"
    seen: dict[Diagnostic, None] = {}
    for row in text.splitlines():
        m = LINE.match(row.rstrip("\r"))
        if not m:
            continue
        path = m["path"].replace("\\", "/")
        if path.lower().startswith(prefix):
            path = path[len(prefix) :]
        c = CHECKS.match(m["rest"])
        message, checks = (c["message"], tuple(c["checks"].split(","))) if c else (m["rest"], ())
        seen.setdefault(Diagnostic(path, int(m["line"]), int(m["col"]), m["level"], message, checks), None)
    return list(seen)


def tool_failed(returncode: int, diagnostics: list[Diagnostic]) -> bool:
    """clang-tidy exits non-zero only for compile errors (the repo sets no WarningsAsErrors), which are results.
    A non-zero exit without any error diagnostic means a file was not checked: a crash, not a clean result."""
    return returncode != 0 and not any(d.level == "error" for d in diagnostics)


def check_checkout(repo: Path) -> None:
    if not (repo / ".clang-tidy").is_file():
        raise RuntimeError(f"{repo} is not a coresoftware checkout (run it from the checkout root)")


def analyze(repo: Path, files: list[str], checks: str, header_filter: str) -> tuple[list[Diagnostic], dict[str, str]]:
    """run-clang-tidy on the files, with the stack and compile_commands.json; returns the diagnostics and the stack
    environment. Raises RuntimeError when it could not run (also used by sweep.py)."""
    env = stack.stack_env(stack.release())
    folder = compile_commands.write(repo, files, env)

    cmd = ["run-clang-tidy", "-quiet", "-p", str(folder), "-header-filter", header_filter]
    if checks:
        cmd.append(f"-checks={checks}")  # one argument: a list starting with "-" would read as an option
    cmd += [re.escape(f"{repo.as_posix()}/{f}") + "$" for f in files]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, errors="replace", env=env, cwd=repo)
    except FileNotFoundError:
        raise RuntimeError("no run-clang-tidy in the sPHENIX stack") from None
    diagnostics = parse_diagnostics(p.stdout + "\n" + p.stderr, repo.as_posix())
    if tool_failed(p.returncode, diagnostics):
        tail = " | ".join((p.stderr or p.stdout).strip().splitlines()[-3:])
        raise RuntimeError(f"run-clang-tidy failed (exit {p.returncode}): {tail}")
    return diagnostics, env


def run(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="tidy.py")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--checks", default="")
    ap.add_argument("--header-filter", default="KFParticle_sPHENIX")
    ap.add_argument("files", nargs="*")
    args = ap.parse_args(argv)

    repo = Path.cwd()
    check_checkout(repo)
    files = args.files or compile_commands.kfp_sources(repo)
    diagnostics, env = analyze(repo, files, args.checks, args.header_filter)
    folder = compile_commands.out_dir(repo)

    if args.json:
        version = subprocess.run(["clang-tidy", "--version"], capture_output=True, text=True, env=env).stdout
        listed = subprocess.run(
            ["clang-tidy", "--list-checks", "-p", str(folder), f"{repo.as_posix()}/{files[0]}"],
            capture_output=True,
            text=True,
            env=env,
            cwd=repo,
        ).stdout
        print(
            json.dumps(
                {
                    "version": next((v.strip() for v in version.splitlines() if "version" in v.lower()), ""),
                    "ci_checks": [c.strip() for c in listed.splitlines()[1:] if c.startswith(" ") and c.strip()],
                    "diagnostics": [d._asdict() for d in diagnostics],
                }
            )
        )
    else:
        for d in diagnostics:
            checks = f" [{','.join(d.checks)}]" if d.checks else ""
            print(f"{d.path}:{d.line}:{d.col}: {d.level}: {d.message}{checks}")
        n_err = sum(d.level == "error" for d in diagnostics)
        print(f"tidy: {len(diagnostics) - n_err} warnings, {n_err} errors in {len(files)} files", file=sys.stderr)
    return 0


def main(argv: list[str]) -> int:
    try:
        return run(argv)
    except RuntimeError as e:
        print(f"tidy: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
