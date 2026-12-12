"""The run folder of one review: findings.jsonl (one finding per line), status.json (one entry per reviewer) and
history.jsonl (every verdict ever set, in order). Verdicts are set by Claude after checking each finding; the counts
are the success measure of the spec: per reviewer, findings raised, confirmed, and confirmed that no other reviewer
raised ("unique").
"""

import json
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path

VERDICTS = ("confirmed", "rejected", "disputed")


@dataclass
class Finding:
    id: str  # "<reviewer>-<n>", n from 1 per reviewer per run
    reviewer: str
    model: str
    file: str
    line: int | None
    severity: str
    title: str
    detail: str
    verdict: str = ""  # "" = not yet verified
    reason: str = ""
    same_as: str = ""  # another reviewer's finding about the same bug


@dataclass
class ReviewerResult:
    reviewer: str
    status: str  # ok | quota | failed | timeout | missing | lockdown-broken
    model: str
    vendors: str  # ", "-separated
    findings: list[Finding] = field(default_factory=list)
    note: str = ""


def _valid(d: object) -> bool:
    if not isinstance(d, dict) or not isinstance(d.get("file"), str) or not d["file"]:
        return False
    line = d.get("line")
    if line is not None and (isinstance(line, bool) or not isinstance(line, int)):
        return False
    return all(isinstance(d.get(k, ""), str) for k in ("severity", "title", "detail"))


def parse_answer(name: str, model: str, vendors: str, text: str, code: int) -> ReviewerResult:
    """A model's answer to prompt.txt: one JSON line per finding, or NO_FINDINGS. A nonzero exit, a refusal or an empty
    answer is `failed`, never an empty `ok`. Finding lines with missing or mistyped fields are dropped and counted."""
    if code != 0:
        return ReviewerResult(name, "failed", model, vendors, [], note=f"exit {code}")
    lines = [x.strip() for x in text.splitlines()]
    seen, found, dropped = set(), [], 0
    for line in lines:
        if not line.startswith("{"):
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(d, dict) or "file" not in d:
            continue
        if not _valid(d):
            dropped += 1
            continue
        key = (d["file"], d.get("line"), d.get("title", ""))
        if key in seen:
            continue
        seen.add(key)
        found.append(
            Finding(
                id=f"{name}-{len(found) + 1}",
                reviewer=name,
                model=model,
                file=d["file"],
                line=d.get("line"),
                severity=d.get("severity", ""),
                title=d.get("title", ""),
                detail=d.get("detail", ""),
            )
        )
    note = f"dropped {dropped} malformed finding{'s' if dropped != 1 else ''}" if dropped else ""
    if not found and "NO_FINDINGS" not in lines:
        return ReviewerResult(name, "failed", model, vendors, [], note=note or "neither NO_FINDINGS nor a finding")
    return ReviewerResult(name, "ok", model, vendors, found, note=note)


def _write_lines(path: Path, items: list[dict]) -> None:
    path.write_text("".join(json.dumps(i) + "\n" for i in items), encoding="utf-8", newline="\n")


