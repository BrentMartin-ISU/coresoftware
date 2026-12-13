"""End to end: real `git commit`s through pre-commit with .pre-commit-config.yaml, in a throwaway layout that has
the same shape as this machine's (coresoftware-devtools/ beside coresoftware/), so the relative hook paths are
exercised as they are in use."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import BASE_K, KFP, git

DEVTOOLS = Path(__file__).resolve().parent.parent
PRE_COMMIT = DEVTOOLS / ".venv" / "Scripts" / "pre-commit.exe"


@pytest.fixture
def layout(tmp_path: Path, monkeypatch) -> Path:
    """tmp/coresoftware-devtools (hooks + config) and tmp/coresoftware (a repo with the hooks installed)."""
    tools = tmp_path / "coresoftware-devtools"
    shutil.copytree(DEVTOOLS / "hooks", tools / "hooks", ignore=shutil.ignore_patterns("__pycache__", "tests"))
    shutil.copy(DEVTOOLS / ".pre-commit-config.yaml", tools)
    shutil.copy(DEVTOOLS / "ruff.toml", tools)
    shutil.copy(DEVTOOLS / ".secrets.baseline", tools)
    monkeypatch.setenv("DEVTOOLS_TOOLS_DIR", str(DEVTOOLS / ".venv" / "Scripts"))
    monkeypatch.setenv("PRE_COMMIT_HOME", str(tmp_path / "pre-commit-home"))
    monkeypatch.setenv("DEVTOOLS_CONFIG", str(tmp_path / "none.toml"))
    repo = tmp_path / "coresoftware"
    repo.mkdir()
    git(repo, "init", "-q", ".")
    for key, value in (("user.email", "t@t"), ("user.name", "t"), ("core.autocrlf", "false")):
        git(repo, "config", key, value)
    (repo / KFP).mkdir(parents=True)
    (repo / KFP / "K.cc").write_text(BASE_K, newline="\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "base", "--no-verify")
    subprocess.run(
        [
            str(PRE_COMMIT),
            "install",
            "-c",
            str(tools / ".pre-commit-config.yaml"),
            "-t",
            "pre-commit",
            "-t",
            "commit-msg",
        ],
        cwd=repo,
        check=True,
        capture_output=True,
    )
    return repo


def commit(repo: Path, files: dict[str, bytes], message: str = "change") -> tuple[int, str]:
    for rel, data in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_bytes(data)
        git(repo, "add", rel)
    p = subprocess.run(["git", "commit", "-qm", message], cwd=repo, capture_output=True, text=True, env=os.environ)
    return p.returncode, p.stdout + p.stderr


def test_clean_commit_passes(layout):
    assert commit(layout, {"a.txt": b"hello\n"})[0] == 0


def test_each_commit_hook_runs_once(layout):
    # without default_stages, pre-commit 4 also ran every commit hook again at the commit-msg stage
    rc, out = commit(layout, {"a.txt": b"hello\n"})
    assert rc == 0 and out.count("project rules R1-R3") == 1 and out.count("line endings") == 1


def test_crlf_fixed_then_committed(layout):
    rc, out = commit(layout, {"a.txt": b"hello\r\n"})
    assert rc != 0 and "line-endings" in out and (layout / "a.txt").read_bytes() == b"hello\n"
    git(layout, "add", "a.txt")  # added again, as LF
    assert commit(layout, {})[0] == 0


def test_missing_final_newline_refused(layout):
    rc, out = commit(layout, {"a.txt": b"hello"})
    assert rc != 0 and "final-newline" in out


def test_empty_file_passes(layout):
    assert commit(layout, {"empty.txt": b""})[0] == 0


def test_binary_with_cr_passes(layout):
    assert commit(layout, {"blob.bin": b"\x00\x01\r\n\x02"})[0] == 0


def test_r1_refused(layout):
    rc, out = commit(layout, {f"{KFP}/N.cc": b"int f()\n{\n  return Fun4AllReturnCodes::ABORTRUN;\n}\n"})
    assert rc != 0 and "R1" in out


@pytest.mark.parametrize(
    "message, refused",
    [
        ("Fix the dE/dx leak, see PR 4554", False),
        ("Fix the leak (#4554)", True),
        ("See https://github.com/sPHENIX-Collaboration/coresoftware/pull/4554", True),
        ("See https://github.com/sPHENIX-Collaboration/coresoftware/issues/12", True),
        ("Follows sPHENIX-Collaboration/coresoftware#4554", True),
        ("Follows GH-4554", True),
        ("Port the C# tool, see https://github.com/sPHENIX-Collaboration/coresoftware", False),
    ],
)
def test_commit_message_references(layout, message, refused):
    rc, out = commit(layout, {"a.txt": b"x\n"}, message)
    assert (rc != 0) == refused
    if refused:
        assert "no-pr-refs" in out


def test_pre_push_stage_e2e(layout, tmp_path, monkeypatch):
    """A real git push through pre-commit's pre-push stage; WSL replaced by a fake tidy (see test_pre_push.py)."""
    fake = tmp_path / "fake.py"
    fake.write_text(
        'import json, sys\nprint(json.dumps({"version": "", "ci_checks": ["ci-a"], "diagnostics": [{"path": '
        f'"{KFP}/K.cc", "line": 9, "col": 1, "level": "warning", "message": "m", "checks": ["ci-a"]}}]}}))\n'
    )
    monkeypatch.setenv("DEVTOOLS_TIDY_CMD", str(fake))
    subprocess.run(
        [
            str(PRE_COMMIT),
            "install",
            "-c",
            str(tmp_path / "coresoftware-devtools" / ".pre-commit-config.yaml"),
            "-t",
            "pre-push",
        ],
        cwd=layout,
        check=True,
        capture_output=True,
    )
    git(layout, "init", "-q", "--bare", str(tmp_path / "remote.git"))
    git(layout, "remote", "add", "origin", str(tmp_path / "remote.git"))
    git(layout, "update-ref", "refs/remotes/upstream/master", "HEAD")
    rows = (layout / KFP / "K.cc").read_text().splitlines(True)
    (layout / KFP / "K.cc").write_text("".join(rows[:8] + ["  int m = 1;\n"] + rows[8:]), newline="\n")
    git(layout, "commit", "-qam", "change", "--no-verify")
    p = subprocess.run(
        ["git", "push", "-q", "origin", "HEAD:refs/heads/x"], cwd=layout, capture_output=True, text=True, env=os.environ
    )
    out = p.stdout + p.stderr
    assert p.returncode != 0 and "push refused" in out
    assert out.count("clang-tidy on the lines this branch changed") == 1 and "project rules" not in out


