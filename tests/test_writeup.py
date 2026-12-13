"""tidy/writeup.py: the sweep write-up rendered from last runs, the cases result and the audits."""

from writeup import render

from audit import DRAFT, Entry

NULL = "clang-analyzer-core.NullDereference"
LEAK = "clang-analyzer-cplusplus.NewDeleteLeaks"
CASES_OK = {"ok": True, "release": "r", "failed": [], "finished": "2026-12-13T10:00:00+00:00"}
BLIND = [("overflow_after_guard", "no array-bounds check")]


def hit(file: str, line: int, message: str, check: str = NULL, paths=()) -> dict:
    return {"file": file, "line": line, "col": 1, "check": check, "message": message, "paths": list(paths)}


def run_with(*hits: dict) -> dict:
    return {
        "files": ["p/A.cc"],
        "not_built": [],
        "failed": [],
        "failed_built": [],
        "release": "r",
        "finished": "2026-12-13T11:00:00+00:00",
        "hits": list(hits),
    }


def entry(message: str, verdict: str, count: int = 1, who: str = "Brent", file: str = "p/A.cc") -> Entry:
    return Entry(file, NULL, message, count, verdict, f"why {message}", who, "2026-12-13")


def one(run: dict | None, entries: list[Entry]) -> str:
    return render([("p", run, entries)], CASES_OK, BLIND, "/home/u")


def test_order_real_unsure_false_alarm():
    run = run_with(hit("p/A.cc", 1, "fa"), hit("p/A.cc", 2, "re"), hit("p/A.cc", 3, "un"))
    text = one(run, [entry("fa", "false-alarm"), entry("re", "real"), entry("un", "unsure")])
    real, unsure, fa = text.index("### real"), text.index("### unsure"), text.index("### false-alarm")
    assert real < text.index("why re") < unsure < text.index("why un") < fa < text.index("why fa")


def test_needs_verdict_section():
    run = run_with(
        hit("p/A.cc", 1, "unjudged"), hit("p/A.cc", 2, "twice"), hit("p/A.cc", 3, "twice"), hit("p/B.cc", 4, "new")
    )
    run["hits"].append(hit("p/A.cc", 5, "drafted"))
    entries = [
        entry("twice", "real"),
        Entry("p/B.cc", NULL, "old", 1, "real", "r", "Brent", "d"),
        entry("drafted", "false-alarm", who=DRAFT),
    ]
    text = one(run, entries)
    section = text[text.index("### needs a verdict") :]
    for words in ("unjudged", "count 1 → 2", "carried (was: old)", f"draft by {DRAFT}: false-alarm"):
        assert words in section


def test_zero_hits_not_clean():
    text = one(run_with(), [])
    assert "1 blind spots" in text and "clean" not in text.lower()


def test_never_run_counted():
    text = render([("p", None, []), ("q", None, [])], CASES_OK, BLIND, "/home/u")
    assert "2 packages never run" in text


def test_home_folder_hidden():
    note = {"file": "/home/u/x/y.h", "line": 3, "col": 1, "message": "Assuming 'p' is null"}
    text = one(run_with(hit("p/A.cc", 1, "m", paths=[[note]])), [])
    assert "~/x/y.h:3:1: note: Assuming 'p' is null" in text and "/home/u" not in text


def test_orphans_listed():
    text = one(run_with(), [entry("gone", "real", file="p/Gone.cc")])
    assert "why gone" in text[text.index("### verdicts that match no hit") :]


def test_unreadable_run_is_a_row():
    text = one({"unreadable": "last run unreadable (x.json)"}, [])
    assert "last run unreadable (x.json)" in text


def test_cases_and_done_line():
    text = one(run_with(hit("p/A.cc", 1, "m")), [entry("m", "real")])
    assert "cases: ok on r" in text and "\ndone\n" in text
    assert "not done: 1 hits without a verdict" in one(run_with(hit("p/A.cc", 1, "m")), [])


def test_zero_hits_row_shows_blind_spots():
    # the spec: "the package line always shows the blind-spot list beside it", the summary row included
    text = render([("p", run_with(), [])], CASES_OK, BLIND, "/home/u")
    [row] = [line for line in text.splitlines() if line.startswith("| p |")]
    assert row.endswith("| done, 1 blind spots |")
