"""The clean temporary checkout every reviewer's change comes from.

`prepared(repo, base)` makes `../<repo>-review-tmp/checkout`: a detached `git worktree` at HEAD (staged review) or at
the merge base with `base` (branch review), sparse — only the changed files are checked out — with the change applied
and staged there, uncommitted (CodeRabbit's --uncommitted skips untracked files, so new files must be staged). The
checkout holds no unstaged edits, no ignored or untracked files and no unchanged files, so a reviewer can't send what
isn't there. Everything is removed when the `with` block ends, on every path.

A leftover `-review-tmp` from a killed run is cleared only if it holds what this module makes (a registered worktree
and its own scratch folders, holding only the files review.py writes there); anything else stops the run with the
folder's path. One review per repo at a time: a lock in the repo's git folder, held for the whole run (the OS frees it
if the process dies), so a second run can't clear the first one's checkout.

The diff and the file list come from one snapshot (`git write-tree` of the index), read with `-z` so non-ASCII paths
come back unquoted. Symlinks are never read: their target could be any file on the machine.
"""

import os
import shutil
import subprocess
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

# folders review.py makes beside the checkout, and the only files it writes in each
SCRATCH = {"scan": {"change.diff"}}


@dataclass
class Change:
    diff: str  # what is reviewed: `git diff --binary --no-renames`
    files: dict[str, str]  # path -> full new text, for every changed file that still exists and is text
    tmp: Path
    checkout: Path


class NothingToReview(Exception):
    pass


class Busy(Exception):
    pass


class StaleTemp(Exception):
    pass


def _git(cwd: Path, *args: str, stdin: bytes | None = None) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, input=stdin, capture_output=True, check=True).stdout


def _registered(repo: Path, path: Path) -> bool:
    lines = _git(repo, "worktree", "list", "--porcelain").decode("utf-8", "replace").splitlines()
    return any(Path(x[len("worktree ") :]).resolve() == path.resolve() for x in lines if x.startswith("worktree "))


def _remove_worktree(repo: Path, checkout: Path) -> None:
    if _registered(repo, checkout):
        _git(repo, "worktree", "remove", "--force", str(checkout))
    _git(repo, "worktree", "prune")


def _clear_stale(repo: Path, tmp: Path) -> None:
    if not tmp.exists():
        return
    _remove_worktree(repo, tmp / "checkout")
    unknown = []
    for p in tmp.iterdir():
        if p.name not in SCRATCH or not p.is_dir() or p.is_symlink():
            unknown.append(p.name)
            continue
        allowed = SCRATCH[p.name]
        unknown += [
            f"{p.name}/{c.name}" for c in p.iterdir() if c.name not in allowed or not c.is_file() or c.is_symlink()
        ]
    if unknown:
        raise StaleTemp(f"{tmp} holds {', '.join(sorted(unknown))}, which this tool didn't make: remove it yourself")
    shutil.rmtree(tmp)


def _text_files(checkout: Path, paths: list[str]) -> dict[str, str]:
    files = {}
    for path in paths:
        f = checkout / path
        if f.is_symlink() or not f.is_file():
            continue  # a symlink (its target could be anything) or deleted by the change
        data = f.read_bytes()
        if b"\0" in data:
            continue  # binary
        try:
            files[path] = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
    return files


@contextmanager
def _locked(repo: Path) -> Iterator[None]:
    path = Path(_git(repo, "rev-parse", "--absolute-git-dir").decode().strip()) / "review-tmp.lock"
    with open(path, "a+b") as f:
        f.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Busy(f"another review of {repo} is running (lock {path}): wait for it to finish") from None
        try:
            yield
        finally:
            if os.name == "nt":
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


@contextmanager
def prepared(repo: Path, base: str | None) -> Iterator[Change]:
    repo = repo.resolve()
    with _locked(repo), _prepared(repo, base) as change:
        yield change


@contextmanager
def _prepared(repo: Path, base: str | None) -> Iterator[Change]:
    if base:
        commit = _git(repo, "merge-base", base, "HEAD").decode().strip()
        target = _git(repo, "rev-parse", "HEAD").decode().strip()
    else:
        commit = _git(repo, "rev-parse", "HEAD").decode().strip()
        target = _git(repo, "write-tree").decode().strip()  # the index, frozen: later staging can't change the run
    diff_args = ["diff", "--binary", "--no-renames", commit, target]
    raw = _git(repo, *diff_args)
    if not raw.strip():
        raise NothingToReview("nothing to review: " + ("the branch equals its base" if base else "nothing staged"))
    names = _git(repo, *diff_args, "--name-only", "-z").decode("utf-8")
    paths = [x for x in names.split("\0") if x]

    tmp = repo.parent / f"{repo.name}-review-tmp"
    _clear_stale(repo, tmp)
    tmp.mkdir()
    checkout = tmp / "checkout"
    try:
        _git(repo, "worktree", "add", "--detach", "--no-checkout", str(checkout), commit)
        _git(checkout, "sparse-checkout", "set", "--no-cone", *("/" + p for p in paths))
        _git(checkout, "checkout")
        _git(checkout, "apply", "--index", "--binary", stdin=raw)
        yield Change(raw.decode("utf-8", "replace"), _text_files(checkout, paths), tmp, checkout)
    finally:
        _remove_worktree(repo, checkout)
        shutil.rmtree(tmp, ignore_errors=True)
