"""hooks/line_endings.py: CRLF rewritten to LF in staged files, except files already CR in the last commit."""

import line_endings

from conftest import git


def repo_with(tmp_path, monkeypatch, committed: dict[str, bytes]):
    git(tmp_path, "init", "-q", ".")
    for key, value in (("user.email", "t@t"), ("user.name", "t"), ("core.autocrlf", "false")):
        git(tmp_path, "config", key, value)
    for name, data in committed.items():
        (tmp_path / name).write_bytes(data)
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "base", "--allow-empty")
    monkeypatch.chdir(tmp_path)


def test_crlf_rewritten_and_commit_stopped(tmp_path, monkeypatch, capsys):
    repo_with(tmp_path, monkeypatch, {"a.py": b"x\n"})
    (tmp_path / "a.py").write_bytes(b"x\r\ny\r\n")
    (tmp_path / "new.md").write_bytes(b"n\r\n")
    assert line_endings.main(["a.py", "new.md"]) == 1
    assert (tmp_path / "a.py").read_bytes() == b"x\ny\n" and (tmp_path / "new.md").read_bytes() == b"n\n"
    assert "a.py rewritten to LF, add it again" in capsys.readouterr().out


def test_lf_files_pass(tmp_path, monkeypatch):
    repo_with(tmp_path, monkeypatch, {"a.py": b"x\n"})
    assert line_endings.main(["a.py"]) == 0


def test_file_with_cr_in_last_commit_left_alone(tmp_path, monkeypatch, capsys):
    repo_with(tmp_path, monkeypatch, {"up.cc": b"x\r\n"})
    (tmp_path / "up.cc").write_bytes(b"x\r\ny\r\n")
    assert line_endings.main(["up.cc"]) == 1
    assert (tmp_path / "up.cc").read_bytes() == b"x\r\ny\r\n"
    assert "has CR in the last commit too" in capsys.readouterr().out


def test_lone_cr_reported(tmp_path, monkeypatch, capsys):
    repo_with(tmp_path, monkeypatch, {})
    (tmp_path / "b.txt").write_bytes(b"a\rb\r\n")
    assert line_endings.main(["b.txt"]) == 1
    assert (tmp_path / "b.txt").read_bytes() == b"a\rb\n" and "lone CR" in capsys.readouterr().out
