"""hooks/pre_push.py: clang-tidy on the lines a pushed branch changed. WSL is replaced by a fake tidy command
(DEVTOOLS_TIDY_CMD) that prints canned JSON and records its arguments, so these tests run anywhere."""

import json
from pathlib import Path

import pytest

import pre_push
from conftest import KFP, git

K = f"{KFP}/K.cc"
FAKE = """import json, os, sys
open(os.environ["FAKE_ARGV"], "w").write(json.dumps(sys.argv[1:]))
sys.stderr.write(os.environ.get("FAKE_STDERR", ""))
sys.stdout.write(open(os.environ["FAKE_OUT"]).read())
sys.exit(int(os.environ.get("FAKE_EXIT", "0")))
"""


def diag(path: str, line: int, checks=("ci-a",), level="warning") -> dict:
    return {"path": path, "line": line, "col": 3, "level": level, "message": "m", "checks": list(checks)}


@pytest.fixture
def push(repo: Path, tmp_path: Path, monkeypatch):
    """Returns run(diagnostics, **fake) -> (exit, stderr, argv of the fake or None), for the branch's HEAD."""
    (tmp_path / "fake.py").write_text(FAKE)
    monkeypatch.chdir(repo)
    monkeypatch.setenv("DEVTOOLS_TIDY_CMD", str(tmp_path / "fake.py"))
    monkeypatch.setenv("DEVTOOLS_STRICT_LOG", str(tmp_path / "strict.log"))
    monkeypatch.setenv("DEVTOOLS_CONFIG", str(tmp_path / "none.toml"))
    monkeypatch.setenv("FAKE_ARGV", str(tmp_path / "argv.json"))
    monkeypatch.setenv("FAKE_OUT", str(tmp_path / "out.json"))
    git(repo, "update-ref", "refs/remotes/upstream/master", "HEAD")

    def run(diagnostics=(), ci=("ci-a",), exit_code=0, stderr="", capsys=None):
        (tmp_path / "out.json").write_text(
            json.dumps({"version": "LLVM version 20.1.8", "ci_checks": list(ci), "diagnostics": list(diagnostics)})
        )
        monkeypatch.setenv("FAKE_EXIT", str(exit_code))
        monkeypatch.setenv("FAKE_STDERR", stderr)
        monkeypatch.setenv("PRE_COMMIT_TO_REF", git(repo, "rev-parse", "HEAD").strip())
        (tmp_path / "argv.json").unlink(missing_ok=True)
        rc = pre_push.main()
        argv = json.loads((tmp_path / "argv.json").read_text()) if (tmp_path / "argv.json").exists() else None
        return rc, argv

    return run


def commit(repo: Path, rel: str, text: str) -> None:
    (repo / rel).write_text(text, newline="\n")
    git(repo, "add", rel)
    git(repo, "commit", "-qm", "change", "--no-verify")


def add_line_9(repo: Path) -> None:
    """K.cc gains line 9 ('  int m = 1;'); every other line is unchanged."""
    rows = (repo / K).read_text().splitlines(True)
    commit(repo, K, "".join(rows[:8] + ["  int m = 1;\n"] + rows[8:]))


def test_read_strict_exact_names_only(tmp_path):
    (tmp_path / "s.txt").write_text("a-b  # c\n\n*x\n-y\nc.d\n")
    assert pre_push.read_strict(tmp_path / "s.txt") == ["a-b", "c.d"]


def test_classify_mixed_names_is_ci():
    assert pre_push.classify({"checks": ["a", "s"]}, {"a"}, {"s"}) == "ci"
    assert pre_push.classify({"checks": ["s"]}, {"a"}, {"s"}) == "strict"


def test_warning_on_changed_line_refuses(repo, push, capsys):
    add_line_9(repo)
    rc, _ = push([diag(K, 9)])
    err = capsys.readouterr().err
    assert rc == 1 and f"{K}:9" in err and err.rstrip().splitlines()[-1].startswith("pre-push: push refused")


def test_warning_on_old_line_reports_count(repo, push, capsys):
    add_line_9(repo)
    rc, _ = push([diag(K, 1)])
    assert rc == 0 and "1 older warnings" in capsys.readouterr().err


def test_compile_error_anywhere_refuses(repo, push, capsys):
    add_line_9(repo)
    rc, _ = push([diag(K, 2, checks=(), level="error")])
    assert rc == 1 and "compile errors" in capsys.readouterr().err


def test_deletion_only_file_is_checked(repo, push):
    rows = (repo / K).read_text().splitlines(True)
    commit(repo, K, "".join(rows[:7] + rows[8:]))  # drops "  int n = 0;"
    rc, argv = push([])
    assert rc == 0 and argv is not None and argv[-1] == K


