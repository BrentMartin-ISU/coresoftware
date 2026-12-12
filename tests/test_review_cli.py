"""review/review.py: the whole run — private gate first, the reviewers, the run folder, exit codes.
The reviewers are never started: a fake runner stands in (a .cmd shim would let cmd.exe read the prompt's | and <)."""

import importlib.util
import subprocess
from pathlib import Path

import pytest

from conftest import KFP, git
from findings import load_run

FIXTURES = Path(__file__).resolve().parent / "review_fixtures"
# review/review.py by path: `import review` would find the review/ folder itself
_spec = importlib.util.spec_from_file_location("review_cli", FIXTURES.parent.parent / "review" / "review.py")
review = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(review)
ENV = {"USERPROFILE": r"C:\Users\someone.HOST", "COMPUTERNAME": "HOST-PC"}
CONFIG = {"PRIVATE_PATTERNS": ""}
K = f"{KFP}/K.cc"
OUTPUTS = {"coderabbit": (FIXTURES / "coderabbit.ndjson").read_text(encoding="utf-8")}


@pytest.fixture
def tools(tmp_path: Path, monkeypatch) -> Path:
    d = tmp_path / "tools"
    d.mkdir()
    (d / "coderabbit.exe").write_bytes(b"")  # found, never run
    monkeypatch.setenv("REVIEW_TOOLS_DIR", str(d))
    return d


def staged(repo: Path, old: str = "int n = 0;", new: str = "int n = 1;") -> None:
    p = repo / K
    p.write_text(p.read_text().replace(old, new), newline="\n")
    git(repo, "add", K)


class Fake:
    """Stands in for subprocess: records each call, prints the reviewer's fixture."""

    def __init__(self, outputs=None, timeout_for=()):
        self.outputs, self.timeout_for, self.calls = outputs or OUTPUTS, timeout_for, []

    def __call__(self, cmd, cwd, stdin, timeout):
        name = Path(cmd[0]).stem
        self.calls.append(name)
        if name in self.timeout_for:
            raise subprocess.TimeoutExpired(cmd, timeout)
        return 0, self.outputs[name]


def run(repo, tmp_path, fake, **kw):
    return review.run_review(repo, None, [], tmp_path / "runs", ENV, CONFIG, runner=fake, **kw)


def test_private_hit_stops_before_any_reviewer(repo: Path, tmp_path: Path, tools: Path):
    p = repo / K
    p.write_text(p.read_text().replace("int n = 0;", "int n = 0;\n  // C:/Users/someone.HOST/x"), newline="\n")
    git(repo, "commit", "-qam", "old private line", "--no-verify")
    staged(repo)  # the private line is now a context line of the change
    fake = Fake()
    code, run_dir = run(repo, tmp_path, fake)
    assert (code, run_dir, fake.calls) == (1, None, [])
    assert not (tmp_path / "runs").exists() or not any((tmp_path / "runs").iterdir())


def test_run_written(repo: Path, tmp_path: Path, tools: Path):
    staged(repo)
    code, run_dir = run(repo, tmp_path, Fake())
    assert code == 0
    found, statuses = load_run(run_dir)
    assert [s["status"] for s in statuses] == ["ok"]
    assert found and {f.reviewer for f in found} == {"coderabbit"}
    assert (run_dir / "coderabbit.ndjson").is_file()
    assert not (repo.parent / f"{repo.name}-review-tmp").exists()


def test_missing(repo: Path, tmp_path: Path, tools: Path):
    (tools / "coderabbit.exe").unlink()
    staged(repo)
    fake = Fake()
    code, run_dir = run(repo, tmp_path, fake)
    assert (code, fake.calls) == (0, [])
    assert [s["status"] for s in load_run(run_dir)[1]] == ["missing"]


def test_timeout(repo: Path, tmp_path: Path, tools: Path):
    staged(repo)
    code, run_dir = run(repo, tmp_path, Fake(timeout_for=("coderabbit",)))
    assert code == 0
    assert [s["status"] for s in load_run(run_dir)[1]] == ["timeout"]


def test_nothing_staged(repo: Path, tmp_path: Path, tools: Path):
    fake = Fake()
    assert run(repo, tmp_path, fake) == (1, None)
    assert fake.calls == []


def test_verdict_report_stats_commands(repo: Path, tmp_path: Path, tools: Path, capsys):
    staged(repo)
    _, run_dir = run(repo, tmp_path, Fake())
    runs = str(tmp_path / "runs")
    assert review.main(["verdict", run_dir.name, "coderabbit-1", "rejected", "already handled"], runs_root=runs) == 0
    assert review.main(["report", run_dir.name], runs_root=runs) == 0
    assert "rejected coderabbit-1" in capsys.readouterr().out
    assert review.main(["stats"], runs_root=runs) == 0
    assert "runs: 1" in capsys.readouterr().out
