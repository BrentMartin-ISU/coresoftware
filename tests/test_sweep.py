"""tidy/sweep.py: the clang-analyzer sweep's baseline (keys, counts, diff, accept, file format)."""

from collections import Counter

import pytest
import sweep
from sweep import Diff, accept, count, diff, key, load, save, summary

from tidy import Diagnostic

NULL = "clang-analyzer-core.NullDereference"


def w(path: str, line: int, msg: str, check: str = NULL) -> Diagnostic:
    return Diagnostic(path, line, 1, "warning", msg, (check,))


def test_moved_line_is_not_new():
    d = diff(count([w("K.cc", 10, "m")]), count([w("K.cc", 40, "m")]), {"K.cc"}, set())
    assert not d.new and not d.fixed


def test_line_number_in_message_normalised():
    assert key(w("K.cc", 1, "Assuming x at line 12"))[2] == "Assuming x at line N"


def test_counts_per_key():
    baseline = count([w("K.cc", 1, "m"), w("K.cc", 2, "m")])
    three = count([w("K.cc", 1, "m"), w("K.cc", 2, "m"), w("K.cc", 3, "m")])
    assert sum(diff(baseline, three, None, set()).new.values()) == 1
    assert sum(diff(baseline, count([w("K.cc", 1, "m")]), None, set()).fixed.values()) == 1


def test_only_analyzer_warnings_counted():
    error = Diagnostic("K.cc", 1, 1, "error", "boom", ())
    assert count([error, w("K.cc", 2, "m", "bugprone-x")]) == Counter()


def test_failed_file_hits_are_unchecked_not_fixed():
    baseline = count([w("K.cc", 1, "m")])
    d = diff(baseline, Counter(), {"K.cc"}, {"K.cc"})
    assert not d.fixed and d.unchecked == baseline


def test_failed_run_keeps_header_hits_unchecked():
    baseline = count([w("K.h", 1, "m")])
    d = diff(baseline, Counter(), None, {"K.cc"})
    assert not d.fixed and d.unchecked == baseline


def test_unchecked_files_ignored():
    d = diff(count([w("Other.cc", 1, "m")]), count([w("K.h", 1, "m")]), {"K.cc"}, set())
    assert not d.new and not d.fixed


def test_full_run_compares_everything():
    d = diff(count([w("Other.cc", 1, "m")]), count([w("K.h", 1, "m")]), None, set())
    assert [k[0] for k in d.new] == ["K.h"] and [k[0] for k in d.fixed] == ["Other.cc"]


def test_accept_keeps_other_files():
    baseline = count([w("K.cc", 1, "old"), w("Other.cc", 1, "m")])
    current = count([w("K.cc", 1, "new")])
    assert accept(baseline, current, {"K.cc"}) == count([w("Other.cc", 1, "m"), w("K.cc", 1, "new")])


def test_accept_full_run_is_current():
    current = count([w("K.cc", 1, "new")])
    assert accept(count([w("Other.cc", 1, "m")]), current, None) == current


def test_save_load_round_trip(tmp_path):
    hits = count([w("K.cc", 1, "m"), w("K.cc", 2, "m"), w("K.h", 1, "n", "clang-analyzer-unix.Malloc")])
    path = tmp_path / "a" / "b" / "baseline.json"
    save(path, hits)
    assert load(path) == hits
    assert b"\r" not in path.read_bytes()


def test_missing_baseline_is_none(tmp_path):
    assert load(tmp_path / "nope.json") is None


@pytest.mark.parametrize("text", ["{", "[]", '{"version": 2, "hits": []}', '{"version": 1, "hits": [{"file": 1}]}'])
def test_corrupt_baseline_is_an_error(tmp_path, text):
    path = tmp_path / "bad-baseline.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(RuntimeError, match="bad-baseline.json"):
        load(path)


def test_summary_line():
    k, k2 = key(w("K.cc", 1, "a")), key(w("K.cc", 1, "b"))
    d = Diff(Counter({k: 2}), Counter({k2: 1}), Counter())
    assert summary(d, 7, 1, 83.4) == "sweep: 2 new, 1 fixed, 7 accepted, 1 files failed to compile, took 83s"


def test_accept_refuses_with_compile_failures(tmp_path, monkeypatch, capsys):
    (tmp_path / ".clang-tidy").write_text("", encoding="utf-8")
    (tmp_path / "K.cc").write_text("", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sweep, "analyze", lambda *a: ([Diagnostic("K.cc", 1, 1, "error", "boom", ())], {}))
    baseline = tmp_path / "b.json"
    assert sweep.main(["--accept", "--baseline", str(baseline), "K.cc"]) == 2
    assert "K.cc" in capsys.readouterr().err
    assert not baseline.exists()


def test_only_the_extra_identical_hit_is_printed(tmp_path, monkeypatch, capsys):
    (tmp_path / ".clang-tidy").write_text("", encoding="utf-8")
    (tmp_path / "K.cc").write_text("", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    baseline = tmp_path / "b.json"
    save(baseline, count([w("K.cc", 1, "m"), w("K.cc", 2, "m")]))
    three = [w("K.cc", 1, "m"), w("K.cc", 5, "m"), w("K.cc", 9, "m")]
    monkeypatch.setattr(sweep, "analyze", lambda *a: (three, {}))
    assert sweep.main(["--baseline", str(baseline), "K.cc"]) == 0
    out, err = capsys.readouterr()
    assert out.splitlines() == [f"K.cc:9:1: warning: m [{NULL}]"]
    assert err.splitlines()[-1].startswith("sweep: 1 new, 0 fixed, 2 accepted, 0 files")


def test_any_failure_turns_fixed_into_unchecked():
    # an error in a header marks the header, not the .cc that includes it, so no hit may look fixed
    baseline = count([w("A.cc", 1, "m")])
    d = diff(baseline, Counter(), None, {"K.h"})
    assert not d.fixed and d.unchecked == baseline


def checkout(tmp_path, monkeypatch, seen: list) -> None:
    (tmp_path / ".clang-tidy").write_text("", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "K.cc").write_text("", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sweep, "analyze", lambda repo, files, *a: (seen.extend(files), ([], {}))[1])


def test_file_arguments_made_repo_relative(tmp_path, monkeypatch):
    seen: list = []
    checkout(tmp_path, monkeypatch, seen)
    assert sweep.main(["--baseline", str(tmp_path / "b.json"), "./sub/K.cc", str(tmp_path / "sub" / "K.cc")]) == 0
    assert seen == ["sub/K.cc", "sub/K.cc"]


def test_missing_file_argument_is_an_error(tmp_path, monkeypatch, capsys):
    seen: list = []
    checkout(tmp_path, monkeypatch, seen)
    assert sweep.main(["--baseline", str(tmp_path / "b.json"), "K.cc"]) == 2
    assert "K.cc" in capsys.readouterr().err and not seen


def test_relative_baseline_is_an_error(tmp_path, monkeypatch, capsys):
    seen: list = []
    checkout(tmp_path, monkeypatch, seen)
    assert sweep.main(["--baseline", "b.json", "sub/K.cc"]) == 2
    assert "absolute" in capsys.readouterr().err and not seen


def test_padding_check_dropped(tmp_path, monkeypatch):
    seen: list = []
    checkout(tmp_path, monkeypatch, seen)
    checks: list = []
    monkeypatch.setattr(sweep, "analyze", lambda repo, files, c, h: (checks.append(c), ([], {}))[1])
    assert sweep.main(["--baseline", str(tmp_path / "b.json"), "sub/K.cc"]) == 0
    assert checks == ["-*,clang-analyzer-*,-clang-analyzer-optin.performance.Padding"]
