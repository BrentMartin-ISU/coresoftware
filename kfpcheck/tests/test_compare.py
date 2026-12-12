"""kfpcheck.compare: the completeness gate, the output guard, the comparison and coverage. Fast tests use hand-made
side folders and log texts; the slow ones compare a real 20-event output, made once for the module."""

import shutil
from pathlib import Path

import pytest

from kfpcheck import compare, config, jobs
from kfpcheck.tests.test_jobs import side as real_side  # noqa: F401  (the module-scoped fixture)

BP = Path("/home/u/kfpcheck/builds/base-ana.590-abc")
NP = Path("/home/u/kfpcheck/builds/new")


def make_side(d: Path, prefix: Path, n: int, rc: int = 0) -> Path:
    """A complete side folder (every check holds); tests then break one thing."""
    d.mkdir(parents=True, exist_ok=True)
    lines = [f"KFPCHECK_LIB {prefix}/lib/libkfparticle_sphenix.so.0.0.0"]
    lines += [f"Fun4AllServer::run - processing event {i} from run 1" for i in range(1, n + 1)]
    lines += ["Finished", f"KFPCHECK_JOB_EXIT {rc}"]
    (d / "job.log").write_text("\n".join(lines) + "\n")
    (d / "perf.txt").write_text("cpu_s=10.0\nwall_s=12\n")
    for c in ("Kpi", "pipi"):
        (d / f"{c}_reco").mkdir(exist_ok=True)
        (d / f"{c}_reco" / f"outputKFParticle_{c}_reco_00000.root").write_text("x")
    return d


def edit_log(d: Path, drop: str) -> None:
    log = d / "job.log"
    log.write_text("".join(line for line in log.read_text().splitlines(True) if not line.startswith(drop)))


# ---- the gate


def test_complete_side_passes(tmp_path):
    assert compare.side_complete("new", make_side(tmp_path / "n", NP, 5), 5, NP) == []


@pytest.mark.parametrize(
    "n, rc, drop, extra, reason",
    [
        (2, 0, None, None, "new processed 2 of 5 events"),
        (7, 0, None, None, "new processed 7 of 5 events"),
        (5, 1, None, None, "new exited 1"),
        (5, 0, "KFPCHECK_JOB_EXIT", None, "new has no recorded exit code"),
        (5, 0, "Finished", None, "new did not reach the end of the macro"),
        (5, 0, "KFPCHECK_LIB", None, "new loaded no KFParticle library, expected " + str(NP)),
        (5, 0, None, "perf", "new wrote no perf.txt"),
        (5, 0, None, "log", "new has no job.log"),
    ],
)
def test_side_gaps(tmp_path, n, rc, drop, extra, reason):
    d = make_side(tmp_path / "n", NP, n, rc)
    if drop:
        edit_log(d, drop)
    if extra == "perf":
        (d / "perf.txt").unlink()
    if extra == "log":
        (d / "job.log").unlink()
    assert reason in compare.side_complete("new", d, 5, NP)


def test_wrong_library(tmp_path):
    d = make_side(tmp_path / "n", BP, 5)
    assert compare.side_complete("new", d, 5, NP) == [
        f"new loaded {BP}/lib/libkfparticle_sphenix.so.0.0.0, expected {NP}"
    ]
    d2 = make_side(tmp_path / "n2", Path(str(NP) + "2"), 5)  # a prefix that only starts like ours
    assert compare.side_complete("new", d2, 5, NP) != []


def test_several_gaps_one_line_each(tmp_path):
    assert len(compare.side_complete("new", make_side(tmp_path / "n", BP, 2, 1), 5, NP)) == 3


def test_gate(tmp_path):
    b, n = make_side(tmp_path / "b", BP, 5), make_side(tmp_path / "n", NP, 5)
    assert compare.complete_gate(b, n, 5, BP, NP) == []
    short = make_side(tmp_path / "s", NP, 2)
    reasons = compare.complete_gate(b, short, 5, BP, NP)
    assert reasons == ["new processed 2 of 5 events"]
    swapped = compare.complete_gate(make_side(tmp_path / "x", NP, 5), make_side(tmp_path / "y", BP, 5), 5, BP, NP)
    assert any(r.startswith("base loaded") for r in swapped) and any(r.startswith("new loaded") for r in swapped)


def test_gate_leaves_missing_output_to_compare(tmp_path):
    b, n = make_side(tmp_path / "b", BP, 5), make_side(tmp_path / "n", NP, 5)
    (n / "pipi_reco" / "outputKFParticle_pipi_reco_00000.root").unlink()
    assert compare.complete_gate(b, n, 5, BP, NP) == []


@pytest.mark.parametrize("bad", [0, -1, "5"])
def test_gate_bad_count(tmp_path, bad):
    with pytest.raises(ValueError):
        compare.complete_gate(tmp_path, tmp_path, bad, BP, NP)


# ---- guard and coverage


def test_guard(tmp_path):
    a, d = make_side(tmp_path / "a", BP, 1), make_side(tmp_path / "d", BP, 1)
    gone = "pipi_reco/outputKFParticle_pipi_reco_00000.root"
    (d / gone).unlink()
    assert compare.guard_outputs(a, a) is None
    assert compare.guard_outputs(a, d) == f"{gone} missing on new"
    assert compare.guard_outputs(d, a) == f"{gone} missing on base"
    (tmp_path / "none").mkdir()
    assert compare.guard_outputs(tmp_path / "none", tmp_path / "none") == "no candidates on base in any channel"


