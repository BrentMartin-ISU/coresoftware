"""pre-commit hooks "ruff-check" and "ruff-format": ruff, pinned in .venv, on the staged dev-tools Python files.

`ruff_hook.py check FILE...` refuses lint findings; `ruff_hook.py format FILE...` rewrites the files, and pre-commit
stops the commit because they changed (add them again). Uses dev-tools' ruff.toml. DEVTOOLS_TOOLS_DIR names another
folder holding ruff.exe (the tests use it).
"""

import os
import subprocess
import sys
from pathlib import Path

DEVTOOLS = Path(__file__).resolve().parent.parent
DEFAULT_DIR = DEVTOOLS / ".venv" / "Scripts"


def main(argv: list[str]) -> int:
    mode, files = argv[0], argv[1:]
    ruff = Path(os.environ.get("DEVTOOLS_TOOLS_DIR") or DEFAULT_DIR) / "ruff.exe"
    if not ruff.is_file():
        print(f"pre-commit: {ruff} missing: pip install --require-hashes -r requirements-hooks.txt", file=sys.stderr)
        return 1
    extra = ["--output-format", "concise"] if mode == "check" else []
    cmd = [str(ruff), mode, "--no-cache", "--force-exclude", "--config", str(DEVTOOLS / "ruff.toml"), *extra, *files]
    return subprocess.run(cmd, check=False).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
