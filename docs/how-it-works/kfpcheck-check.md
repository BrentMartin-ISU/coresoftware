# How a check runs: the stages, the gate and the verdict

`python3 -m kfpcheck check` builds KFParticle twice, at the base commit and from your working tree. It runs the same
reference job on the same DST events with each build and compares what the two wrote. It then grades the
differences in speed, memory and physics. This note follows one check from the first line to the last, and explains
the three rules that decide what its last line may say. Starting and stopping (scopes, signals, the lock) is in
[kfpcheck-lifetime.md](kfpcheck-lifetime.md).

## The stages, in order

Every stage prints one line, `stage: text`. A stage that fails prints `FAIL <stage>: <reason> (log: <path>)` and the
check stops there with exit 1. The code is `kfpcheck/check.py`, one function per stage, and the order is the
order of `check.run`.

| Stage | What it does | What it can say |
|---|---|---|
| preflight | lock, 20 GB free, DST, kappa CSV, image, a new run folder (`cli.py`) | `ok, <free> free, logs in <run>` · `FAIL preflight: another check is running` · a missing input |
| conditions | the conditions table the jobs read (`conditions.py`) | `table from N days ago` · `table refreshed through the tunnel` · `WARNING the table is N days old and the tunnel is down` · `FAIL conditions: proxy on port … is not loopback-only` |
| base | the base commit: the merge-base of HEAD and `upstream/master`, or `--base` (`repo.py`) | `<sha7> vs working tree (<n> files changed)` · `WARNING could not reach GitHub` · `FAIL base: upstream/master is stale, run git fetch upstream` |
| build base | builds the base once per release and commit, then caches it (`build.py`) | `cached` · `built <N>s` · `FAIL build base: build failed (log: …)` |
| build new | builds the working tree, every time | `ok <N>s` · `FAIL build new: build failed (log: …)` · a symlink in the package |
| run base, run new | one job per side on the DST (`jobs.run_side`) | `ok <N>s` · `timed out` · `job exited <rc>` · `loaded <lib>, expected <prefix>…` |
| complete | the completeness gate (below) | `both sides complete, N events each` · `FAIL complete: <every gap>` |
| compare | every nTuple, base against new (`compare.py`) | `identical` · `differences in Kpi, … (nTuples kept in …)` · `FAIL compare: …` |
| coverage | channels with no base nTuple, so never compared | `untested channels: KKpi, pKpi` (not graded) |
| perf | CPU, memory and physics grades, with the CPU repeat (`verdict.py`) | indented flag lines, then `<i> improved, <d> degraded[, timing unreliable]` |
| scenarios | not ported yet (plan 3c) | `not ported yet (plan 3c)` (not graded; skipped with `--no-scenarios`) |
| history | one row in `~/kfpcheck/perf_history.csv` | `kfp cpu new/base, last 5 checks: 1.02 1.00 (…)` |
| disk | free space and total time | `<free> free, took <N>s` |
| verdict | the last line | `PASS …` (exit 0) · `CHANGED: <i> improved, <d> degraded — …` (exit 3) |

A real run looks like this:

```
preflight: ok, 179.8GiB free, logs in ~/kfpcheck/runs/20261211-133304
conditions: table from 3 days ago
base: 9cbe2f5 vs working tree (2 files changed)
build base: cached
build new: ok 73s
run base: ok 82s
run new: ok 82s
complete: both sides complete, 20 events each
compare: identical
coverage: untested channels: KKpi, pKpi
  memory not graded under 989 events
perf: 0 improved, 0 degraded
scenarios: not ported yet (plan 3c)
history: kfp cpu new/base, last 5 checks: 1.02 1.00 (~/kfpcheck/perf_history.csv)
disk: 179.8GiB free, took 283s
PASS base 9cbe2f5 vs working tree (2 files changed) [offline]
```

## Where the logs go

Everything a check keeps is in its run folder, `~/kfpcheck/runs/<time>/`. The last 10 run folders are kept.

