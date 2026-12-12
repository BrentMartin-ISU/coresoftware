"""review: one change, outside AI reviewers in parallel, private content kept back. Run from the repository being
reviewed:

    python ../coresoftware-devtools/review/review.py [--staged | --base REF] [--only NAME ...]
    python ../coresoftware-devtools/review/review.py verdict RUN ID confirmed|rejected|disputed "REASON" [--same-as ID]
    python ../coresoftware-devtools/review/review.py report RUN
    python ../coresoftware-devtools/review/review.py stats

Order of a run: the clean sparse checkout (checkout.py) -> every byte that would be sent is scanned (privacy.py) and a
hit stops the run before anything leaves -> the reviewers at once (today CodeRabbit, in the checkout), 600 s each ->
review/runs/<time>/ gets findings.jsonl, status.json and each raw output -> the report.
Exit codes: 0 run written; 1 nothing sent (nothing to review, a private hit, a stale folder, another run going).
REVIEW_TOOLS_DIR names one folder holding the reviewers' .exe files (the tests use it).
Copilot CLI and opencode were removed 2026-12-11: locked down, neither could receive the change reliably.
See docs/how-it-works/review.md.
"""

import argparse
import os
import subprocess
import sys
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "hooks"))

import coderabbit  # noqa: E402
from checkout import Busy, NothingToReview, StaleTemp, prepared  # noqa: E402
from devtools_config import load_config  # noqa: E402
from findings import ReviewerResult, report, set_verdict, stats, write_run  # noqa: E402
from privacy import check_outgoing  # noqa: E402

REVIEWERS = ("coderabbit",)
RAW = {"coderabbit": "coderabbit.ndjson"}
TIMEOUT = 600
RUNS = HERE / "runs"
Runner = Callable[[list[str], Path, str, int], tuple[int, str]]


def default_tools() -> dict[str, Path]:
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    return {
        "coderabbit": local / "Programs" / "coderabbit" / "coderabbit.exe",
    }


def find_tool(name: str) -> Path | None:
    folder = os.environ.get("REVIEW_TOOLS_DIR")
    path = Path(folder) / f"{name}.exe" if folder else default_tools()[name]
    return path if path.is_file() else None


def subprocess_runner(cmd: list[str], cwd: Path, stdin: str, timeout: int) -> tuple[int, str]:
    p = subprocess.run(
        cmd, cwd=cwd, input=stdin, capture_output=True, encoding="utf-8", errors="replace", timeout=timeout
    )
    return p.returncode, p.stdout + (("\n" + p.stderr) if p.stderr else "")


def _new_run_dir(runs_root: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir, n = runs_root / stamp, 1
    while run_dir.exists():
        n += 1
        run_dir = runs_root / f"{stamp}-{n}"
    run_dir.mkdir(parents=True)
    return run_dir


def run_review(
    repo: Path,
    base: str | None,
    only: list[str],
    runs_root: Path,
    env: Mapping[str, str],
    config: Mapping[str, str] | None = None,
    runner: Runner = subprocess_runner,
    timeout: int = TIMEOUT,
) -> tuple[int, Path | None]:
    config = load_config() if config is None else config
    names = [n for n in REVIEWERS if not only or n in only]
    try:
        with prepared(repo, base) as change:
            scratch = change.tmp / "scan"
            scratch.mkdir()
            hits = check_outgoing(change.diff, change.files, change.checkout, scratch, env, config)
            if hits:
                print("review: nothing sent — private or secret content in what would be sent:", file=sys.stderr)
                for hit in hits:
                    print(f"    {hit}", file=sys.stderr)
                return 1, None
            raw: dict[str, str] = {}

            def one(name: str) -> ReviewerResult:
                exe = find_tool(name)
                if exe is None:
                    return ReviewerResult(name, "missing", "", "", [], note="not installed")
                try:
                    _, raw[name] = runner(coderabbit.command(exe), change.checkout, "", timeout)
                    return coderabbit.parse(raw[name])
                except subprocess.TimeoutExpired:
                    return ReviewerResult(name, "timeout", "", "", [], note=f"no answer in {timeout} s")
                except Exception as e:  # one reviewer's crash must not lose the others' findings
                    return ReviewerResult(name, "failed", "", "", [], note=f"{type(e).__name__}: {e}")

            with ThreadPoolExecutor(max_workers=len(names)) as pool:
                results = list(pool.map(one, names))
    except (Busy, NothingToReview, StaleTemp) as e:
        print(f"review: {e}", file=sys.stderr)
        return 1, None

    run_dir = _new_run_dir(runs_root)
    for name, out in raw.items():
        (run_dir / RAW[name]).write_text(out, encoding="utf-8", newline="\n")
    write_run(run_dir, results)
    print(report(run_dir))
    return 0, run_dir


def main(argv: list[str], runs_root: str | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # piped on Windows they default to cp1252; comments hold arrows, emoji
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    runs = Path(runs_root) if runs_root else RUNS
    if argv and argv[0] in ("verdict", "report", "stats"):
        p = argparse.ArgumentParser(prog="review.py")
        sub = p.add_subparsers(dest="cmd", required=True)
        v = sub.add_parser("verdict")
        v.add_argument("run")
        v.add_argument("id")
        v.add_argument("verdict")
        v.add_argument("reason")
        v.add_argument("--same-as", default="")
        sub.add_parser("report").add_argument("run")
        sub.add_parser("stats")
        a = p.parse_args(argv)
        if a.cmd == "stats":
            print(stats(runs))
            return 0
        run_dir = runs / a.run
        if a.cmd == "report":
            print(report(run_dir))
            return 0
        try:
            set_verdict(run_dir, a.id, a.verdict, a.reason, a.same_as)
        except (ValueError, KeyError) as e:
            print(f"review: {e}", file=sys.stderr)
            return 1
        return 0
    p = argparse.ArgumentParser(prog="review.py", description="Outside AI reviewers on one change.")
    which = p.add_mutually_exclusive_group()
    which.add_argument("--staged", action="store_true", help="the staged change (the default)")
    which.add_argument("--base", metavar="REF", help="the branch against REF, e.g. upstream/master")
    p.add_argument("--only", nargs="+", choices=REVIEWERS, default=[])
    a = p.parse_args(argv)
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
    code, _ = run_review(Path(top.stdout.strip()), a.base, a.only, runs, os.environ)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