def _read_lines(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def write_run(run_dir: Path, results: list[ReviewerResult]) -> None:
    _write_lines(run_dir / "findings.jsonl", [asdict(f) for r in results for f in r.findings])
    statuses = [{k: v for k, v in asdict(r).items() if k != "findings"} for r in results]
    (run_dir / "status.json").write_text(json.dumps(statuses, indent=1) + "\n", encoding="utf-8", newline="\n")


def load_run(run_dir: Path) -> tuple[list[Finding], list[dict]]:
    names = {f.name for f in fields(Finding)}
    found = [Finding(**{k: v for k, v in d.items() if k in names}) for d in _read_lines(run_dir / "findings.jsonl")]
    statuses = json.loads((run_dir / "status.json").read_text(encoding="utf-8"))
    return found, statuses


def set_verdict(run_dir: Path, finding_id: str, verdict: str, reason: str, same_as: str = "") -> None:
    if verdict not in VERDICTS:
        raise ValueError(f"verdict must be one of {', '.join(VERDICTS)}, not {verdict!r}")
    found, _ = load_run(run_dir)
    ids = {f.id for f in found}
    for name in (finding_id, same_as):
        if name and name not in ids:
            raise KeyError(f"no finding {name} in {run_dir.name}")
    for f in found:
        if f.id == finding_id:
            f.verdict, f.reason, f.same_as = verdict, reason, same_as
    _write_lines(run_dir / "findings.jsonl", [asdict(f) for f in found])
    with open(run_dir / "history.jsonl", "a", encoding="utf-8", newline="\n") as h:
        h.write(json.dumps({"id": finding_id, "verdict": verdict, "reason": reason, "same_as": same_as}) + "\n")


def _partners(f: Finding, found: list[Finding]) -> set[str]:
    """The other reviewers' findings linked to f by same_as, in either direction."""
    by_id = {g.id: g for g in found}
    linked = {f.same_as} | {g.id for g in found if g.same_as == f.id}
    return {i for i in linked if i in by_id and by_id[i].reviewer != f.reviewer}


def counts(found: list[Finding]) -> dict[str, tuple[int, int, int]]:
    out: dict[str, tuple[int, int, int]] = {}
    for f in found:
        raised, confirmed, unique = out.get(f.reviewer, (0, 0, 0))
        ok = f.verdict == "confirmed"
        out[f.reviewer] = (raised + 1, confirmed + ok, unique + (ok and not _partners(f, found)))
    return out


def _overlaps(statuses: list[dict]) -> list[str]:
    lines = []
    for i, a in enumerate(statuses):
        for b in statuses[:i]:
            shared = [v for v in a["vendors"].split(", ") if v and v in b["vendors"].split(", ")]
            if shared:
                lines.append(f"vendor overlap: {a['reviewer']} and {b['reviewer']} ({', '.join(shared)})")
    return lines


def _full(f: Finding) -> list[str]:
    where = f"{f.file}:{f.line}" if f.line is not None else f.file
    lines = [f"  {f.id} [{f.severity}] {f.title} — {where}", *(f"      {x}" for x in f.detail.splitlines())]
    if f.reason:
        lines.append(f"      verdict: {f.reason}")
    return lines


def report(run_dir: Path) -> str:
    found, statuses = load_run(run_dir)
    lines = [f"review run {run_dir.name}", "reviewers:"]
    for s in statuses:
        model = f", model {s['model']}" if s["model"] else ""
        note = f" ({s['note']})" if s["note"] else ""
        lines.append(f"  {s['reviewer']}: {s['status']}{model}{note}")
    lines += _overlaps(statuses)
    for title, verdict in (("confirmed", "confirmed"), ("disputed", "disputed"), ("not yet verified", "")):
        chosen = [f for f in found if f.verdict == verdict]
        if chosen:
            lines.append(f"{title}:")
            lines += [x for f in chosen for x in _full(f)]
    rejected = [f for f in found if f.verdict == "rejected"]
    if rejected:
        lines.append("rejected:")
        lines += [f"  rejected {f.id} {f.title}: {f.reason}" for f in rejected]
    lines.append("counts (raised / confirmed / unique):")
    numbers = counts(found)
    for s in statuses:
        raised, confirmed, unique = numbers.get(s["reviewer"], (0, 0, 0))
        lines.append(f"  {s['reviewer']}: {raised} / {confirmed} / {unique}")
    return "\n".join(lines)


def stats(runs_root: Path) -> str:
    runs = sorted(d for d in runs_root.iterdir() if (d / "status.json").is_file()) if runs_root.is_dir() else []
    totals: dict[str, list[int]] = {}  # reviewer -> [ok runs, raised, confirmed, unique]
    for run in runs:
        found, statuses = load_run(run)
        numbers = counts(found)
        for s in statuses:
            t = totals.setdefault(s["reviewer"], [0, 0, 0, 0])
            t[0] += s["status"] == "ok"
            for i, n in enumerate(numbers.get(s["reviewer"], (0, 0, 0)), start=1):
                t[i] += n
    lines = [f"runs: {len(runs)}"]
    lines += [f"{r}: ok in {t[0]} runs, raised {t[1]}, confirmed {t[2]}, unique {t[3]}" for r, t in totals.items()]
    return "\n".join(lines)
