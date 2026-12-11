"""tidy/tidy.py: clang-tidy's output read into diagnostics with repo-relative paths (the pure part)."""
from tidy import Diagnostic, parse_diagnostics

REPO = "/mnt/c/U/coresoftware"


def test_parse_warning_with_checks():
    text = f"{REPO}/offline/a/B.cc:12:3: warning: msg here [bugprone-x,cert-y]\n"
    assert parse_diagnostics(text, REPO) == [
        Diagnostic("offline/a/B.cc", 12, 3, "warning", "msg here", ("bugprone-x", "cert-y"))]


def test_paths_made_repo_relative():
    text = "C:\\Users\\u\\Coresoftware\\x\\Y.h:1:1: warning: m [c]\n"
    assert [d.path for d in parse_diagnostics(text, "c:/users/u/coresoftware")] == ["x/Y.h"]


def test_relative_path_kept():
    assert parse_diagnostics("x/Y.h:4:2: warning: m [c]\n", REPO)[0].path == "x/Y.h"


def test_error_without_checks():
    d = parse_diagnostics(f"{REPO}/K.cc:5:1: error: unknown type name 'Foo'\n", REPO)[0]
    assert (d.level, d.checks, d.message) == ("error", (), "unknown type name 'Foo'")


def test_notes_and_chatter_ignored():
    text = (f"{REPO}/K.cc:5:1: note: declared here\n"
            "12 warnings generated.\n"
            "    int x = 0;\n"
            "        ^\n"
            "Suppressed 12 warnings (12 in non-user code).\n")
    assert parse_diagnostics(text, REPO) == []


def test_header_warning_deduplicated():
    line = f"{REPO}/K.h:7:1: warning: m [c]\n"
    assert len(parse_diagnostics(line + line, REPO)) == 1
