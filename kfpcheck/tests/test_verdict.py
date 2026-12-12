"""kfpcheck.verdict: grading base against new, the CPU repeat, the history row and the verdict line. Every case of the
old test_perf.sh, plus the memory rule (full runs only) and the CPU repeat."""

import pytest

from kfpcheck import verdict

FULL = verdict.MEM_MIN_EVENTS
LABEL = "base a861335 vs working tree [offline]"


def perf(cpu, mem, load, kfp=None):
    p = {"cpu_s": str(cpu), "wall_s": "200", "mem_peak_bytes": str(mem), "other_load": str(load)}
    if kfp is not None:
        p["kfp_s"] = str(kfp)
    return p


def phys(side, total, window, mean, err, fit):
    return f"KFPPHYS Kpi {side} total={total} window={window} mean_mass={mean} median_massErr={err} fit_width={fit}"


SAME = [phys("base", 183, 100, "1.8650", "0.0100", "n/a"), phys("new", 183, 100, "1.8650", "0.0100", "n/a")]


def text(g: verdict.Grades) -> str:
    return "\n".join(g.flags + g.notes)


def test_read_perf(tmp_path):
    (tmp_path / "perf.txt").write_text("cpu_s=1\ncpu_s=2\nother_load=0.1\n")
    assert verdict.read_perf(tmp_path) == {"cpu_s": "2", "other_load": "0.1"}
    assert verdict.read_perf(tmp_path / "none") == {}


def test_cpu_direction_and_threshold():
    g = verdict.grade(perf(100, 10**9, 0.1), perf(115, 10**9, 0.1), SAME, FULL)
    assert g.flags == ["cpu 100 → 115 (+15.0%) degraded"] and (g.improved, g.degraded, g.unreliable) == (0, 1, False)
    assert g.cpu_flag == "cpu 100 → 115 (+15.0%) degraded"
    g = verdict.grade(perf(100, 10**9, 0.1), perf(85, 10**9, 0.1), SAME, FULL)
    assert g.flags == ["cpu 100 → 85 (-15.0%) improved"] and g.improved == 1
    g = verdict.grade(perf(100, 10**9, 0.1), perf(105, 10**9, 0.1), SAME, FULL)
    assert g.flags == [] and (g.improved, g.degraded) == (0, 0) and g.cpu_flag is None


def test_kfp_timer_wins():
    g = verdict.grade(perf(100, 10**9, 0.1, 20), perf(100, 10**9, 0.1, 25), SAME, FULL)
    assert "kfp cpu 20 → 25 (+25.0%) degraded" in g.flags


def test_memory_on_full_run():
    g = verdict.grade(perf(100, 1000000000, 0.1), perf(100, 1060000000, 0.1), SAME, FULL)
    assert "memory 1000000000 → 1060000000 (+6.0%) degraded" in g.flags


def test_memory_not_graded_under_full_run():
    g = verdict.grade(perf(100, 1000000000, 0.1), perf(100, 1500000000, 0.1), SAME, FULL - 1)
    assert not any(f.startswith("memory") for f in g.flags) and g.degraded == 0
    assert f"memory not graded under {FULL} events" in g.notes


def test_busy_machine_unreliable():
    g = verdict.grade(perf(100, 10**9, 0.1), perf(130, 10**9, 0.9), SAME, FULL)
    assert "cpu 100 → 130 (+30.0%) unreliable (machine busy)" in g.notes
    assert g.unreliable and (g.improved, g.degraded) == (0, 0) and g.cpu_flag is None


def test_busy_base_side_also_unreliable():
    g = verdict.grade(perf(100, 10**9, 0.9), perf(130, 10**9, 0.1), SAME, FULL)
    assert g.unreliable and g.cpu_flag is None


def test_exactly_at_threshold_not_flagged():
    g = verdict.grade(perf(100, 10**9, 0.1), perf(110, 10**9, 0.1), SAME, FULL)
    assert g.flags == [] and g.cpu_flag is None


def test_physics():
    lines = [phys("base", 183, 100, "1.8650", "0.0100", "0.0150"), phys("new", 190, 103, "1.8660", "0.0110", "0.0140")]
    g = verdict.grade(perf(100, 10**9, 0.1), perf(100, 10**9, 0.1), lines, FULL)
    assert "Kpi yield 100 → 103 (+3.0%) improved" in g.flags
    assert "Kpi mass error 0.0100 → 0.0110 (+10.0%) degraded" in g.flags
    assert "Kpi fit width 0.0150 → 0.0140 (-6.7%) improved" in g.flags
    assert "Kpi mean mass 1.8650 → 1.8660 (shift +0.0010)" in g.notes
    assert (g.improved, g.degraded, g.unreliable) == (2, 1, False)


