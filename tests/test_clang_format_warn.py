"""hooks/clang_format_warn.py: warns (never refuses) when clang-format would change a staged, CHANGED line.
Uses the pinned git-clang-format and clang-format (20.1.8, the stack's LLVM) from .venv."""
import subprocess
import sys
from pathlib import Path

from conftest import HOOKS, git


def run_warn(repo: Path, env_extra: dict | None = None) -> tuple[int, str]:
    import os
    env = dict(os.environ, **(env_extra or {}))
    p = subprocess.run([sys.executable, str(HOOKS / "clang_format_warn.py")], cwd=repo, capture_output=True,
                       text=True, env=env)
    return p.returncode, p.stdout + p.stderr


def stage(repo: Path, rel: str, text: str) -> None:
    (repo / rel).write_text(text, encoding="utf-8", newline="\n")
    git(repo, "add", rel)


def with_style(repo: Path) -> Path:
    stage(repo, ".clang-format", "BasedOnStyle: LLVM\n")
    git(repo, "commit", "-qm", "style", "--no-verify")
    return repo


def test_warns_on_badly_formatted_change(repo):
    stage(with_style(repo), "F.cc", "int  f( ){return 1;}\n")
    rc, out = run_warn(repo)
    assert rc == 0 and "WARNING clang-format would change" in out and "F.cc" in out


def test_silent_when_formatted(repo):
    stage(with_style(repo), "F.cc", "int f() { return 1; }\n")
    assert run_warn(repo) == (0, "")


def test_only_changed_lines(repo):
    stage(with_style(repo), "G.cc", "int  g( ){return 1;}\n")
    git(repo, "commit", "-qm", "old badly formatted line", "--no-verify")
    stage(repo, "G.cc", "int  g( ){return 1;}\nint h() { return 2; }\n")
    assert run_warn(repo) == (0, "")


def test_non_cp1252_text_still_only_warns(repo):
    # "Ł" is C5 81 in UTF-8; 0x81 is undefined in cp1252, so decoding with the Windows default dropped stdout to None
    stage(with_style(repo), "U.cc", 'const char*  s=   "Łukasz";\n')
    rc, out = run_warn(repo)
    assert rc == 0 and "WARNING clang-format would change" in out


def test_silent_during_a_merge(repo):
    # a conflicted merge commit stages all of upstream's changes: formatting them is not this branch's concern
    stage(with_style(repo), "F.cc", "int  f( ){return 1;}\n")
    head = git(repo, "rev-parse", "HEAD").strip()
    (repo / ".git" / "MERGE_HEAD").write_text(head + "\n", newline="\n")
    assert run_warn(repo) == (0, "")


def test_silent_without_clang_format(repo, tmp_path):
    stage(with_style(repo), "F.cc", "int  f( ){return 1;}\n")
    assert run_warn(repo, {"DEVTOOLS_CLANG_FORMAT_DIR": str(tmp_path / "empty")}) == (0, "")
