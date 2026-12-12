"""The gate before anything leaves the machine: every byte a reviewer can receive — the whole diff (added, removed and
context lines, file paths) and every whole file sent — is scanned with the R5 patterns of hooks/rules.py (this
machine's user folder and computer name, PRIVATE_PATTERNS from config.local.toml) and with detect-secrets (the
secrets hook's scanner and its .secrets.baseline). R5 in the commit hook sees only added lines; an old private value
on an unchanged line of a changed file would still be sent, so here every line counts.
"""

import re
import sys
from collections.abc import Mapping
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))

import secrets_hook  # noqa: E402
from rules import machine_patterns  # noqa: E402


def private_patterns(env: Mapping[str, str], config: Mapping[str, str]) -> list[str]:
    patterns = machine_patterns(env)
    if config.get("PRIVATE_PATTERNS"):
        patterns.append(config["PRIVATE_PATTERNS"])
    return patterns


def private_hits(texts: Mapping[str, str], patterns: list[str]) -> list[str]:
    """`R5 <name>:<line>` for every line of every text that matches a pattern."""
    if not patterns:
        return []
    combined = re.compile("|".join(f"(?:{p})" for p in patterns))
    return [
        f"R5 {name}:{n}"
        for name, text in texts.items()
        for n, line in enumerate(text.splitlines(), start=1)
        if combined.search(line)
    ]


def secret_hits(folder: Path, names: list[str]) -> list[str]:
    """detect-secrets on these files of the folder; the baseline's accepted false positives don't count."""
    if not names:
        return []
    report = secrets_hook.scan(names, folder)
    return [
        hit.replace("\\", "/") for hit in secrets_hook.findings(report, secrets_hook.allowed(secrets_hook.BASELINE))
    ]


def check_outgoing(
    diff: str, files: Mapping[str, str], folder: Path, scratch: Path, env: Mapping[str, str], config: Mapping[str, str]
) -> list[str]:
    """Every hit in what would be sent: the diff (written to scratch/change.diff for detect-secrets) and the files,
    which are read from folder (the checkout)."""
    patterns = private_patterns(env, config)
    # apart, so a changed file named change.diff can't replace the diff in one mapping
    hits = private_hits({"change.diff": diff}, patterns) + private_hits(files, patterns)
    (scratch / "change.diff").write_text(diff, encoding="utf-8", newline="\n")
    hits += secret_hits(scratch, ["change.diff"])
    hits += secret_hits(folder, sorted(files))
    return hits