def test_yield_from_zero_lost_and_unconfigured():
    lines = [
        phys("base", 0, 0, "n/a", "n/a", "n/a"),
        phys("new", 5, 4, "1.8650", "0.0100", "n/a"),
        "KFPPHYS Xi not configured",
    ]
    g = verdict.grade(perf(100, 10**9, 0.1), perf(100, 10**9, 0.1), lines, FULL)
    assert "Kpi yield 0 → 4 (new) improved" in g.flags
    assert "Xi not configured" in g.notes
    g = verdict.grade(
        perf(100, 10**9, 0.1), perf(100, 10**9, 0.1), [phys("base", 50, 40, "1.8650", "0.0100", "n/a")], FULL
    )
    assert "Kpi yield 40 → 0 (-100.0%) degraded" in g.flags


def test_summary_error_counts_degraded():
    g = verdict.grade(
        perf(100, 10**9, 0.1), perf(100, 10**9, 0.1), ["KFPPHYS Kpi new error=missing_leaf_D0_mass"], FULL
    )
    assert "Kpi new error=missing_leaf_D0_mass" in text(g) and g.degraded == 1


def test_missing_perf_reported():
    g = verdict.grade(perf(100, 10**9, 0.1), {}, SAME, FULL)
    assert "timing: no perf.txt for new" in g.notes and g.unreliable


def test_cpu_confirmed_kept():
    first = verdict.grade(perf(100, 10**9, 0.1), perf(115, 10**9, 0.1), SAME, FULL)
    again = verdict.grade(perf(100, 10**9, 0.1), perf(120, 10**9, 0.1), [], FULL)
    g = verdict.confirm_cpu(first, again)
    assert g.flags == first.flags and g.degraded == 1 and not g.dropped
    assert "cpu confirmed by the repeat: cpu 100 → 120 (+20.0%) degraded" in g.notes


@pytest.mark.parametrize(
    "repeat_new, load, shown",
    [
        (102, 0.1, "under threshold"),
        (85, 0.1, "cpu 100 → 85 (-15.0%) improved"),
        (130, 0.9, "cpu 100 → 130 (+30.0%) unreliable (machine busy)"),
    ],
)
def test_cpu_unconfirmed_dropped(repeat_new, load, shown):
    first = verdict.grade(perf(100, 10**9, 0.1), perf(115, 10**9, 0.1), SAME, FULL)
    again = verdict.grade(perf(100, 10**9, 0.1), perf(repeat_new, 10**9, load), [], FULL)
    g = verdict.confirm_cpu(first, again)
    assert g.flags == [] and g.degraded == 0 and g.dropped
    assert f"cpu change not confirmed by the repeat ({shown}), dropped: cpu 100 → 115 (+15.0%) degraded" in g.notes


def test_no_cpu_flag_no_change():
    first = verdict.grade(perf(100, 10**9, 0.1), perf(101, 10**9, 0.1), SAME, FULL)
    assert verdict.confirm_cpu(first, first) == first


def test_verdict_lines():
    g = verdict.Grades()
    assert verdict.verdict(False, g, False, LABEL) == (f"PASS {LABEL}", 0)
    assert verdict.verdict(False, verdict.Grades(unreliable=True), False, LABEL) == (
        f"PASS {LABEL} — CPU not graded (machine busy)",
        0,
    )
    assert verdict.verdict(False, g, True, LABEL) == (f"PASS {LABEL} — CPU change not confirmed by the repeat", 0)
    assert (
        verdict.verdict(False, verdict.Grades(unreliable=True), True, LABEL)[0]
        == f"PASS {LABEL} — CPU not graded (machine busy); CPU change not confirmed by the repeat"
    )
    assert verdict.verdict(False, verdict.Grades(improved=1, degraded=2), False, LABEL) == (
        f"CHANGED: 1 improved, 2 degraded — {LABEL}",
        3,
    )
    assert verdict.verdict(True, g, False, LABEL)[1] == 3
    assert (
        verdict.verdict(True, verdict.Grades(unreliable=True), False, LABEL)[0]
        == f"CHANGED: 0 improved, 0 degraded — {LABEL} — CPU not graded (machine busy)"
    )


def test_history(tmp_path):
    lines = [phys("base", 183, 100, "1.8650", "0.0100", "n/a"), phys("new", 183, 101, "1.8650", "0.0101", "n/a")]
    row = verdict.history_row(
        "20261211-120000",
        "a861335",
        "working tree (3 files changed)",
        20,
        "offline",
        perf(100, 10, 0.1, 20),
        perf(110, 11, 0.2),
        lines,
    )
    assert row == (
        "20261211-120000,a861335,working tree (3 files changed),20,offline,100,20,10,0.1,110,,11,0.2,"
        "Kpi:100:0.0100/101:0.0101"
    )
    h = tmp_path / "perf_history.csv"
    verdict.append_history(h, row)
    verdict.append_history(h, row)
    assert h.read_text().splitlines() == [verdict.HISTORY_HEADER, row, row]


def test_history_commas_in_label_replaced():
    row = verdict.history_row("t", "a", "x, y", 1, "offline", {}, {}, [])
    assert row.split(",")[2] == "x; y"
