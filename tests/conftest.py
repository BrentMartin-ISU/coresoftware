"""Shared fixtures: a throwaway git repository shaped like coresoftware."""

import subprocess
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
KFP = "offline/packages/KFParticle_sPHENIX"

# base version: InitRun keeps an existing ABORTRUN, which must not be reported (only added lines count)
BASE_K = """int K::Init(PHCompositeNode *topNode)
{
  return Fun4AllReturnCodes::EVENT_OK;
}

int K::InitRun(PHCompositeNode *topNode)
{
  int n = 0;
  return Fun4AllReturnCodes::ABORTRUN;
}
"""


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q", ".")
    for key, value in (("user.email", "t@t"), ("user.name", "t"), ("core.autocrlf", "false")):
        git(r, "config", key, value)
    (r / KFP).mkdir(parents=True)
    (r / "offline/packages/Other").mkdir(parents=True)
    (r / KFP / "K.cc").write_text(BASE_K, newline="\n")
    git(r, "add", "-A")
    git(r, "commit", "-qm", "base", "--no-verify")
    return r
