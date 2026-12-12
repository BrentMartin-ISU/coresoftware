"""review/findings.py: the run folder, verdicts and the raised / confirmed / unique counts."""

import json
from pathlib import Path

import pytest

from findings import Finding, ReviewerResult, counts, load_run, parse_answer, report, set_verdict, stats, write_run


def finding(reviewer: str, n: int, **kw) -> Finding:
    base = dict(
        id=f"{reviewer}-{n}",
        reviewer=reviewer,
        model="m",
        file="a.py",
        line=n,
        severity="minor",
        title=f"t{n}",
        detail=f"d{n}",
    )
    return Finding(**{**base, **kw})


def results() -> list[ReviewerResult]:
    return [
        ReviewerResult(
            "coderabbit", "ok", "", "OpenAI, Anthropic", [finding("coderabbit", 1), finding("coderabbit", 2)]
        ),
        ReviewerResult("copilot", "ok", "mai-code-2-flash", "Microsoft", [finding("copilot", 1)]),
        ReviewerResult("opencode", "quota", "", "", [], note="refused: deepseek-v4.1-flash-free"),
    ]


def test_write_and_load_round_trip(tmp_path: Path):
    write_run(tmp_path, results())
    found, statuses = load_run(tmp_path)
    assert [f.id for f in found] == ["coderabbit-1", "coderabbit-2", "copilot-1"]
    assert found[0] == finding("coderabbit", 1)
    assert [s["reviewer"] for s in statuses] == ["coderabbit", "copilot", "opencode"]
    assert statuses[2]["status"] == "quota"
    assert statuses[2]["note"] == "refused: deepseek-v4.1-flash-free"


def test_set_verdict_keeps_history(tmp_path: Path):
    write_run(tmp_path, results())
    set_verdict(tmp_path, "copilot-1", "disputed", "subagent says real")
    set_verdict(tmp_path, "copilot-1", "confirmed", "Brent agrees")
    found, _ = load_run(tmp_path)
    f = next(f for f in found if f.id == "copilot-1")
    assert (f.verdict, f.reason) == ("confirmed", "Brent agrees")
    history = [json.loads(x) for x in (tmp_path / "history.jsonl").read_text(encoding="utf-8").splitlines()]
    assert history[0]["id"] == "copilot-1"
    assert (history[0]["verdict"], history[0]["reason"]) == ("disputed", "subagent says real")


def test_set_verdict_refuses_unknown(tmp_path: Path):
    write_run(tmp_path, results())
    with pytest.raises(ValueError):
        set_verdict(tmp_path, "copilot-1", "maybe", "")
    with pytest.raises(KeyError):
        set_verdict(tmp_path, "copilot-9", "confirmed", "")
    with pytest.raises(KeyError):
        set_verdict(tmp_path, "copilot-1", "confirmed", "", same_as="opencode-1")


def test_counts_unique():
    found = [
        finding("coderabbit", 1, verdict="confirmed"),
        finding("copilot", 1, verdict="confirmed", same_as="coderabbit-1"),
        finding("copilot", 2, verdict="confirmed"),
        finding("opencode", 1, verdict="rejected"),
        finding("coderabbit", 2, verdict="disputed"),
    ]
    assert counts(found) == {"coderabbit": (2, 1, 0), "copilot": (2, 2, 1), "opencode": (1, 0, 0)}


def test_report_layout(tmp_path: Path):
    write_run(tmp_path, results())
    set_verdict(tmp_path, "coderabbit-1", "confirmed", "real")
    set_verdict(tmp_path, "coderabbit-2", "rejected", "pip is pinned")
    set_verdict(tmp_path, "copilot-1", "disputed", "subagent disagrees")
    text = report(tmp_path)
    assert "t1" in text and "a.py:1" in text and "d1" in text  # confirmed, in full
    assert "rejected coderabbit-2 t2: pip is pinned" in text  # rejected, one line
    assert "d2" not in text
    assert "subagent disagrees" in text  # disputed, in full
    assert "opencode: quota (refused: deepseek-v4.1-flash-free)" in text
    assert "coderabbit" in text and "raised" in text and "unique" in text


def test_report_flags_vendor_overlap(tmp_path: Path):
    write_run(
        tmp_path,
        [
            ReviewerResult("coderabbit", "ok", "", "OpenAI, Anthropic", []),
            ReviewerResult("copilot", "ok", "gpt-6", "OpenAI", []),
        ],
    )
    assert "vendor overlap: copilot and coderabbit (OpenAI)" in report(tmp_path)


def test_stats_sums_runs(tmp_path: Path):
    for name in ("20261211-100000", "20261211-110000"):
        run = tmp_path / name
        run.mkdir()
        write_run(run, results())
        set_verdict(run, "copilot-1", "confirmed", "real")
    text = stats(tmp_path)
    assert "runs: 2" in text
    assert "copilot: ok in 2 runs, raised 2, confirmed 2, unique 2" in text
    assert "opencode: ok in 0 runs, raised 0, confirmed 0, unique 0" in text


FINDING = '{"file": "a.py", "line": 3, "severity": "major", "title": "t", "detail": "d"}'


def test_answer_findings_and_dedup():
    r = parse_answer("api", "m", "V", f"Here you go:\n{FINDING}\n{FINDING}\n", 0)
    assert (r.status, r.model, r.vendors) == ("ok", "m", "V")
    assert [(f.id, f.file, f.line, f.severity, f.title, f.detail) for f in r.findings] == [
        ("api-1", "a.py", 3, "major", "t", "d")
    ]


def test_answer_no_findings_is_ok():
    assert parse_answer("api", "m", "V", "NO_FINDINGS\n", 0) == ReviewerResult("api", "ok", "m", "V", [])


def test_answer_refusal_or_silence_is_failed():
    """A refusal or an empty answer must never read as a clean review (the first real run, 2026-12-11)."""
    for text in ("I cannot complete this review.", "", "   \n"):
        r = parse_answer("api", "m", "V", text, 0)
        assert (r.status, r.note) == ("failed", "neither NO_FINDINGS nor a finding"), text


def test_answer_nonzero_exit_is_failed():
    assert parse_answer("api", "m", "V", "NO_FINDINGS", 1).note == "exit 1"
    assert parse_answer("api", "m", "V", FINDING, 1).status == "failed"


def test_answer_malformed_finding_dropped():
    bad = '{"file": "b.py", "line": "x", "detail": null}'
    r = parse_answer("api", "m", "V", f"{bad}\n{FINDING}\n", 0)
    assert ([f.file for f in r.findings], r.note) == (["a.py"], "dropped 1 malformed finding")
    assert parse_answer("api", "m", "V", bad, 0).status == "failed"
    assert parse_answer("api", "m", "V", '{"file": "c.py", "line": true}', 0).status == "failed"  # bool isn't a line