def test_strict_hit_reported_and_logged(repo, push, capsys, tmp_path):
    add_line_9(repo)
    rc, _ = push([diag(K, 9, checks=("misc-const-correctness",))])
    err = capsys.readouterr().err
    assert rc == 0 and "stricter checks (report only)" in err
    assert f"{K}:9" in (tmp_path / "strict.log").read_text()


def test_only_headers_changed(repo, push, capsys):
    commit(repo, f"{KFP}/A.h", "#pragma once\n")
    rc, argv = push([])
    assert rc == 0 and argv is None and "only headers changed" in capsys.readouterr().err


def test_not_head_skips(repo, push, capsys, monkeypatch):
    add_line_9(repo)
    first = git(repo, "rev-parse", "HEAD").strip()
    commit(repo, "a.txt", "x\n")
    _rc, _argv = push([])  # sets PRE_COMMIT_TO_REF to HEAD; point it back at the older commit
    monkeypatch.setenv("PRE_COMMIT_TO_REF", first)
    capsys.readouterr()
    assert pre_push.main() == 0 and "is not HEAD" in capsys.readouterr().err


def test_dirty_changed_file_skips(repo, push, capsys):
    add_line_9(repo)
    (repo / K).write_text((repo / K).read_text() + "// edit\n", newline="\n")
    rc, argv = push([])
    assert rc == 0 and argv is None and "uncommitted edits" in capsys.readouterr().err


def test_no_upstream_skips(repo, push, capsys):
    add_line_9(repo)
    git(repo, "update-ref", "-d", "refs/remotes/upstream/master")
    rc, argv = push([])
    assert rc == 0 and argv is None and "no merge-base" in capsys.readouterr().err


def test_stale_upstream_is_refreshed(repo, push, tmp_path):
    # upstream gained a change to K.cc after the last fetch, and the branch starts from it: K.cc is not this branch's
    git(repo, "init", "-q", "--bare", str(tmp_path / "upstream.git"))
    git(repo, "remote", "add", "upstream", str(tmp_path / "upstream.git"))
    stale = git(repo, "rev-parse", "HEAD").strip()
    add_line_9(repo)
    merged = git(repo, "rev-parse", "HEAD").strip()
    git(repo, "push", "-q", "--no-verify", "upstream", "HEAD:refs/heads/master")
    git(repo, "update-ref", "refs/remotes/upstream/master", stale)
    commit(repo, f"{KFP}/Mine.cc", "int mine;\n")
    rc, argv = push([])
    assert rc == 0 and argv is not None and f"{KFP}/Mine.cc" in argv and K not in argv
    assert git(repo, "rev-parse", "refs/remotes/upstream/master").strip() == merged


def test_failed_refresh_warns_and_still_checks(repo, push, capsys, tmp_path):
    git(repo, "remote", "add", "upstream", str(tmp_path / "nowhere.git"))
    add_line_9(repo)
    rc, _ = push([diag(K, 9)])
    err = capsys.readouterr().err
    assert rc == 1 and "could not refresh upstream/master" in err and f"{K}:9" in err


def test_no_cpp_changed(repo, push, capsys):
    commit(repo, "a.txt", "x\n")
    rc, argv = push([])
    assert rc == 0 and argv is None and "no C++ files changed" in capsys.readouterr().err


def test_clean(repo, push, capsys):
    add_line_9(repo)
    rc, _ = push([])
    assert rc == 0 and "clang-tidy clean on 1 file(s)" in capsys.readouterr().err


def test_wsl_failure_refuses(repo, push, capsys):
    add_line_9(repo)
    rc, _ = push([], exit_code=2, stderr="tidy: /cvmfs/x not readable (is CVMFS mounted in WSL?)\n")
    err = capsys.readouterr().err
    assert rc == 1 and "could not run in WSL" in err and "CVMFS" in err


def test_wsl_error_on_stdout_is_named(repo, push, capsys, monkeypatch, tmp_path):
    # wsl.exe -d <missing distro>: exit 4294967295, its message on stdout in UTF-16, stderr empty
    (tmp_path / "fake.py").write_text(
        'import sys\nsys.stdout.buffer.write("There is no distribution with the '
        'supplied name.\\r\\n".encode("utf-16-le"))\nsys.exit(-1)\n'
    )
    add_line_9(repo)
    rc, _ = push([])
    err = capsys.readouterr().err
    assert rc == 1 and "There is no distribution" in err


def test_empty_ci_list_drops_strict_only_hits(repo, push, capsys):
    # without the repo's list nothing can be told apart; report-only checks must still never refuse (as before)
    add_line_9(repo)
    rc, _ = push([diag(K, 9, checks=("misc-const-correctness",))], ci=())
    assert rc == 0
