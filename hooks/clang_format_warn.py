"""pre-commit hook "clang-format-warn": warns when clang-format would change a staged, changed C++ line. Never refuses.

Uses git-clang-format and clang-format pinned in .venv (20.1.8, the sPHENIX stack's LLVM), with the repo's
.clang-format. DEVTOOLS_CLANG_FORMAT_DIR names another folder holding both (the tests use it).
"""

import os
import subprocess
import sys
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parent.parent / ".venv" / "Scripts"
EXTENSIONS = "cc,cpp,cxx,C,h,hh,hpp"


def main() -> int:
    tools = Path(os.environ.get("DEVTOOLS_CLANG_FORMAT_DIR") or DEFAULT_DIR)
    git_cf, cf = tools / "git-clang-format.exe", tools / "clang-format.exe"
    if not (git_cf.is_file() and cf.is_file()):
        return 0
    # a conflicted merge commit stages all of upstream's changes: their format is not this branch's concern
    if subprocess.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], capture_output=True).returncode == 0:
        return 0
    cmd = [str(git_cf), "--binary", str(cf), "--diff", "--staged", "--extensions", EXTENSIONS]
    # the diff is UTF-8; Windows' default (cp1252) can't decode every byte, and a warn-only hook must never fail
    out = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace").stdout or ""
    if out.startswith("diff"):  # otherwise "no modified files to format" or "clang-format did not modify any files"
        print("pre-commit: WARNING clang-format would change these changed lines:", file=sys.stderr)
        print("\n".join("    " + line for line in out.splitlines()[:40]), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
