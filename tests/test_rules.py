"""hooks/rules.py: R1-R3 (KFParticle return codes and exits) and R5 (private names) on the ADDED lines of the
staged diff. Cases from the old hooks/tests/test_rules.sh, plus quoted paths and deletions."""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from conftest import HOOKS, KFP, git


@pytest.fixture
def config(tmp_path: Path, monkeypatch) -> Path:
    f = tmp_path / "config.toml"
    f.write_text("PRIVATE_PATTERNS = 'secret-gw[.]example'\n")
    monkeypatch.setenv("DEVTOOLS_CONFIG", str(f))
    return f


def run_rules(repo: Path) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(HOOKS / "rules.py")], cwd=repo, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def insert_after(repo: Path, rel: str, n: int, text: str) -> None:
    """Insert TEXT as a new line after line N of REL, and stage it."""
    f = repo / rel
    lines = f.read_text().splitlines(keepends=True)
    lines.insert(n, text + "\n")
    f.write_text("".join(lines), newline="\n")
    git(repo, "add", rel)


def add_file(repo: Path, rel: str, text: str) -> None:
    f = repo / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, newline="\n")
    git(repo, "add", rel)


K = f"{KFP}/K.cc"


def test_no_hit_and_old_abortrun_not_reported(repo, config):
    insert_after(repo, K, 3, "  int ok = 1;")
    assert run_rules(repo)[0] == 0


def test_r1_abortevent(repo, config):
    insert_after(repo, K, 3, "  return Fun4AllReturnCodes::ABORTEVENT;")
    rc, out = run_rules(repo)
    assert rc == 1 and "R1" in out


def test_r1_ignores_comment(repo, config):
    insert_after(repo, K, 3, "  // never use Fun4AllReturnCodes::ABORTRUN here")
    assert run_rules(repo)[0] == 0


def test_r2_donotregister_in_init_is_fine(repo, config):
    insert_after(repo, K, 3, "  return Fun4AllReturnCodes::DONOTREGISTERSUBSYSTEM;")
    assert run_rules(repo)[0] == 0


def test_r2_donotregister_in_initrun(repo, config):
    insert_after(repo, K, 8, "  if (n) return Fun4AllReturnCodes::DONOTREGISTERSUBSYSTEM;")
    rc, out = run_rules(repo)
    assert rc == 1 and "R2" in out and "K.cc:9" in out


def test_r3_exit(repo, config):
    insert_after(repo, K, 8, "  exit(1);")
    rc, out = run_rules(repo)
    assert rc == 1 and "R3" in out


def test_r3_not_inside_a_name(repo, config):
    insert_after(repo, K, 8, "  m_exitCode = 2; bool exited = false;")
    assert run_rules(repo)[0] == 0


def test_r1_r3_apply_to_kfp_only(repo, config):
    add_file(repo, "offline/packages/Other/O.cc", "int f() { return Fun4AllReturnCodes::ABORTRUN; exit(1); }\n")
    assert run_rules(repo)[0] == 0


def test_r5_user_folder(repo, config):
    user = Path(os.environ.get("USERPROFILE") or os.environ["HOME"]).name
    add_file(repo, "offline/packages/Other/P.cc", f'const char *p = "C:/Users/{user}/dst/x.root";\n')
    rc, out = run_rules(repo)
    assert rc == 1 and "R5" in out


def test_r5_allows_cvmfs_repository_path(repo, config):
    add_file(repo, "offline/packages/Other/Q.cc", 'const char *p = "/cvmfs/sphenix.sdcc.bnl.gov/x";\n')
    assert run_rules(repo)[0] == 0


def test_r5_private_pattern(repo, config):
    add_file(repo, "notes.txt", "ssh -J secret-gw.example host\n")
    rc, out = run_rules(repo)
    assert rc == 1 and "R5" in out


def test_r5_large_commit_is_fast(repo, config):
    # a merge from master can add thousands of lines; the first bash version took over 300 s on 5,700
    user = os.environ.get("USERNAME") or os.environ.get("USER") or "nobody"
    body = "".join(f"int v{i} = {i};\n" for i in range(1, 3001)) + f'const char *p = "/home/{user}/x";\n'
    add_file(repo, f"{KFP}/Big.cc", body)
    t0 = time.monotonic()
    rc, out = run_rules(repo)
    assert rc == 1 and "Big.cc:3001" in out
    assert time.monotonic() - t0 <= 20


def test_quoted_path(repo, config):
    add_file(repo, f"{KFP}/a b.cc", "void g()\n{\n  exit(1);\n}\n")
    rc, out = run_rules(repo)
    assert rc == 1 and "R3" in out and "a b.cc:3" in out


def test_deletion_ignored(repo, config):
    git(repo, "rm", "-q", K)
    assert run_rules(repo)[0] == 0
