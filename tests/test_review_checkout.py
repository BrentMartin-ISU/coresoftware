"""review/checkout.py: the clean sparse temporary checkout every reviewer's change comes from — the staged change (or
a branch against its base) and nothing else: no unstaged edits, no ignored or untracked files, no unchanged files."""

import subprocess
from pathlib import Path

import pytest

import checkout
from checkout import Busy, NothingToReview, StaleTemp, prepared
from conftest import KFP, git

K = f"{KFP}/K.cc"


def edit(repo: Path, path: str, old: str, new: str) -> None:
    p = repo / path
    p.write_text(p.read_text().replace(old, new), newline="\n")


def tmp_of(repo: Path) -> Path:
    return repo.parent / f"{repo.name}-review-tmp"


def worktrees(repo: Path) -> int:
    return git(repo, "worktree", "list").count("\n")


def test_staged_only(repo: Path):
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "add", K)
    edit(repo, K, "int n = 1;", "int n = 2;")  # unstaged
    with prepared(repo, None) as change:
        assert "+  int n = 1;" in change.diff
        assert "n = 2" not in change.diff
        uncommitted = git(change.checkout, "diff", "HEAD")
        assert "+  int n = 1;" in uncommitted and "n = 2" not in uncommitted
        assert change.files == {K: (repo / K).read_text().replace("n = 2", "n = 1")}


def test_ignored_and_untracked_absent(repo: Path):
    (repo / ".gitignore").write_text("config.local.toml\n", newline="\n")
    git(repo, "add", ".gitignore")
    git(repo, "commit", "-qm", "ignore", "--no-verify")
    (repo / "config.local.toml").write_text("PRIVATE_PATTERNS = 'x'\n")
    (repo / "log.txt").write_text("run output\n")
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "add", K)
    with prepared(repo, None) as change:
        assert not (change.checkout / "config.local.toml").exists()
        assert not (change.checkout / "log.txt").exists()


def test_sparse(repo: Path):
    (repo / "other").mkdir()
    (repo / "other/big.txt").write_text("unchanged\n", newline="\n")
    git(repo, "add", "other/big.txt")
    git(repo, "commit", "-qm", "big", "--no-verify")
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "add", K)
    with prepared(repo, None) as change:
        assert (change.checkout / K).is_file()
        assert not (change.checkout / "other/big.txt").exists()


def test_base_range(repo: Path):
    git(repo, "branch", "base")
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "commit", "-qam", "one", "--no-verify")
    edit(repo, K, "return Fun4AllReturnCodes::EVENT_OK;", "return Fun4AllReturnCodes::EVENT_OK;  // ok")
    git(repo, "commit", "-qam", "two", "--no-verify")
    with prepared(repo, "base") as change:
        assert "+  int n = 1;" in change.diff and "// ok" in change.diff
        assert git(change.checkout, "rev-parse", "HEAD") == git(repo, "rev-parse", "base")
        assert "// ok" in git(change.checkout, "diff", "HEAD")


def test_nothing_to_review(repo: Path):
    with pytest.raises(NothingToReview):
        with prepared(repo, None):
            pass
    assert not tmp_of(repo).exists()


def test_removed_on_error(repo: Path):
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "add", K)
    with pytest.raises(RuntimeError):
        with prepared(repo, None):
            raise RuntimeError("reviewer crashed")
    assert not tmp_of(repo).exists()
    assert worktrees(repo) == 1


def test_stale_registered_worktree_removed(repo: Path):
    git(repo, "worktree", "add", "--detach", str(tmp_of(repo) / "checkout"), "HEAD")
    (tmp_of(repo) / "scan").mkdir()
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "add", K)
    with prepared(repo, None) as change:
        assert "+  int n = 1;" in change.diff
    assert not tmp_of(repo).exists()
    assert worktrees(repo) == 1


def test_stale_unknown_folder_refused(repo: Path):
    tmp_of(repo).mkdir()
    (tmp_of(repo) / "mine.txt").write_text("keep me\n")
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "add", K)
    with pytest.raises(StaleTemp, match="review-tmp"):
        with prepared(repo, None):
            pass
    assert (tmp_of(repo) / "mine.txt").read_text() == "keep me\n"


