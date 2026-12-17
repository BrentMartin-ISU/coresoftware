"""pre-commit hook "tidy-changed" (pre-push stage): clang-tidy with the CI job's flags on the lines a pushed branch
changed against upstream/master (fetched first, so merged work of others is not taken for the branch's).

  refuses: a compile error in a checked file, or a CI clang-tidy warning on a changed line;
  reports: the number of older CI warnings (not on changed lines), and hits of the stricter checks in
           ../tidy/strict-checks.txt on changed lines (report only; also written to ../tidy/logs/strict-last-push.log,
           because VS Code shows hook output only when a push fails).

clang-tidy runs in WSL (../tidy/tidy.py, the sPHENIX stack from CVMFS) on the working tree, so it runs only when the
pushed commit is HEAD and the changed files have no uncommitted edits; otherwise it says why and lets the push go.
Every changed .cc is checked, including one where lines were only deleted. Skip once: git push --no-verify
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from devtools_config import distro, load_config
from rules import parse_added

DEVTOOLS = Path(__file__).resolve().parent.parent
UPSTREAM = "refs/remotes/upstream/master"
CPP = ("*.cc", "*.h", "*.C", "*.cpp", "*.hpp")
SOURCES = (".cc", ".C", ".cpp")
FETCH_TIMEOUT = 60  # seconds


class TidyFailed(Exception):
    pass


def say(text: str) -> None:
    print(f"pre-push: {text}", file=sys.stderr)  # VS Code shows only stderr when a push fails


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def refresh_upstream() -> None:
    """Fetch upstream/master. A stale one makes the merge-base too old, so work already merged upstream is checked as
    if this branch had changed it. Without an answer (offline) it warns, and the last fetched one is used."""
    cmd = [
        "git",
        "fetch",
        "--quiet",
        "--no-tags",
        "--no-write-fetch-head",
        "upstream",
        f"+refs/heads/master:{UPSTREAM}",
    ]
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}  # never wait for a login
    try:
        # no pipes: on a timeout git's child process would keep them open, and run() would wait for it
        ok = (
            subprocess.run(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                env=env,
                timeout=FETCH_TIMEOUT,
            ).returncode
            == 0
        )
    except subprocess.TimeoutExpired:
        ok = False
    if not ok:
        when = git("log", "-1", "--format=%cs", UPSTREAM).stdout.strip() or "none"
        say(f"WARNING could not refresh upstream/master (offline?), using the local one (last commit: {when})")


def read_strict(path: Path) -> list[str]:
    """Exact check names from strict-checks.txt; a wildcard or '-name' line would change which checks refuse."""
    if not path.is_file():
        return []
    names = (row.split("#", 1)[0].strip() for row in path.read_text(encoding="utf-8").splitlines())
    return [n for n in names if n and n[0].isalpha() and n[0].islower() and all(c.isalnum() or c in ".-" for c in n)]


def changed_lines(diff: str) -> dict[str, set[int]]:
    lines: dict[str, set[int]] = {}
    for added in parse_added(diff):
        if added.file is not None:
            lines.setdefault(added.file, set()).add(added.line)
    return lines


def classify(diag: dict, ci: set[str], strict: set[str]) -> str:
    """'strict' (report only) when one of its names is a stricter check and none is enabled by the repo."""
    names = set(diag["checks"])
    return "strict" if names & strict and not names & ci else "ci"


def decode(raw: bytes) -> str:
    # wsl.exe writes its own errors (no such distro, WSL not installed) in UTF-16
    return raw.decode("utf-16-le", "replace") if b"\x00" in raw else raw.decode("utf-8", "replace")


def run_tidy(repo: Path, files: list[str], checks: list[str], header_filter: str, distro: str) -> dict:
    args = ["--json", "--checks", ",".join(checks), "--header-filter", header_filter, *files]
    fake = os.environ.get("DEVTOOLS_TIDY_CMD")  # tests: a script standing in for WSL
    cmd = (
        [sys.executable, fake]
        if fake
        else ["wsl.exe", "-d", distro, "--cd", str(repo), "--", "python3", "../coresoftware-devtools/tidy/tidy.py"]
    )
    try:
        p = subprocess.run(cmd + args, capture_output=True, cwd=repo)
    except FileNotFoundError as e:
        raise TidyFailed(str(e)) from None
    if p.returncode != 0:
        # tidy.py writes its causes to stderr; wsl.exe writes its own (no such distro, ...) to stdout
        text = decode(p.stderr).strip() or decode(p.stdout).strip()
        tail = " | ".join(row.strip() for row in text.splitlines()[-3:]) or f"exit {p.returncode}"
        raise TidyFailed(tail)
    try:
        return json.loads(decode(p.stdout))
    except json.JSONDecodeError:
        raise TidyFailed("tidy.py printed no JSON") from None


def check(repo: Path, sha: str, base: str, changed: list[str], distro: str, log: Path) -> int:
    sources = [f for f in changed if f.endswith(SOURCES)]
    if not sources:
        say("only headers changed, no .cc to run clang-tidy on")
        return 0
    lines = changed_lines(
        git(
            "diff",
            "-U0",
            "--no-color",
            "--no-ext-diff",
            "--src-prefix=a/",
            "--dst-prefix=b/",
            base,
            sha,
            "--",
            *changed,
        ).stdout
    )
    strict_names = read_strict(DEVTOOLS / "tidy" / "strict-checks.txt")
    header_filter = "|".join(sorted({Path(f).parent.name for f in sources}))
    say(f"clang-tidy on {len(sources)} file(s) in WSL ...")
    try:
        result = run_tidy(repo, sources, strict_names, header_filter, distro)
    except TidyFailed as e:
        say(f"clang-tidy could not run in WSL ({distro}): {e}")
        return 1
    ci = set(result.get("ci_checks", []))
    strict = set(strict_names)
    if not ci:  # without the repo's list nothing can be told apart: drop the stricter checks' hits (as before)
        say("the repo's check list is missing, so the stricter checks are not reported this time")
        result["diagnostics"] = [
            d for d in result["diagnostics"] if not set(d["checks"]) or not set(d["checks"]) <= strict
        ]
        strict = set()
    status = 0
    errors = [d for d in result["diagnostics"] if d["level"] == "error"]
    warns = [d for d in result["diagnostics"] if d["level"] == "warning" and "clang-tidy-config" not in d["checks"]]

    def show(d: dict) -> str:
        checks = f" [{','.join(d['checks'])}]" if d["checks"] else ""
        return f"    {d['path']}:{d['line']} {d['message']}{checks}"

    def on_changed(d: dict) -> bool:
        return d["line"] in lines.get(d["path"], ())

    if errors:
        say("compile errors:")
        for d in errors[:10]:
            print(show(d), file=sys.stderr)
        status = 1
    ci_warns = [d for d in warns if classify(d, ci, strict) == "ci"]
    new = [d for d in ci_warns if on_changed(d)]
    if new:
        say("clang-tidy warnings on lines this branch changed:")
        for d in new:
            print(show(d), file=sys.stderr)
        status = 1
    if len(ci_warns) > len(new):
        say(f"{len(ci_warns) - len(new)} older warnings in the checked files (not on changed lines, not refused)")
    strict_new = [d for d in warns if classify(d, ci, strict) == "strict" and on_changed(d)]
    if strict_new:
        say(f"stricter checks (report only), {len(strict_new)} on changed lines:")
        text = "".join(show(d) + "\n" for d in strict_new)
        print(text, end="", file=sys.stderr)
        log.write_text(text, encoding="utf-8")
        say(f"the stricter hits are also in {log}")
    if status == 0:
        say(f"clang-tidy clean on {len(sources)} file(s), no warnings on changed lines")
    return status


def main() -> int:
    log = Path(os.environ.get("DEVTOOLS_STRICT_LOG") or DEVTOOLS / "tidy" / "logs" / "strict-last-push.log")
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("")  # only this push's hits
    repo = Path(git("rev-parse", "--show-toplevel").stdout.strip())
    head = git("rev-parse", "HEAD").stdout.strip()
    sha = os.environ.get("PRE_COMMIT_TO_REF") or head
    if git("rev-parse", sha).stdout.strip() != head:
        say(f"{sha[:7]} is not HEAD, clang-tidy not run (it checks the working tree)")
        return 0
    refresh_upstream()
    mb = git("merge-base", UPSTREAM, sha)
    if mb.returncode != 0:
        say("no merge-base with upstream/master, clang-tidy not run")
        return 0
    base = mb.stdout.strip()
    changed = git("diff", "--name-only", "--diff-filter=ACMR", base, sha, "--", *CPP).stdout.split()
    if not changed:
        say("no C++ files changed against upstream/master, nothing to check")
        return 0
    if git("status", "--porcelain", "--", *changed).stdout.strip():
        say("the changed files have uncommitted edits, clang-tidy not run (commit or stash them first)")
        return 0
    status = check(repo, sha, base, changed, distro(load_config()), log)
    if status:
        say("push refused (fix the lines above, or skip once with git push --no-verify)")
    return status


if __name__ == "__main__":
    sys.exit(main())