def test_entry_paths_resolve_from_a_worktree(layout):
    git(layout, "worktree", "add", "-q", "../wt", "-b", "wt")
    wt = layout.parent / "wt"
    rc, out = commit(wt, {f"{KFP}/W.cc": b"void w()\n{\n  exit(1);\n}\n"})
    assert rc != 0 and "R3" in out


def test_ruff_refuses_unused_import(layout):
    rc, out = commit(layout, {"kfpcheck/x.py": b"import os\n"})
    assert rc != 0 and "F401" in out


def test_ruff_formats_and_stops_the_commit(layout):
    rc, _out = commit(layout, {"kfpcheck/y.py": b"x=1\n"})
    assert rc != 0 and (layout / "kfpcheck" / "y.py").read_bytes() == b"x = 1\n"


def test_ruff_leaves_coresoftware_python_alone(layout):
    assert commit(layout, {"offline/z.py": b"import os\nx=1\n"})[0] == 0


AWS_EXAMPLE = "AKIA" + "IOSFODNN7EXAMPLE"  # AWS's documented example key, split so this file is not flagged


def test_secret_refused(layout):
    rc, out = commit(layout, {"notes.txt": f"key = {AWS_EXAMPLE}\n".encode()})
    assert rc != 0 and "notes.txt:1: AWS Access Key" in out


def test_baselined_false_positive_passes(layout):
    # an upstream checksum-like string already in .secrets.baseline
    line = (DEVTOOLS / "kfpcheck" / "install.py").read_text(encoding="utf-8").splitlines()
    sha = next(x for x in line if x.startswith("APPTAINER_SHA256_PLAIN"))
    assert commit(layout, {"other/pins.py": (sha + "\n").encode()})[0] == 0
