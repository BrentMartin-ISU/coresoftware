# How clang-tidy runs: the push check and the VS Code task

clang-tidy is the static checker CI runs on every pull request. The pre-push check runs the same clang-tidy, with
the same flags and the same `.clang-tidy`, on your machine before the push leaves it. The VS Code task runs it on the
whole KFParticle package when you ask.

## The pieces

```
Windows (git, VS Code)                         WSL (the sPHENIX stack from CVMFS)
hooks/pre_push.py  ── wsl.exe --cd <checkout> ──> tidy/tidy.py
  which commit, which files, which lines             tidy/stack.py: source the setup script once
  decide: refuse / report / pass   <── JSON ──       tidy/compile_commands.py: write compile_commands.json
                                                     run-clang-tidy (LLVM 20, as CI)
VS Code task "clang-tidy KFP" ───────────────────> tidy/tidy.py   (text output, into the Problems panel)
```

Why two sides: git and VS Code are on Windows, and the sPHENIX stack (clang-tidy 20, ROOT and the release headers)
is in WSL. Each side does what only it can. Windows reads git, and WSL runs the compiler tools. The two talk through
one JSON object, so neither parses the other's text.

## compile_commands.json

clang-tidy needs the exact compiler command for each file: the flags, the include paths and the defines. The
standard way to hand them over is a `compile_commands.json` file, a list with one entry per source file:

```json
{"directory": "/mnt/c/.../coresoftware", "file": "offline/packages/KFParticle_sPHENIX/KFParticle_DST.cc",
 "arguments": [".../utils/bin/clang++", "-c", "...", "-Wall", "-Werror", "...", "-isystem", ".../include"]}
```

A build system normally writes it. We don't build coresoftware locally, so `tidy/compile_commands.py` writes it
with the CI job's flags:
- `-Wall -Werror -Wshadow -Wno-dangling -std=c++20 -DHomogeneousField`;
- the stack's gcc via `--gcc-toolchain`;
- the repo include folders;
- the release's headers as `-isystem`, so warnings inside them are not ours.

The file is rewritten on every run (about 10 s, mostly sourcing the setup script). It goes to
`~/kfpcheck/tidy/<checkout folder>/` in WSL, one per worktree, never into the checkout. Next to it is `fwd/`: three
forwarding headers for includes whose installed path differs from the repo path, such as
`calotrigger/TriggerAnalyzer.h`. They make those includes find the file in your checkout, which holds the change
under test, and not the release's copy.

