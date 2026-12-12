"""pre-push hook "pip-audit": known vulnerabilities in dev-tools' pinned dependencies (requirements-*.txt).

Refuses the push when a pinned package has a known vulnerability. When pip-audit gets no answer (offline, the
service down) it warns and lets the push go: a missing network must not block work. DEVTOOLS_TOOLS_DIR names another
folder holding pip-audit.exe (the tests use it).
"""

import json
import os
import subprocess
import sys
from pathlib import Path

DEVTOOLS = Path(__file__).resolve().parent.parent
DEFAULT_DIR = DEVTOOLS / ".venv" / "Scripts"
REQUIREMENTS = ["requirements-hooks.txt", "requirements-wsl.txt"]


def classify(stdout: str) -> tuple[int, list[str]]:
    """pip-audit's JSON report → (exit code, lines to print)."""
    try:
        packages = json.loads(stdout)["dependencies"]
    except (ValueError, KeyError, TypeError):
        return 0, ["pip-audit: WARNING no result (offline?), dependencies not checked"]
    lines, code = [], 0
    for p in packages:
        if "skip_reason" in p:
            lines.append(f"pip-audit: WARNING {p['name']} not checked: {p['skip_reason']}")
        for v in p.get("vulns", []):
            fixed = ", ".join(v.get("fix_versions") or []) or "no fix yet"
            lines.append(f"pip-audit: {p['name']} {p['version']}: {v['id']} (fixed in {fixed})")
            code = 1
    return code, lines


def main() -> int:
    tool = Path(os.environ.get("DEVTOOLS_TOOLS_DIR") or DEFAULT_DIR) / "pip-audit.exe"
    if not tool.is_file():
        print(f"pre-push: {tool} missing: pip install --require-hashes -r requirements-hooks.txt", file=sys.stderr)
        return 1
    worst = 0
    for name in REQUIREMENTS:
        p = subprocess.run(
            [
                str(tool),
                "-r",
                str(DEVTOOLS / name),
                "--require-hashes",
                "--disable-pip",
                "-f",
                "json",
                "--progress-spinner",
                "off",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        code, lines = classify(p.stdout)
        for line in lines:
            print(f"{line} [{name}]", file=sys.stderr)
        worst = max(worst, code)
    return worst


if __name__ == "__main__":
    sys.exit(main())
