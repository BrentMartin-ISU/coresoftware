# Bug-hunting repository: split from dev-tools

Date: 2026-12-13. Decided with Brent in brainstorming and a design exam (note: `Claude outputs/docs/learn/2026-12-13-design-bug-hunt-repo.md`).

## Intent

dev-tools began on 2026-12-09 as git hooks and a clang-tidy runner for Brent's own changes. Four days later it holds
three kinds of thing with different readers:

| Group | Who it is for | Fate |
|---|---|---|
| change gates (hooks, clang-tidy on the diff, review/, VS Code tasks) | Brent only | stays in dev-tools |
| kfpcheck (the KFP production chain against references) | mostly Brent ("Jenkins 2") | stays in dev-tools, does not grow |
| bug hunting (sweep, rebuilt cases, audit, write-up) | the collaboration, if it works | **moves to a new public repository** |

Bug hunting is a new project: it looks for bugs already sitting in all of coresoftware, it produces verdicts and
write-ups (dev-tools' README says "tools only, no data"), and it needs more hands than Brent's. Everything queued for
it (runtime analyzer, commit-mined checks, physics rules, a ranked finding queue with seeded controls) would grow
dev-tools past any single purpose. Splitting it out gives each repository one purpose.

**The end (success):** the tool is installable and workable by others. The check: on a clean Linux machine with
CVMFS (an sPHENIX node, WSL, or a Linux container), someone following only the README installs it, runs the rebuilt
cases (all as `expected.toml` says) and sweeps one package of a coresoftware checkout, getting the same hits as
Brent's run of that package. CI runs the parts of this that need no sPHENIX stack on every change.

## Goals

- A new public repository on Brent's GitHub account, standalone: it imports nothing from dev-tools and runs against
  any coresoftware checkout.
- Runs on Linux in any form (sPHENIX node, WSL, VM, container). Windows users run it inside WSL; a Mac only through a
  Linux container (the stack's LLVM 20 and headers are alma9 x86-64 builds on CVMFS).
- Its own tests run in GitHub Actions on every push and pull request.
- Easy for someone else to work on: one install, one command, documented, small reviewable changes.
- A finding format that later layers (runtime, mining, physics) write into without touching the rest.

## Non-goals (for this project)

- Building the later layers (runtime analyzer, commit mining, physics rules, finding queue). They get their own
  designs once the split is done; this project only leaves the finding format ready for them.
- Hooking the tool into coresoftware's CI or Jenkins. It may happen one day; today it is only kept possible (the tool
  runs from a coresoftware checkout, so a hook only needs to call it).
- Sharing the change gates or kfpcheck.
- Keeping the current audit, baseline or last-run file formats: Brent ruled they may change (all are regenerable).

## Anti-goals (failure even if it works)

- Anything from real runs, or a private name, in the public repository (see Constraints).
- A dependency between dev-tools and the new repository in either direction (Brent: "creates unseen dependency").
- Review quality decaying for speed: each step stays small enough to review, and the risky steps get full review.
- The new repository calling `wsl.exe` or assuming Windows anywhere in its code.

## Constraints

- **Data rule** (sPHENIX group policy, Brent's ruling 2026-12-10): nothing from real data on Brent's GitHub: results,
  counts, yields, logs of real runs, notes quoting them. Private: the conditions DB host, the CVMFS server URL and
  port, tunnel or ssh details, the repository key file, and the names in dev-tools' `PRIVATE_PATTERNS`. Allowed: the
  CVMFS repository path (`/cvmfs/sphenix.sdcc.bnl.gov/...`, upstream coresoftware already has it) and release names.
  Verdicts on public code are allowed.
- **Toolchain:** clang-tidy and run-clang-tidy from the stack's LLVM 20 on CVMFS, release headers from CVMFS
  (default release `ana.590`); Python 3.12 standard library only on the stack side (today's code needs nothing else).
- **Commits:** Claude never commits or pushes; it leaves changes staged and Brent commits. Commit messages carry no
  `#<PR>` references.
- **Two copies of the shared core**, by decision: `tidy.py`, `compile_commands.py`, `makefile_am.py`, `stack.py` exist
  in both repositories after the split and drift apart on purpose.

## Approaches

- **A. Straight lift:** copy as is, add CI. Fastest, easy to check against dev-tools, but carries dev-tools' habits
  (WSL launch, `config.local.toml`, flat scripts importing each other by folder, outputs under `~/kfpcheck`).
- **B. Package from the start:** installable package, one command, finding format, all at once. Easiest for others,
  fewest steps, but Brent reviews new code instead of code he knows.
- **C. Lift, then reshape in steps (chosen).** The first change is A (identical behaviour, reviewable as a diff
  against dev-tools); B's changes follow one at a time. Chosen because Brent reviews the pieces and wants to stay
  careful; the steps are ordered so the low-risk ones get light review (Brent: "a working prototype is better than
  not; do the low-risk steps with as little cost as possible").

## The work

### Step 1 — the lift (review: diff against dev-tools, light)

Copy from dev-tools commit `<source commit, filled in at the time>`:

- `tidy/`: `tidy.py`, `compile_commands.py`, `makefile_am.py`, `stack.py`, `sweep.py`, `cases.py`, `audit.py`,
  `writeup.py`, `strict-checks.txt`, `cases/` (all `.cc` and `expected.toml`).
- `tests/`: `test_tidy.py`, `test_compile_commands.py`, `test_makefile_am.py`, `test_sweep.py`, `test_cases.py`,
  `test_audit.py`, `test_writeup.py`, plus the stack tests `test_tidy_wsl.py` and `test_sweep_cases_wsl.py`.
- `audit/` verdict files: the 195 rule drafts are regenerable with `--rules`; the rest (27 agent drafts, 2 KFP drafts)
  are copied. `audit/known-issues.md` is copied.
- The design history the code cites: the v2 sweep spec and plan 3.

Where it runs in step 1: the lifted modules never call `wsl.exe` (only their docstrings mention WSL); they already
run as Linux Python, launched from Windows by `wsl.exe -- python3 ...`. So step 1 is run inside Linux (WSL on Brent's
machine) and the no-`wsl.exe` anti-goal holds for code from step 1 on; only wording and docs wait for step 3.
The flat layout (a folder of scripts importing each other, tests putting it on `sys.path`) is kept through step 1.

The only changes allowed in step 1:
- `stack.py` reads `STACK`, `SETUP`, `DEFAULT_RELEASE` and `SPHENIX_RELEASE` from a small config module of the new
  repo instead of dev-tools' `hooks/devtools_config.py` (same values, same defaults). The config module keeps the
  unknown-key refusal, reads a git-ignored `config.local.toml` at the repository root, and names its override variable
  after the new repository (no `DEVTOOLS_` name). Its keys: `SPHENIX_RELEASE`, `PRIVATE_PATTERNS`.
- the two stack tests (`test_tidy_wsl.py`, `test_sweep_cases_wsl.py`) launch `python3` directly instead of through
  `wsl.exe` (they run inside Linux now), and every test that needs the stack carries a pytest marker (`stack`) that CI
  deselects.
- the **scrub check** (below) and **CI** (below) are added.
- a README, `.gitignore` (the local config, outputs, `docs/sweep/write-up.md`).
- fresh history: the first commit message names the dev-tools commit it came from.

Not copied: hooks, review/, kfpcheck, the VS Code tasks (documented as an optional template later), the write-up
output, anything under `.superpowers/`.

Done when: the lifted unit tests pass locally and in CI; on Brent's machine the cases pass and one package sweep
(`offline/packages/KFParticle_sPHENIX`) gives the same hits as dev-tools. "Same hits" is checked locally and never
committed: both tools sweep the same coresoftware checkout at the same commit, and a throwaway script compares their
last-run files by hit key (file, check, normalised message) and count, ignoring timestamps and order. The CI cases
job is not part of this check (see CI).

Before the first push Brent reviews the full list of files to be published (the standing rule for anything of his
that is pushed), including the copied audit files and docs.

The new repository is built in a sibling folder of the coresoftware checkout, `git init` there, everything left
staged. Brent creates the GitHub repository, commits, pushes and turns on Actions.

### Scrub check (in step 1)

A pre-commit hook and a CI job that scan every staged file (code, audit files, docs) and fail on:
- the private names: `PRIVATE_PATTERNS` from the git-ignored `config.local.toml`; CI has no such file and checks only
  the built-in rules. No private name is ever written into the repository, not even in the check.
- built-in, generic rules: file kinds that carry run output (ROOT files, logs, `last-run`/baseline JSON, the write-up)
  and generic shapes of access details (URLs with a port, ssh key file names).
Allowed: the CVMFS repository path and release names.

### CI (in step 1)

GitHub Actions on push and pull request, Linux runner, no CVMFS (a public workflow must not carry access details):
- lint (ruff) and the unit tests that need no stack;
- the scrub check;
- the rebuilt cases, with a pinned LLVM 20 and GCC 14 libstdc++ in a container image, compared to `expected.toml`.
  Stack tests are skipped in CI and run where the stack is. This job is informational until the image is shown to
  reproduce `expected.toml` (see Accepted risks); a flip found then is pinned in a CI-only expectation with its
  reason.

### Step 2 — packaging and one command (review: light)

An installable Python package (`pyproject.toml`, standard library only) with one command and subcommands `sweep`,
`cases`, `audit`, `writeup`; flat imports become package imports; the existing tests, moved, are the proof.

### Step 3 — Linux only, no WSL (review: full)

The code assumes it runs on Linux: no `wsl.exe`, no "(runs in WSL)" wording, Windows covered by one README line.
Outputs move from `~/kfpcheck/tidy/<checkout>` to the user's cache folder (`$XDG_CACHE_HOME` or `~/.cache/<tool>`).
The stack location comes from config with the CVMFS default, so a node with another mount point can set it.

### Step 4 — the finding format (review: full)

One record type every source writes: source (static, later runtime, mining, physics), file, line, check or rule,
message, the evidence (analyzer path, stack, rule inputs), and a key for grouping repeats. The sweep's last-run file,
the audit keys and the write-up move to it. The old formats are dropped; audit verdicts are converted by a one-off
script (or regenerated), per Brent's ruling that formats may change. Designed so the 30 release-header hits can be
grouped once under the header (the known-issues "plan A") without a format change.

### Step 5 — dev-tools cleanup (review: light)

Only after the step-1 done-check: dev-tools deletes `sweep.py`, `cases.py`, `audit.py`, `writeup.py`, `cases/`,
`audit/`, `docs/sweep/`, their tests, the two sweep tasks in `vscode/tasks.json` (and its test, 10 labels → 8), and the
sweep sections of its README and `docs/how-it-works/tidy.md`; a line in its README points to the new repository.
`tidy.py`, `compile_commands.py`, `makefile_am.py`, `stack.py` stay for the gates.

## Later (own designs, not this project)

In the order agreed 2026-12-13: the runtime analyzer (local test on the KFP production chain, wide runs on the
cluster; its saved exam is still open), then physics rules (exact rules per candidate; statistical rules only as a
change in failure rate between versions), then commit-mined narrow checks. All feed one ranked queue whose noise
filter is measured by seeding known bugs into it. Where the approved stress-injector design lives is decided then.

## Left to the builder

- File layout inside the package, names of modules and subcommands (the package must not be called `tidy`, which
  clashes with `tidy.py`), the CI image's exact base (it must give LLVM 20 and GCC 14 libstdc++).
- The conversion script's shape in step 4.

## Decided by Brent at handover

- Repository name: **Coresoftware Debug Tools** (`coresoftware-debug-tools`); may be renamed later if it doesn't fit.
- Licence: the same as coresoftware, which declares none (no licence file; GitHub reports none). So the repository has
  no licence file either: public to read, all rights reserved by default. Revisit if it moves to the sPHENIX
  organisation.

## Accepted risks and unverified claims

- **Unverified:** a CI image with stock LLVM 20 and GCC 14 libstdc++ reproduces `expected.toml` (the
  `null_after_check_cout` case depends on libstdc++ inlining). Check: run the cases in the image before making that CI
  job required; if one flips, the job pins the flip in a CI-only expectation with the reason, or stays informational.
- **Unverified:** a Mac can run it through a Linux container with CVMFS. Check: one run on a Mac before claiming it in
  the README.
- **Drift between the two copies** of the shared core is accepted (Brent's choice). A fix to `Makefile.am` parsing in
  one repository is not seen by the other; the new repository's README names the dev-tools commit it came from, so a
  later comparison is possible.
- **Public from day one:** early false alarms on colleagues' code are visible. Accepted by Brent.
