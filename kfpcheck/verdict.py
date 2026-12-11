"""Grading base against new, and the verdict: every change past its threshold is a line, improved or degraded.

Computing numbers come from each side's perf.txt, physics numbers from the KFPPHYS lines of the comparison log.
CPU time is noisy: a CPU flag stands only if a repeat of both sides agrees in direction, and when the rest of the
machine is busy CPU is not graded at all. Peak memory is graded only on full runs (MEM_MIN_EVENTS, the whole DST):
a 50-event run swung 8.6 % where a full run did not, and nothing in between was measured.
"""
from dataclasses import dataclass, field, replace
from pathlib import Path

CPU_PCT = 10
MEM_PCT = 5
YIELD_PCT = 2
MASS_PCT = 2
BUSY_CORES = 0.5
MEM_MIN_EVENTS = 989
PERF_KEYS = ("cpu_s", "kfp_s", "mem_peak_bytes", "other_load")
HISTORY_HEADER = ("time,base,new,events,mode,base_cpu_s,base_kfp_s,base_mem_peak_bytes,base_other_load,new_cpu_s,"
                  "new_kfp_s,new_mem_peak_bytes,new_other_load,channels(name:window:median_massErr base/new)")


@dataclass
class Grades:
    flags: list[str] = field(default_factory=list)   # graded lines, "<what> <base> → <new> (<pct>) improved|degraded"
    notes: list[str] = field(default_factory=list)   # shown, not graded
    improved: int = 0
    degraded: int = 0
    unreliable: bool = False                          # CPU not graded: the machine was busy, or a perf.txt missing
    cpu_flag: str | None = None                       # the graded CPU line, if any (the one the repeat checks)
    dropped: bool = False                             # a CPU flag the repeat did not confirm


def read_perf(d: Path) -> dict[str, str]:
    """The keys of D/perf.txt (the last value of each); {} when there is none."""
    try:
        text = (Path(d) / "perf.txt").read_text(errors="replace")
    except OSError:
        return {}
    return dict(line.split("=", 1) for line in text.splitlines() if "=" in line)


def _known(x: str | None) -> bool:
    return x not in (None, "", "n/a")


def _float(x: str | None) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def _count(x: str | None) -> str:
    """A number as the old harness printed a yield (awk's x + 0): 100, not 100.0."""
    v = _float(x)
    return str(int(v)) if v == int(v) else f"{v:.6g}"


class _Grader:
    def __init__(self):
        self.g = Grades()

    def grade(self, what: str, b: str, n: str, threshold: float, better: str) -> str | None:
        fb, fn = _float(b), _float(n)
        if fb == fn:
            return None
        if fb == 0:
            change = "new"
            up = fn > 0
        else:
            pct = (fn - fb) / fb * 100
            if -threshold <= pct <= threshold:
                return None
            change, up = f"{pct:+.1f}%", pct > 0
        good = up == (better == "higher")
        line = f"{what} {b} → {n} ({change}) {'improved' if good else 'degraded'}"
        self.g.flags.append(line)
        if good:
            self.g.improved += 1
        else:
            self.g.degraded += 1
        return line


