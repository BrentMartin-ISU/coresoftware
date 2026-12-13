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
| dev-tools tests, fast | pytest in dev-tools without the slow WSL tests |

## The analyzer sweep

The push check and CI match patterns on single lines. `tidy/sweep.py` runs only the `clang-analyzer-*` checks, which
follow paths through a function and across calls: null dereferences, use-after-free, leaks, uninitialised reads. The
padding check (`optin.performance.Padding`, struct layout) is left out. It is slow and run by hand (the VS Code task, or
`wsl.exe -- python3 ../coresoftware-devtools/tidy/sweep.py` from the checkout root), never from a hook, and it never
refuses anything. It covers KFParticle_sPHENIX only, by decision (2026-12-13): other packages need their own flags from
their `Makefile.am`, which is a separate step once KFP shows whether the hits are worth the review time.

It goes through the same pipeline as `tidy.py` (`tidy.analyze`) and compares the hits with a baseline:
`~/kfpcheck/tidy/<checkout folder>/sweep-baseline.json` in WSL, one per worktree. A hit's key is its file, checks
and message, without the line (a `line N` inside the message is normalised too), so a hit whose line moved is not
new; identical hits in one file are counted. Each run prints the new hits, `fixed:` and `not checked:` lines, and
`sweep: N new, M fixed, K accepted, F files failed to compile, took Ts`.

- The baseline changes only with `--accept`, which stores this run's hits. New hits keep showing until accepted or
  fixed. The first run has no baseline, so every hit is new.
- When a file fails to compile, no hit is reported `fixed`: the error may sit in a header, so which files were
  analysed is unknown. The hits gone are `not checked`, and `--accept` refuses.
- With files named (`sweep.py offline/packages/KFParticle_sPHENIX/KFParticle_DST.cc`, from the checkout root), only
  those files' hits are compared or accepted; header hits are skipped, since a header's hit can't be pinned to one
  `.cc`. A name that is not a file in the checkout stops the run (exit 2).
- A baseline that exists but can't be read stops the run (exit 2) rather than counting as "no baseline".

## Adding a stricter check

Add its exact name to `tidy/strict-checks.txt`, with a comment saying why. It appears in the next push's report
only. Wildcards and `-name` lines are ignored, because they could change which checks refuse.

## Tests

`tests/test_compile_commands.py`, `tests/test_tidy.py`, `tests/test_sweep.py` and `tests/test_pre_push.py` run
anywhere. In them, WSL is replaced by a script that prints canned JSON, or the analysis by canned diagnostics.
`tests/test_tidy_wsl.py` is marked slow: it runs the real stack on a shared clone of the checkout (a few minutes;
the sweep test runs the analyzer three times on one file).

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