The compiler is written as the stack's full `clang++` path: SonarQube for IDE runs it to learn its built-in defines,
and outside the stack a bare `clang++` isn't found (it skips the file: "Provided compiler is not compatible").
SonarQube (`sonarlint.pathToCompileCommands` in the WSL remote settings) and clangd (VS Code's C++ language server)
read this file, for CI-accurate squiggles.

## The push check

When you push, pre-commit runs the `tidy-changed` hook (`hooks/pre_push.py`).

1. It runs only if it can trust the working tree. The pushed commit must be HEAD, and the changed files must have
   no uncommitted edits. Otherwise it prints why and lets the push go.
2. It works out what to check: every C++ file the branch changed against `upstream/master` (from the merge-base).
   A `.cc` where lines were only deleted counts too, since a deletion can break a line that didn't change.
3. It finds the changed lines with the same diff parser as the commit rules (`hooks/rules.py`).
4. It runs `tidy/tidy.py --json` in WSL on the changed `.cc` files, with the stricter checks added.
5. It decides:
   - **refuses** on a compile error anywhere in a checked file, or a CI warning on a changed line;
   - **reports** the number of older CI warnings, which are not yours and are not refused;
   - **reports** hits of the stricter checks on changed lines (`tidy/strict-checks.txt`). They never refuse. They
     are also written to `tidy/logs/strict-last-push.log`, because VS Code shows hook output only when a push fails.

   A warning is a CI warning if any of its check names is enabled by the repo's `.clang-tidy`. That list comes from
   `clang-tidy --list-checks` in the same run.
6. If WSL, the distro or CVMFS doesn't work, it refuses and names the cause. A check that couldn't run is never
   reported as clean.

Each run prints at least one line, so you can tell it ran. Skip it once with `git push --no-verify`.

pre-commit decides whether to run it at all. It checks only the first branch of a push that updates several, and it
runs nothing when the remote already has every pushed commit (for example, an existing branch pushed under a new
name). The old bash hook looped over every branch.

The header filter is the union of the changed `.cc` files' package folders. With changes in two packages, a
warning in package B's header can come from package A's `.cc`. The old hook filtered per file, so the count of older
warnings can come out slightly higher.

## The VS Code tasks

The template is `vscode/tasks.json`. Copy it to `coresoftware/.vscode/tasks.json`; upstream's `.gitignore` already
ignores `.vscode`. Run a task with Terminal → Run Task.

| Task | What it runs |
|---|---|
| KFP check | `python3 -m kfpcheck check` in WSL, with the options you type (empty = full check) |
| KFP check, quick | the same with `--events 50 --no-scenarios` |
| KFP check, refresh conditions | the same with `--refresh` (needs the tunnel) |
| clang-tidy KFP | `tidy/tidy.py` on every KFParticle_sPHENIX `.cc`; the warnings land in the Problems panel |
| clang-analyzer sweep KFP | `tidy/sweep.py` (below); only the hits new since the baseline land in the Problems panel |
| clang-analyzer sweep package | the same on a package folder you type (`--package`) |
| sweep cases | `tidy/cases.py` (below): the rebuilt bug cases, what the sweep can and cannot see |
| dev-tools tests, fast | pytest in dev-tools without the slow WSL tests |

## The analyzer sweep

The push check and CI match patterns on single lines. `tidy/sweep.py` runs only the `clang-analyzer-*` checks, which
follow paths through a function and across calls: null dereferences, use-after-free, leaks, uninitialised reads. The
padding check (`optin.performance.Padding`, struct layout) is left out. It is slow and run by hand (the VS Code task, or
`wsl.exe -- python3 ../coresoftware-devtools/tidy/sweep.py` from the checkout root), never from a hook, and it never
refuses anything. It sweeps one package per run: KFParticle_sPHENIX by default, any other with `--package` (below).

It goes through the same pipeline as `tidy.py` (`tidy.analyze`) and compares the hits with a baseline:
`~/kfpcheck/tidy/<checkout folder>/sweep/<package, / as __>.json` in WSL, one per package and worktree. A hit's key is
its file, checks and message, without the line (a `line N` inside the message is normalised too), so a hit whose line
moved is not new; identical hits in one file are counted. Each run prints the new hits, `fixed:` and `not checked:`
lines, and `sweep: N new, M fixed, K accepted, F files failed to compile, took Ts`. K counts the baseline hits that are
still there (accepted earlier and found again), not the size of the baseline.

Under each new hit come the analyzer's path notes, indented: the steps it assumed to reach the bug (`'track'
initialized here`, `Assuming 'v5_track' is null`, ...). They are what makes a hit quick to judge. A header hit reached
through several `.cc` files is still one hit; its distinct paths are numbered (`path 1 of 2:`). The notes show in the
terminal (each `path:line:col` is a link); the Problems panel's `$gcc` matcher only reads warning and error lines, so
it shows the hit without them. `tidy.parse_paths` reads them; `tidy.py --json` is unchanged, so the push check never
sees them.

Every full run (no files named) also writes a last-run file beside the baseline (`<package>.last.json`): the
package, when the run finished, its files, not-built files, failures and time, and each hit with its line, column and
paths. A run on a few files leaves it alone,
so it always describes the whole package. The baseline itself keeps keys and counts only.

- The baseline changes only with `--accept`, which stores this run's hits. New hits keep showing until accepted or
  fixed. The first run has no baseline, so every hit is new.
- When a file fails to compile, no hit is reported `fixed`: the error may sit in a header, so which files were
  analysed is unknown. The hits gone are `not checked`, and `--accept` refuses.
- With files named (`sweep.py offline/packages/KFParticle_sPHENIX/KFParticle_DST.cc`, from the checkout root), only
  those files' hits are compared or accepted; header hits are skipped, since a header's hit can't be pinned to one
  `.cc`. A name that is not a file in the checkout stops the run (exit 2).
- A baseline that exists but can't be read stops the run (exit 2) rather than counting as "no baseline".

### Packages

`sweep.py --package offline/packages/trackreco` sweeps that folder: every `.cc` directly in it (not subfolders), with
the header filter set to the folder. Naming files without `--package` sweeps those files in their own package (all in
one folder). `sweep.py --list-packages` prints one line per package (each folder with a `Makefile.am` and a `.cc`):
`never run`, or its last run's files, failures, not-built files, hits, hits new since the baseline and when it ran.
It reads only the stored files, so it takes seconds.

A package's compile flags are the CI job's generic flags plus what its `Makefile.am` adds in `AM_CPPFLAGS` and
`AM_CXXFLAGS` (`tidy/makefile_am.py`; every such line, inside `if` blocks too). They go after the checkout's include
folders, as `$(includedir)` comes first in a real build: a package's `-I$(OFFLINE_MAIN)/include` must not hide the
checkout's headers behind the release's.

- taken: `-D...` defines, `-fopenmp` (without it `-Wall -Werror` turns each `#pragma omp` into an error), and
  `-I`/`-isystem` folders that start with a variable the stack sets (`$(OFFLINE_MAIN)`, `$(G4_MAIN)`,
  `$(XERCESCROOT)`, ...), the variable substituted;
- `` `geant4-config --cflags` `` (also piped through `sed 's/-I/-isystem/g'`), the only way Geant4 reaches the g4simulation
  packages and jetbase: becomes `-isystem $G4_MAIN/include` and `-isystem $G4_MAIN/include/Geant4`. Its `-D`
  defines are used nowhere in coresoftware and its warning flags are the CI job's business, so they are left out;
- skipped, because the generic flags already cover them: `$(includedir)`, `$(srcdir)`, `` `root-config --incdir` ``,
  and a per-target line repeating `$(AM_CPPFLAGS)`;
- anything else, per-target flags too (`libx_la_CXXFLAGS = -w`), is printed as
  `sweep: flag not understood in <package>/Makefile.am: <flag>`, never dropped silently.

g4detectors prints `flag not understood: -isystem$(XERCESROOT)/include`: the stack sets `XERCESCROOT`, not
`XERCESROOT`, so the real build gets a folder that doesn't exist there too.

A `.cc` whose name appears nowhere in the package's `Makefile.am` is **not built**: nothing compiles or ships it.
It is analysed and its hits count like any other, but it is listed (`not built: <file>`), and a compile error it
causes never makes `--accept` refuse: the not-built files run in a second run-clang-tidy call, so an error they cause
in a header (trackreco's unbuilt `PHActsGSF.cc` breaks in a trackbase header) is told apart from one in a built file. Its baseline hits, like any hit when something failed, show as `not checked`.

The KFP baseline of the KFP-only sweep (`sweep-baseline.json` and its last-run file) moves to the package layout on
the first KFP run, once, with a message; if both old and new exist, the sweep stops and names both instead.

## Rebuilt bug cases: what the sweep can and cannot see

A sweep with few hits means little until we know what it can see. `tidy/cases/` holds small files, standard library
only, each with one bug; `tidy/cases/expected.toml` says for each whether the sweep's checks flag it, and with which
check, or that it is a known blind spot (`flagged = false`, with the reason). `python3 tidy/cases.py` (from the
dev-tools root in WSL, or the VS Code task "sweep cases") runs them through the same `tidy.analyze` and `sweep.CHECKS`
and prints one line per case. A case that differs from its expectation fails either way: a blind spot that starts
being flagged after an LLVM upgrade on CVMFS shows up as a failure too, so the list below stays true.

Known blind spots, measured 2026-12-13 with the stack's LLVM 20:

| Case | What is missed | Why |
|---|---|---|
| `overflow_after_guard` | writing one past the end of an array (rebuilds EventEvaluator `:539`) | no array-bounds check is enabled |
| `clone_leak` | a clone leaked when a loop body never runs (rebuilds GlobalVertexMap `CopyTo`) | the allocation is in a virtual `CloneMe()` in another file |
| `filter_rejects_valid` | a filter rejecting valid input (rebuilds PID on intermediates) | logic: no checker knows intent |
| `streak_neighbor_wrap` | `std::vector` read one past the end (rebuilds StreakSidebandFilter `:83`) | no bounds check on vector indexing; a runtime check finds it |
| `cut_carries_over` | a value meant for one loop pass kept for the next (rebuilds PHSimpleVertexFinder's DCA cut) | logic: no checker knows intent |
| `flag_not_restored` | state left changed on an early return (rebuilds TpcClusterizer `:1615`) | logic: no checker knows intent |
| `null_return_unchecked` | a `nullptr` returned by a helper (like `findNode::getClass`) used unchecked | the analyzer's default `suppress-null-return-paths` |
| `null_after_check_cout` | a null check that prints with `std::cout` and then uses the pointer anyway | the analyzer inlines libstdc++ on that branch and loses the path; `clang --analyze` with `c++-stdlib-inlining=false` reports it, passing that through clang-tidy is still open |

Flagged as expected: `null_after_check_logged` (`core.NullDereference`), `use_after_free` (`cplusplus.NewDelete`),
`leak_on_early_return` (`cplusplus.NewDeleteLeaks`), `uninit_read` (`core.uninitialized.UndefReturn`).

To add a case: a new `.cc` in `tidy/cases/` (it must compile under the CI flags, `-Wall -Werror`), and a table of the
same name in `expected.toml`. A rebuild of a real bug says which in `rebuilds = "..."`.

## Audit and write-up

Each hit of a package's sweep gets a verdict in an audit file, `audit/<package path>.toml` in dev-tools (format:
`audit/README.md`): `real`, `false-alarm` or `unsure`, a one-line reason, who and when. Brent writes them, or Claude
drafts them with `who = "Claude (draft)"`; a draft is not a verdict until Brent puts his name on it.
`python3 ../coresoftware-devtools/tidy/audit.py --stub <package>` (VS Code: "sweep audit stubs") appends an empty
entry for every hit of the last run that has none. Nothing rewrites an entry.
`audit.py --rules [PACKAGE ...]` (every package by default) drafts the verdicts a rule can settle, for hits with no
entry yet, with `who = "rule (draft)"`: `DeadStores` and `FloatLoopCounter` hits are style (`false-alarm`, "not a
bug"); a `VirtualCall` in a constructor or destructor is a `false-alarm` when no class below overrides the method
(searched in every class declaration of the checkout, grandchildren too) and `unsure` when one does. Like Claude's
drafts, a rule draft counts as unjudged until Brent confirms it (any `who` ending in `(draft)`).

`tidy/audit.py` matches the entries against the package's last run. Each hit and entry is in exactly one state:
- **judged**: an entry with a verdict covering the hit's copies;
- **needs re-check (count N → M)**: the run has more identical copies than the verdict covers;
- **no verdict yet**: no entry, or a stub with `verdict = ""`;
- **draft**: `who = "Claude (draft)"`;
- **carried (was: ...)**: an entry whose message matches no hit, with exactly one unjudged hit in the same file and
  check (an LLVM upgrade rewording a message). Confirm it by changing the entry's `message` to the new one (`--stub` adds no entry for a carried hit);
- **matches no hit**: any other entry whose hit is gone.

A package is **done** when its last full run had no built file failing to compile, the cases passed on the same
release (`tidy/cases.py` writes its result beside its build folder), and every hit is judged, with no entry
matching no hit. `sweep.py --list-packages` ends each line with `, N without verdict, B blind spots, done` or `, not done:
<first reason>` (the blind spots stand beside every line, so 0 hits never reads as clean); a last run from before the done-check says "rerun the sweep".

`python3 ../coresoftware-devtools/tidy/writeup.py` (VS Code: "sweep write-up"; `--out PATH` to write elsewhere)
writes `docs/sweep/write-up.md` in dev-tools: the cases result, the blind-spot table, one row per package that ran
(files, built failures, not built, hits, verdict counts with drafts beside them as `0 + 2 draft`, done), how many never ran, then per package its done line and
its hits with their paths: needs a verdict, then `real`, `unsure`, then entries matching no hit. Hits in release headers go to an
`Outside coresoftware` section at the end (no verdict until the header fan-out fix); every false alarm,
drafted or confirmed, goes to a `False alarms` section after it, per package, so the package sections hold only what
needs a look (a draft there still counts as without a verdict). The home folder is written as `~`. It reads the last runs of the checkout it runs in, so regenerate it after sweeping; each
package shows its run date. An unreadable audit or cases result stops it (exit 2) with the file named.

## Adding a stricter check

Add its exact name to `tidy/strict-checks.txt`, with a comment saying why. It appears in the next push's report
only. Wildcards and `-name` lines are ignored, because they could change which checks refuse.

## Tests

`tests/test_compile_commands.py`, `tests/test_tidy.py`, `tests/test_sweep.py` and `tests/test_pre_push.py` run
anywhere. In them, WSL is replaced by a script that prints canned JSON, or the analysis by canned diagnostics.
`tests/test_cases.py` checks the judging with made-up results; `tests/test_audit.py` and `tests/test_writeup.py`
the matching, done-check and write-up. Two tests are marked slow and use the real stack:
`tests/test_tidy_wsl.py`, on a shared clone of the checkout (a few minutes; the sweep test runs the analyzer three
times on one file), and `tests/test_sweep_cases_wsl.py`, which runs every case (about a minute).

## Rollback to the bash hook

In `coresoftware`, in Git Bash:

```bash
../coresoftware-devtools/.venv/Scripts/pre-commit uninstall -t pre-push
git -C ../coresoftware-devtools checkout cd6afb125 -- hooks/pre-push tidy/run_tidy.sh config.example
printf '#!/bin/sh\nexec bash ../coresoftware-devtools/hooks/pre-push "$@"\n' > .git/hooks/pre-push
```

`run_tidy.sh` runs on its defaults (Ubuntu, ana.590) without `config.local`; copy `config.example` to it only to
change those. It writes forwarding headers to `tidy/.fwd/`, which now shows as untracked: add it back to
`.gitignore`. `cd6afb125` is the last
dev-tools commit with the bash scripts.