def grade(base: dict, new: dict, phys: list[str], nevents: int) -> Grades:
    gr = _Grader()
    g = gr.g
    for side, p in (("base", base), ("new", new)):
        if not p:
            g.notes.append(f"timing: no perf.txt for {side}")
            g.unreliable = True
    if not g.unreliable:
        if _known(base.get("kfp_s")) and _known(new.get("kfp_s")):
            what, b, n = "kfp cpu", base["kfp_s"], new["kfp_s"]
        else:
            what, b, n = "cpu", base.get("cpu_s", ""), new.get("cpu_s", "")
        if _float(base.get("other_load")) > BUSY_CORES or _float(new.get("other_load")) > BUSY_CORES:
            g.unreliable = True
            if _float(b) > 0:
                g.notes.append(f"{what} {b} → {n} ({(_float(n) - _float(b)) / _float(b) * 100:+.1f}%) "
                               "unreliable (machine busy)")
        else:
            g.cpu_flag = gr.grade(what, b, n, CPU_PCT, "lower")
        if nevents >= MEM_MIN_EVENTS:
            gr.grade("memory", base.get("mem_peak_bytes", ""), new.get("mem_peak_bytes", ""), MEM_PCT, "lower")
        else:
            g.notes.append(f"memory not graded under {MEM_MIN_EVENTS} events")
    values: dict[tuple[str, str], dict[str, str]] = {}
    order: list[str] = []
    for line in phys:
        f = line.split()
        if len(f) < 3 or f[0] != "KFPPHYS":
            continue
        if f[2] == "not":
            g.notes.append(f"{f[1]} not configured")
        elif len(f) > 3 and f[3].startswith("error="):
            g.flags.append(f"{f[1]} {f[2]} {f[3]}")
            g.degraded += 1  # a channel that could not be summarised counts against the build
        else:
            if f[1] not in order:
                order.append(f[1])
            values[f[1], f[2]] = dict(kv.split("=", 1) for kv in f[3:] if "=" in kv)
    for ch in order:
        b, n = values.get((ch, "base"), {}), values.get((ch, "new"), {})
        gr.grade(f"{ch} yield", _count(b.get("window")), _count(n.get("window")), YIELD_PCT, "higher")
        for key, what in (("median_massErr", "mass error"), ("fit_width", "fit width")):
            if _known(b.get(key)) and _known(n.get(key)):
                gr.grade(f"{ch} {what}", b[key], n[key], MASS_PCT, "lower")
        mb, mn = b.get("mean_mass"), n.get("mean_mass")
        if _known(mb) and _known(mn) and _float(mb) != _float(mn):
            g.notes.append(f"{ch} mean mass {mb} → {mn} (shift {_float(mn) - _float(mb):+.4f})")
    return g


def _direction(line: str | None) -> str | None:
    return line.rsplit(" ", 1)[1] if line else None


def confirm_cpu(first: Grades, repeat: Grades) -> Grades:
    """FIRST with its CPU flag confirmed by REPEAT (both sides run again), or dropped when the repeat does not
    agree in direction (under the threshold, the other way, or the machine busy)."""
    if first.cpu_flag is None:
        return first
    again = repeat.cpu_flag or next((n for n in repeat.notes if n.startswith(("cpu ", "kfp cpu "))), None)
    if _direction(again) == _direction(first.cpu_flag):
        return replace(first, notes=first.notes + [f"cpu confirmed by the repeat: {again}"])
    direction = _direction(first.cpu_flag)
    return replace(first, flags=[f for f in first.flags if f != first.cpu_flag],
                   improved=first.improved - (direction == "improved"),
                   degraded=first.degraded - (direction == "degraded"),
                   notes=first.notes + [f"cpu change not confirmed by the repeat ({again or 'under threshold'}), "
                                        f"dropped: {first.cpu_flag}"],
                   cpu_flag=None, dropped=True)


def history_row(when: str, base7: str, new_label: str, events: int, mode: str, base: dict, new: dict,
                phys: list[str]) -> str:
    """One row per finished check, so drift under the thresholds shows over several runs."""
    row = [when, base7, new_label.replace(",", ";"), str(events), mode]
    row += [p.get(k, "") for p in (base, new) for k in PERF_KEYS]
    channels: dict[str, str] = {}
    for line in phys:
        f = line.split()
        if len(f) >= 7 and f[0] == "KFPPHYS" and f[2] in ("base", "new"):
            window, err = f[4].split("=", 1)[1], f[6].split("=", 1)[1]
            channels[f[1]] = channels[f[1]] + "/" if f[1] in channels else ""
            channels[f[1]] += f"{window}:{err}"
    row.append(";".join(f"{c}:{v}" for c, v in channels.items()))
    return ",".join(row)


def append_history(path: Path, row: str) -> None:
    path = Path(path)
    new_file = not path.is_file() or path.stat().st_size == 0
    with path.open("a") as f:
        if new_file:
            f.write(HISTORY_HEADER + "\n")
        f.write(row + "\n")


def verdict(changed: bool, g: Grades, dropped: bool, label: str) -> tuple[str, int]:
    """The last line of a check, and its exit code: 0 PASS, 3 CHANGED. The notes go on the line itself, since it is
    the one people read."""
    notes = (["CPU not graded (machine busy)"] if g.unreliable else []) + \
        (["CPU change not confirmed by the repeat"] if dropped else [])
    note = f" — {'; '.join(notes)}" if notes else ""
    if not changed and g.improved == 0 and g.degraded == 0:
        return f"PASS {label}{note}", 0
    return f"CHANGED: {g.improved} improved, {g.degraded} degraded — {label}{note}", 3