| File | From |
|---|---|
| `conditions.log` | a refresh of the table through the tunnel |
| `build-base.log`, `build-new.log` | the builds (autogen, make) |
| `job-base.log`, `job-new.log` (and `-repeat`) | the jobs' output: the macro's lines, then `KFPCHECK_JOB_EXIT <rc>` |
| `perf-<side>.txt`, `cpu_monitor-<side>.csv` | each job's CPU time and memory, and the machine load sampled every 5 s |
| `compare.log` | the comparison macro, then the physics summary (`KFPPHYS` lines) |
| `ntuples/base/`, `ntuples/new/` | the differing nTuples, when there are any |

The builds stay in `~/kfpcheck/builds/` (`base-<release>-<sha>`, and `new`). The history is
`~/kfpcheck/perf_history.csv`, and the conditions table is in `~/kfpcheck/conditions/`. The jobs' working files
live in RAM (`/run/user/<uid>/kfpcheck/`) and are removed when the check ends, however it ends.

## Good news must be earned: the gate

A check that went wrong in a way nobody noticed must never say PASS. For example, a job that stopped after 3 events
wrote fewer candidates, and a short output can look identical or better. So before anything is compared or graded,
`compare.complete_gate` checks that both sides did the same complete work:

- the job's recorded exit was 0;
- it reached the macro's `Finished` line;
- it processed exactly the number of events asked for (counted from `Fun4AllServer::run - processing event` lines;
  more is a gap too);
- it loaded its own build's library: the logged path must start with `<prefix>/lib/libkfparticle_sphenix.so`, so a
  folder that only starts like the prefix (`…/new2`) does not count;
- it wrote `perf.txt`.

Every gap is named in one `FAIL complete:` line. Two more rules sit behind the gate:

- **The comparison must finish.** Its result counts only if the physics summary, which runs last, printed
  `KFPPHYS_DONE`, and the comparison's own summary line is well formed. A pair it could not read is a failure,
  never a "difference".
- **There must be something to compare.** No candidates on base in any channel is a failure: identical empty
  outputs would otherwise pass. A channel with no base nTuple is listed under `coverage`, since nothing tested it.

Only `verdict.verdict`, called last, prints PASS. The fast test `test_no_unearned_pass` breaks one thing at a time
(no `perf.txt`, a short job, no `KFPPHYS_DONE`, no candidates, a timeout, a non-zero exit) and checks that each
gives exit 1 and no PASS line.

## Why the CPU repeat exists

CPU time is noisy, even with the other cores idle. The same build run twice can differ by more than the 10 %
threshold. So a CPU flag is not believed on one run:

- When CPU is flagged, both sides run once more (`run base (repeat)`, `run new (repeat)`, gated like the first
  runs).
- If the repeat moves the same way, the flag stands, with `cpu confirmed by the repeat: …`.
- If the repeat is under the threshold, goes the other way, or ran on a busy machine, the flag is dropped:
  `cpu change not confirmed by the repeat (…), dropped: …`. The verdict line then ends with
  `— CPU change not confirmed by the repeat`, so a PASS never hides it.

Separately, if the rest of the machine used more than 0.5 cores on average during a job (the monitor samples the
load), CPU is not graded at all. The line says `unreliable (machine busy)`, and the verdict says `— CPU not graded
(machine busy)`.

## Why memory is graded only on full runs

Peak memory is graded only when the check ran all 989 events of the DST (`MEM_MIN_EVENTS`). On shorter runs, perf
prints `memory not graded under 989 events`.

The reason is one measurement. A 50-event run showed an 8.6 % memory swing between two identical builds, past the
5 % threshold. A full run did not. Nothing between 50 and 989 events was measured, so there is no evidence that any
shorter run is steady enough to grade. A short run is still useful: it checks that the nTuples are identical, and it
grades CPU and physics.

## The verdict

```
PASS base 9cbe2f5 vs working tree (2 files changed) [offline]
CHANGED: 1 improved, 2 degraded — base 9cbe2f5 vs working tree (2 files changed) [offline]
```

PASS means the nTuples are identical and no grade moved past its threshold. CHANGED means one of them did. It is not
a failure: a change you meant to make shows up as CHANGED, and the lines above it say what moved. A difference in
the nTuples alone gives `CHANGED: 0 improved, 0 degraded`. The thresholds are in `verdict.py`:

| Quantity | Threshold |
|---|---|
| CPU (KFParticle's own timer when both sides have it) | 10 % |
| peak memory (full runs only) | 5 % |
| yield in the mass window | 2 % |
| median mass error, fit width | 2 % |