def test_rename_delete_binary(repo: Path):
    for name in ("a.txt", "b.txt"):
        (repo / name).write_text(f"{name}\n" * 5, newline="\n")
    git(repo, "add", "a.txt", "b.txt")
    git(repo, "commit", "-qm", "ab", "--no-verify")
    git(repo, "mv", "a.txt", "c.txt")
    git(repo, "rm", "-q", "b.txt")
    (repo / "bin.dat").write_bytes(b"\x00\x01\x02\xff")
    git(repo, "add", "bin.dat")
    with prepared(repo, None) as change:
        assert sorted(change.files) == ["c.txt"]
        assert (change.checkout / "c.txt").is_file()
        assert not (change.checkout / "a.txt").exists() and not (change.checkout / "b.txt").exists()
        assert (change.checkout / "bin.dat").read_bytes() == b"\x00\x01\x02\xff"
        status = subprocess.run(
            ["git", "status", "--porcelain"], cwd=change.checkout, capture_output=True, text=True, check=True
        ).stdout
        assert "a.txt" in status and "b.txt" in status


def test_new_file_is_staged_in_checkout(repo: Path):
    """CodeRabbit's --uncommitted skips untracked files, so a new file must be staged in the checkout."""
    (repo / "new.py").write_text("x = 1\n", newline="\n")
    git(repo, "add", "new.py")
    with prepared(repo, None) as change:
        assert "A  new.py" in git(change.checkout, "status", "--porcelain")


def test_non_ascii_path(repo: Path):
    """git quotes non-ASCII paths unless -z: the quoted name would miss the sparse checkout and the file text."""
    (repo / "café.py").write_text("x = 1\n", encoding="utf-8", newline="\n")
    git(repo, "add", "café.py")
    with prepared(repo, None) as change:
        assert sorted(change.files) == ["café.py"]


def test_one_snapshot_of_the_index(repo: Path, monkeypatch: pytest.MonkeyPatch):
    """Staging between the diff read and the file-list read changes neither: both come from one snapshot."""
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "add", K)
    (repo / "late.py").write_text("y = 2\n", newline="\n")
    real, raced = checkout._git, []

    def racing(cwd: Path, *args: str, **kw) -> bytes:
        out = real(cwd, *args, **kw)
        if not raced and "diff" in args and "--binary" in args and "--name-only" not in args:
            raced.append(True)
            git(repo, "reset", "-q", K)
            git(repo, "add", "late.py")
        return out

    monkeypatch.setattr(checkout, "_git", racing)
    with prepared(repo, None) as change:
        assert "+  int n = 1;" in change.diff and "late.py" not in change.diff
        assert sorted(change.files) == [K]


def test_second_run_refused_while_first_runs(repo: Path):
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "add", K)
    with prepared(repo, None) as first:
        with pytest.raises(Busy, match="another review"):
            with prepared(repo, None):
                pass
        assert (first.checkout / K).is_file()  # the first run's checkout is untouched
    assert not tmp_of(repo).exists()


def test_stale_unknown_file_in_scratch_refused(repo: Path):
    (tmp_of(repo) / "scan").mkdir(parents=True)
    (tmp_of(repo) / "scan" / "notes.txt").write_text("keep me\n")
    edit(repo, K, "int n = 0;", "int n = 1;")
    git(repo, "add", K)
    with pytest.raises(StaleTemp, match="notes.txt"):
        with prepared(repo, None):
            pass
    assert (tmp_of(repo) / "scan" / "notes.txt").read_text() == "keep me\n"


def _can_symlink(tmp: Path) -> bool:
    try:
        (tmp / "probe-link").symlink_to(tmp)
    except OSError:
        return False
    return True


def test_symlink_not_read(repo: Path, tmp_path: Path):
    """A symlink in the change is not followed: the file it points to never reaches a reviewer."""
    if not _can_symlink(tmp_path):
        pytest.skip("no symlink privilege (Windows without Developer Mode): runs in the WSL suite")
    outside = tmp_path / "outside.txt"
    outside.write_text("private\n")
    (repo / "link.txt").symlink_to(outside)
    git(repo, "add", "link.txt")
    with prepared(repo, None) as change:
        assert "link.txt" not in change.files