def test_coverage(tmp_path):
    b = make_side(tmp_path / "b", BP, 1)
    assert compare.coverage(b) == "untested channels: KK, KKpi, pKpi, ppi, ee"
    for c in ("KK", "KKpi", "pKpi", "ppi", "ee"):
        (b / f"outputKFParticle_{c}_reco_00000.root").write_text("x")
    assert compare.coverage(b) == ""


# ---- the compare log

LINE = "KFPCOMPARE pairs=7 differing={d} failed={f} unpaired={u} base_entries={e}"


def log(d=0, f=0, u=0, e=100, extra=(), done=True):
    lines = list(extra) + [LINE.format(d=d, f=f, u=u, e=e)] + (["KFPPHYS_DONE"] if done else [])
    return "\n".join(lines) + "\n"


@pytest.mark.parametrize(
    "text, status, lines",
    [
        (log(), 0, []),
        (log(d=1, extra=["KFPCOMPARE_DIFF outputKFParticle_Kpi_reco_0.root"]), 1, ["outputKFParticle_Kpi_reco_0.root"]),
        (log(u=1), 1, []),
        (
            log(f=1, extra=["KFPCOMPARE_FAILED outputKFParticle_Kpi_reco_0.root"]),
            2,
            ["could not compare outputKFParticle_Kpi_reco_0.root (see the log)"],
        ),
        (log(f=2), 2, ["could not compare 2 pairs (see the log)"]),
        (log(e=0), 2, ["no candidates on base in any channel"]),
        (log(done=False), 2, ["the comparison did not finish"]),
        ("KFPCOMPARE pairs=7 differing=x\nKFPPHYS_DONE\n", 2, ["the comparison did not finish"]),
        ("KFPPHYS_DONE\n", 2, ["the comparison did not finish"]),
    ],
)
def test_parse_compare_log(text, status, lines):
    assert compare.parse_compare_log(text) == compare.Compared(status, lines)


def test_last_summary_counts():
    text = LINE.format(d=0, f=0, u=0, e=100) + "\n" + log(d=1, extra=["KFPCOMPARE_DIFF a.root"])
    assert compare.parse_compare_log(text) == compare.Compared(1, ["a.root"])


def test_failed_pairs_win_over_differences():
    text = log(d=1, f=1, extra=["KFPCOMPARE_DIFF a.root", "KFPCOMPARE_FAILED b.root"])
    assert compare.parse_compare_log(text).status == 2


# ---- slow: a real output

VARIANT = Path(__file__).parent / "macros" / "make_variant.C"


@pytest.fixture(scope="module")
def output(real_side):  # noqa: F811
    prefix, conditions, _ = real_side
    assert jobs.run_side("t-compare", prefix, 20, conditions) == 0
    base = config.WORK / "test-compare"
    if base.exists():
        jobs.remove_tree(base)
    shutil.copytree(config.SHM / "run" / "t-compare", base / "A")
    for extra in ("job.log", "perf.txt"):
        (base / "A" / extra).unlink()
    yield base
    jobs.remove_tree(base)


def variant(src: Path, dst: Path, rel: str, leaf: str, delta: str) -> None:
    shutil.copytree(src, dst)
    ref = jobs.shmdir("macros-variant")
    shutil.copy(VARIANT, ref)
    target = dst / rel
    target.unlink()
    rc = jobs.in_container(
        "variant",
        600,
        [("ro", ref), ("ro", compare.RUN_ROOT.parent), ("ro", src), ("rw", target.parent)],
        compare.RUN_ROOT,
        [config.SETUP, config.load().release, ref, "make_variant.C", src / rel, target, leaf, delta],
        log=dst.parent / "variant.log",
    )
    jobs.remove_tree(ref)
    assert rc == 0 and target.is_file(), (dst.parent / "variant.log").read_text()[-2000:]


@pytest.mark.slow
def test_compare_identical(output):
    a = output / "A"
    result = compare.compare(a, a, output / "compare.log")
    assert result.status == 0, (output / "compare.log").read_text()[-3000:]
    text = (output / "compare.log").read_text()
    assert "KFPPHYS_DONE" in text and "KFPPHYS Kpi base " in text


@pytest.mark.slow
def test_compare_variant(output):
    a = output / "A"
    kpi = next(a.rglob("outputKFParticle_Kpi_reco_*.root")).relative_to(a)
    variant(a, output / "B", str(kpi), "D0_mass", "0.001")
    result = compare.compare(a, output / "B", output / "compare.log")
    assert result.status == 1 and result.lines == [kpi.name], result


@pytest.mark.slow
def test_guard_missing_file(output):
    a = output / "A"
    d = output / "D"
    shutil.copytree(a, d)
    gone = next(d.rglob("*.root"))
    gone.unlink()
    result = compare.compare(a, d, output / "compare.log")
    assert result.status == 1 and result.lines == [f"{gone.relative_to(d)} missing on new"]
