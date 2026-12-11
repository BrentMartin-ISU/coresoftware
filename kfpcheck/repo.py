"""The two revisions a check compares: the base (the merge-base of HEAD and upstream/master, or --base) and the
new side (the working tree, or a test source folder). Read-only: git runs as Windows git.exe, so the working tree
is seen exactly as Windows sees it (line endings, config), with --no-optional-locks so a diff never writes the
index. Both exports refuse any link and strip a carriage return at every line end.
"""
import io
import re
import shutil
import subprocess
import tarfile
from pathlib import Path

from kfpcheck import config

GIT = "git.exe"
PKG_REL = "offline/packages/KFParticle_sPHENIX"
UPSTREAM_REF = "refs/remotes/upstream/master"
CR_AT_EOL = re.compile(rb"\r(?=\n|\Z)")


class RepoError(Exception):
    pass


def _where() -> str:
    """The checkout as git sees it: a Windows path for git.exe, the plain path for a Linux git (the tests)."""
    if not GIT.endswith(".exe"):
        return str(config.REPO)
    return subprocess.run(["wslpath", "-w", str(config.REPO)], capture_output=True, text=True, check=True,
                          timeout=30).stdout.strip()


def _run(args: list[str], timeout: int) -> subprocess.CompletedProcess:
    return subprocess.run([GIT, "--no-optional-locks", "-C", _where(), *args], capture_output=True, timeout=timeout)


def git(*args: str, timeout: int = 120) -> str:
    """git's output with carriage returns removed; RepoError on a non-zero exit."""
    p = _run(list(args), timeout)
    if p.returncode != 0:
        raise RepoError(f"git {' '.join(args)}: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout.decode(errors="replace").replace("\r", "")


def base_sha(override: str | None) -> str:
    """The full SHA of OVERRIDE, or of the merge-base of HEAD and upstream/master."""
    rev = override or git("merge-base", "HEAD", UPSTREAM_REF).strip()
    return git("rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}").strip()


def upstream_fresh() -> bool | None:
    """Whether the local upstream/master is GitHub's master; None when GitHub gave no answer in 20 s."""
    try:
        remote = git("ls-remote", "upstream", "refs/heads/master", timeout=20).split("\t")[0].strip()
        local = git("rev-parse", UPSTREAM_REF).strip()
    except (RepoError, subprocess.TimeoutExpired):
        return None
    return (remote == local) if remote else None


def changed_files(sha: str) -> int:
    """Files in the package that differ between SHA and the working tree: tracked changes and untracked files."""
    tracked = git("diff", "--name-only", sha, "--", PKG_REL).splitlines()
    untracked = git("ls-files", "--others", "--exclude-standard", "--", PKG_REL).splitlines()
    return len({name for name in tracked + untracked if name})


def _normalize(dest: Path) -> None:
    links = [p for p in dest.rglob("*") if p.is_symlink()]
    if links:
        raise RepoError(f"refused: a link in the package ({links[0].relative_to(dest)})")
    for p in dest.rglob("*"):
        if p.is_file():
            data = p.read_bytes()
            fixed = CR_AT_EOL.sub(b"", data)
            if fixed != data:
                p.write_bytes(fixed)


def export_base(sha: str, dest: Path) -> None:
    """The package at SHA into DEST (DEST gets the package's files directly)."""
    p = _run(["archive", "--format=tar", sha, "--", PKG_REL], timeout=300)
    if p.returncode != 0:
        raise RepoError(f"git archive {sha}: {p.stderr.decode(errors='replace').strip()}")
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tar:
        members = []
        for m in tar.getmembers():
            if m.issym() or m.islnk():
                raise RepoError(f"refused: a link in the package at {sha[:7]} ({m.name})")
            parts = m.name.split("/")[3:]
            if parts and parts != [""]:
                m.name = "/".join(parts)
                members.append(m)
        tar.extractall(dest, members=members, filter="data")
    _normalize(dest)


def export_new(dest: Path, src: Path | None = None) -> None:
    """The working tree's package (uncommitted and untracked files included), or SRC (KFPCHECK_NEW_SRC, a folder
    inside the work folder), into DEST."""
    if src is not None:
        real = Path(src).resolve()
        work = config.WORK.resolve()
        if not real.is_dir() or work not in real.parents:
            raise RepoError(f"KFPCHECK_NEW_SRC must be a folder inside {config.WORK}")
        source = real
    else:
        source = config.REPO / PKG_REL
    shutil.copytree(source, dest, symlinks=True, dirs_exist_ok=True)
    _normalize(Path(dest))
