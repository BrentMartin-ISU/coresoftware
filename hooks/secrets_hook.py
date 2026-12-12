"""pre-commit hook "secrets": detect-secrets on the staged files; refuses anything that looks like a key or password.

Known false positives (checksums, compiler flags that look random) are listed in dev-tools' .secrets.baseline, the
standard detect-secrets file, and matched by the secret's hash only, so moving the line or the file doesn't matter.
The hook only reads the list. To accept new false positives after checking them:
    python ../coresoftware-devtools/hooks/secrets_hook.py allow FILE...
Silent while finishing a merge: a merge stages all of upstream's changes, which are not this branch's to vet.
DEVTOOLS_TOOLS_DIR names another folder holding detect-secrets.exe (the tests use it).
"""

import json
import os
import subprocess
import sys
from pathlib import Path

DEVTOOLS = Path(__file__).resolve().parent.parent
DEFAULT_DIR = DEVTOOLS / ".venv" / "Scripts"
BASELINE = DEVTOOLS / ".secrets.baseline"


def allowed(baseline: Path) -> set[str]:
    """The hashes of the accepted false positives."""
    if not baseline.is_file():
        return set()
    results = json.loads(baseline.read_text(encoding="utf-8"))["results"]
    return {s["hashed_secret"] for found in results.values() for s in found}


def findings(report: dict, allowed: set[str]) -> list[str]:
    """`path:line: type` for every finding whose hash is not accepted."""
    return [
        f"{s['filename']}:{s['line_number']}: {s['type']}"
        for found in report["results"].values()
        for s in found
        if s["hashed_secret"] not in allowed
    ]


def scan(files: list[str], cwd: Path | None) -> dict:
    tool = Path(os.environ.get("DEVTOOLS_TOOLS_DIR") or DEFAULT_DIR) / "detect-secrets.exe"
    if not tool.is_file():
        raise FileNotFoundError(f"{tool} missing: pip install --require-hashes -r requirements-hooks.txt")
    p = subprocess.run([str(tool), "scan", *files], cwd=cwd, capture_output=True, text=True, check=True)
    return json.loads(p.stdout)


def main(argv: list[str], cwd: Path | None = None) -> int:
    mode = argv[0]
    files = [f for f in argv[1:] if Path(f).name != BASELINE.name]  # its hashes would be flagged
    if (
        mode == "scan"
        and subprocess.run(
            ["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], cwd=cwd, capture_output=True
        ).returncode
        == 0
    ):
        return 0
    try:
        report = scan(files, cwd) if files else {"results": {}}
    except (FileNotFoundError, subprocess.CalledProcessError, ValueError) as e:
        print(f"pre-commit: secrets: {e}", file=sys.stderr)
        return 1
    if mode == "allow":
        base = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.is_file() else dict(report, results={})
        for path, found in report["results"].items():
            base["results"].setdefault(path.replace("\\", "/"), []).extend(found)
        BASELINE.write_text(json.dumps(base, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        print(f"secrets: {sum(len(f) for f in report['results'].values())} findings added to {BASELINE.name}")
        return 0
    lines = findings(report, allowed(BASELINE))
    for line in lines:
        print(f"pre-commit: possible secret: {line}", file=sys.stderr)
    if lines:
        print(
            "pre-commit: remove it; if it is not a secret, run secrets_hook.py allow FILE (see its docstring)",
            file=sys.stderr,
        )
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
