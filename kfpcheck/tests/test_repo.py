"""kfpcheck.repo: the two revisions. Fast tests use a throwaway git repository with the package at the same relative
path and plain `git`; the slow one reads the real checkout through git.exe (read-only)."""
import os
import subprocess

import pytest

from kfpcheck import config, repo


def sh(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    root = tmp_path / "coresoftware"
    pkg = root / repo.PKG_REL
    pkg.mkdir(parents=True)
    sh(root.parent, "init", "-q", "-b", "master", str(root))
    sh(root, "config", "user.email", "t@example.org")
    sh(root, "config", "user.name", "t")
    sh(root, "config", "core.autocrlf", "false")
    (pkg / "a.cc").write_text("int a;\n")
    (root / "outside.txt").write_text("x\n")
    sh(root, "add", ".")
    sh(root, "commit", "-q", "-m", "base")
    base = sh(root, "rev-parse", "HEAD")
    sh(root, "update-ref", "refs/remotes/upstream/master", base)
    (pkg / "b.cc").write_text("int b;\n")
    sh(root, "add", ".")
    sh(root, "commit", "-q", "-m", "mine")
    monkeypatch.setattr(config, "REPO", root)
    monkeypatch.setattr(config, "WORK", tmp_path / "work")
    monkeypatch.setattr(repo, "GIT", "git")
    return root, pkg, base


def test_base_sha_override_and_merge_base(checkout):
    root, _, base = checkout
    assert repo.base_sha(None) == base
    assert repo.base_sha(base[:7]) == base
    with pytest.raises(repo.RepoError):
        repo.base_sha("deadbee")


def test_changed_files_counts_untracked(checkout):
    _, pkg, base = checkout
    assert repo.changed_files(base) == 1            # b.cc, committed after the base
    (pkg / "c.cc").write_text("int c;\n")           # untracked
    (pkg / "a.cc").write_text("int a2;\n")          # modified, not staged
    assert repo.changed_files(base) == 3


def test_export_new_includes_untracked_and_normalizes_crlf(checkout, tmp_path):
    _, pkg, _ = checkout
    (pkg / "sub").mkdir()
    (pkg / "sub" / "d.h").write_bytes(b"int d;\r\nint e;\r")
    dest = tmp_path / "new"
    repo.export_new(dest)
    assert (dest / "b.cc").read_text() == "int b;\n"
    assert (dest / "sub" / "d.h").read_bytes() == b"int d;\nint e;"


def test_export_new_src_must_be_in_work(checkout, tmp_path):
    with pytest.raises(repo.RepoError, match="inside"):
        repo.export_new(tmp_path / "new", src=tmp_path)
    src = config.WORK / "src"
    src.mkdir(parents=True)
    (src / "x.cc").write_text("x\r\n")
    repo.export_new(tmp_path / "new", src=src)
    assert (tmp_path / "new" / "x.cc").read_text() == "x\n"


def test_export_base_strips_path_and_normalizes(checkout, tmp_path):
    root, pkg, base = checkout
    dest = tmp_path / "base"
    repo.export_base(base, dest)
    assert sorted(p.name for p in dest.iterdir()) == ["a.cc"]


def test_export_rejects_symlink(checkout, tmp_path):
    root, pkg, _ = checkout
    os.symlink("a.cc", pkg / "link.cc")
    with pytest.raises(repo.RepoError, match="link"):
        repo.export_new(tmp_path / "new")
    sh(root, "add", ".")
    sh(root, "commit", "-q", "-m", "link")
    with pytest.raises(repo.RepoError, match="link"):
        repo.export_base(sh(root, "rev-parse", "HEAD"), tmp_path / "base")


def test_upstream_fresh_unknown_without_remote(checkout):
    assert repo.upstream_fresh() is None


def test_git_error(checkout):
    with pytest.raises(repo.RepoError):
        repo.git("rev-parse", "--verify", "no-such-ref")


@pytest.mark.slow
def test_real_checkout_export(tmp_path):
    sha = repo.base_sha(None)
    assert len(sha) == 40
    dest = tmp_path / "base"
    repo.export_base(sha, dest)
    assert (dest / "autogen.sh").is_file() and (dest / "KFParticle_sPHENIX.h").is_file()
    assert not any(b"\r\n" in p.read_bytes() for p in dest.rglob("*") if p.is_file())
    assert repo.changed_files(sha) >= 0
