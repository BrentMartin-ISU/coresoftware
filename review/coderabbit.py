"""CodeRabbit CLI: `coderabbit review --uncommitted --fresh --agent`, run in the clean checkout (it reads git itself).
--fresh: no reuse of its local checkpoint, which would review only what changed since its last review. --agent:
NDJSON, one object per line — `finding`, `unverified_finding`, `complete`; other lines (tips, heartbeats) are skipped.
Free tier: 3 reviews per rolling hour. Its model isn't reported; the vendors are a constant (read 2026-12-11).
"""

import json
import re
from pathlib import Path

from findings import Finding, ReviewerResult

NAME = "coderabbit"
VENDORS = "OpenAI, Anthropic"  # CodeRabbit's docs, read 2026-12-11
BOLD = re.compile(r"^\*\*(.+?)\*\*$", re.M)


def command(exe: Path) -> list[str]:
    return [str(exe), "review", "--uncommitted", "--fresh", "--agent"]


def _title(d: dict) -> str:
    if d.get("title"):
        return d["title"]
    heads = [h for h in BOLD.findall(d.get("comment", "")) if h != "Unverified finding"]
    return heads[0] if heads else next(iter(d.get("comment", "").splitlines()), "")


def parse(stdout: str) -> ReviewerResult:
    found, complete, errors = [], None, []
    for line in stdout.splitlines():
        if not line.startswith("{"):
            continue
        d = json.loads(line)
        kind = d.get("type")
        if kind in ("finding", "unverified_finding"):
            found.append(
                Finding(
                    id=f"{NAME}-{len(found) + 1}",
                    reviewer=NAME,
                    model="",
                    file=d.get("fileName", ""),
                    line=d.get("startLine"),
                    severity=d.get("severity", "") if kind == "finding" else "unverified",
                    title=_title(d),
                    detail=d.get("comment", ""),
                )
            )
        elif kind == "complete":
            complete = d
        elif kind == "error" or d.get("status") == "error":
            errors.append(d.get("message", ""))
    if complete is None:
        text = "; ".join(errors)
        status = "quota" if re.search(r"limit", text, re.I) else "failed"
        return ReviewerResult(NAME, status, "", VENDORS, [], note=text or "no complete line in the output")
    return ReviewerResult(NAME, "ok", "", VENDORS, found)
