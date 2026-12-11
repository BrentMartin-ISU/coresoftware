# Dev tools migration: one Python repository on standard tools

Status: design, awaiting approval (2026-12-10). Owner: Brent. Written by Claude.

## Why

Three local tools grew piece by piece, each piece approved on its own:

- the git hooks (bash and awk);
- the clang-tidy runner (bash);
- the KFP check harness (about 55 bash scripts, 6,200 lines). It started as the idea of "a cached build from the
  cluster" and became a full local stand-in for Jenkins.

None of it is wrong, but its owner can no longer follow it. Most of the subtle bugs it needed (signals, process
groups, quoting, line endings) came from bash. Some of its parts redo what standard tools already do, and the
harness has no version control at all.

**Goal:** a toolset Brent can read, maintain and trust, with bugs that are rare and loud. That means one repository,
Python instead of bash, standard tools wherever they exist, and nothing private in anything public.

## Goals

1. Everything lives in the `dev-tools` branch of Brent's fork, under version control.
2. Python 3 (standard library only, for the core) replaces bash and awk, except where bash is unavoidable (see
   Constraints).
3. Standard tools replace custom plumbing:
   - pre-commit for the hooks;
   - `compile_commands.json` plus the stack's `run-clang-tidy` for tidy;
   - pytest for the tests;
   - VS Code tasks to start everything.
4. The harness keeps its job: build the merge-base and the working tree of KFParticle_sPHENIX, run both on the same
   DST, compare every nTuple, and print PASS / CHANGED / FAIL with the same meaning and exit codes as today
   (0 / 3 / 1).
5. Each piece ships with a short "how it works" note in plain terms, and Brent is walked through it hands-on before
   the next piece starts.

## Non-goals

- New checks or features. This is a port and a trim. Any new idea comes back for a separate yes.
- Running on the cluster, in CI or on another machine.
- Changing coresoftware itself.

## Anti-goals (failure even if it works)

- Private data or a way into BNL in a public file (see Privacy).
- A port Brent can't read: clever abstractions, frameworks, or code that needs its author to explain it.
- A gap in which neither the old nor the new harness works. The old one stays until the new one reaches parity.
- Growth out of sight: a new kind of piece (mode, cache, connection, language) needs Brent's yes first.

## Constraints

- **Where things run.**
  - Commits and pushes come from Windows git, through VS Code on Windows. The hooks therefore run on Windows
    (Python 3.12 is installed there).
  - The harness and clang-tidy run in WSL (Ubuntu, Python 3.14). The sPHENIX stack, CVMFS, apptainer and systemd
    live there.
  - VS Code stays a Windows window. A WSL remote window would move git into WSL and mix line-ending handling. This
    is Claude's call, made for that reason.
- **Bash only where unavoidable.** The scripts that run inside the container must `source` the sPHENIX setup
  script, which is bash. They stay bash and stay thin: setup, then exec. Everything on the host side is Python.
- **Security** (standing rules):
  - Downloads are verified. pip installs use `--require-hashes`; apt uses signed Ubuntu packages.
  - pre-commit hooks are all `repo: local`, so installing hooks fetches nothing.
  - The conditions proxy must be loopback-only.
  - A job's output folder may hold only regular files and folders before the host touches it.
- **Upstream merges must not be refused for upstream's own content.** Line-level rules look at added lines only.
- **No commits by Claude.** Changes are left staged for Brent.
- **Complexity is acknowledged, not chased.**

## Privacy

| Public (may be in the repo) | Private (never in a tracked file) |
|---|---|
| Tool code, tests with synthetic data | Real-run data: conditions table, check results, logs, profiles, reports, history |
| The CVMFS repository path (upstream coresoftware already contains it) | The conditions database host, the CVMFS server URL, the tunnel or ssh details |
| The analysis and reference macros, the scenario macros | The CVMFS repository key file |
| The release name (pin) | The DST path and run number, the kappa CSV path |
| | This machine's user and computer names |

Mechanism:
- Every private value lives in one git-ignored file, `config.local.toml`, at the repository root. A committed
  `config.example.toml` shows its keys with placeholder values. The harness reads it from WSL through `/mnt/c`, so
  there is one file for both sides.
- All data lives outside the repository, in the WSL work folder (`~/kfp_check`).
- The added-lines rule R5 refuses private names, read from the private config at run time.

## Approaches considered

| | Approach | Outcome |
|---|---|---|
| Language | Python / PowerShell orchestrating WSL / reorganised bash | **Python.** PowerShell would split the lock and the job scopes across separate WSL calls, which is fragile on Ctrl-C. Bash is what Brent asked to leave. |
| Location | everything in `dev-tools` / harness in a local-only repo / no git (as now) | **Everything in `dev-tools`.** One place with history and backup. Public safety comes from the private config. |
| Hooks | pre-commit framework / plain Python hooks | **pre-commit**, with local hooks. It gives install, the commit, commit-msg and push stages, and a per-hook skip (`SKIP=id`) as a standard tool. The rules themselves stay custom. |

## Design

### Repository layout (`dev-tools` branch)

```
.pre-commit-config.yaml     local hooks only (below)
requirements-hooks.txt      pre-commit and its dependencies, hash-pinned (Windows side)
config.example.toml         every private key, placeholder values; config.local.toml is git-ignored
hooks/                      Python: rules.py (added-lines rules), commit_msg.py, pre_push.py, clang_format_warn.py
tidy/                       compile_commands.py (writes compile_commands.json), strict-checks.txt
kfpcheck/                   the harness, a Python package (below)
vscode/tasks.json           template, copied into coresoftware/.vscode/ (git-ignored there)
docs/how-it-works/          one plain-terms note per piece
tests/                      pytest; slow tests marked @pytest.mark.slow
```

### Part 1: hooks on pre-commit

- **Install.**
  - Unset `core.hooksPath`.
  - In a git-ignored virtual environment, install pre-commit from `requirements-hooks.txt` with
    `pip install --require-hashes`.
  - Run `pre-commit install -c <absolute path to dev-tools/.pre-commit-config.yaml> -t pre-commit -t commit-msg
    -t pre-push` in the coresoftware clone. The config path is written into the installed hook. Whether it is
    stored as absolute is unconfirmed; the builder checks and passes an absolute path either way.
- **Hook scripts are found by relative path** (design exam). pre-commit runs a hook from the root of the repo being
  committed, so entries are written `../coresoftware-devtools/hooks/<script>.py`. That resolves from coresoftware
  and from the dev-tools worktree alike, because the two folders sit side by side. The folder names and the
  side-by-side layout are therefore part of the contract. Unverified: that the working folder is the repo root in
  a worktree too. Check: a hook that prints its working folder, one commit in each repo.
- **First step of Part 1: try the stash.** pre-commit stashes unstaged changes while the hooks run. Unverified:
  that this round-trips unstaged CRLF files cleanly under `autocrlf=true`. Check: in a scratch clone, commit with an
  unstaged CRLF edit and diff the file afterwards. If it fails, the hooks stay plain Python under `core.hooksPath`
  (the rules are the same either way) and this part is re-decided with Brent.
- **Hooks.** All are `repo: local`. Behaviour is the same as today's bash hooks, which are the reference:

| id | stage | type | behaviour |
|---|---|---|---|
| `staged-text` | commit | Python, reads the **index** (`git show :file`) | refuse a CR in the staged content, or a text file without a final newline |
| `project-rules` | commit | Python, `pass_filenames: false`, `always_run: true` | R1–R3 (KFParticle_sPHENIX: return codes, no DONOTREGISTERSUBSYSTEM in InitRun, no exit/abort) and R5 (private names) on the **added lines** of `git diff --cached`. R1–R3 need the enclosing function, taken from `--function-context` as today. |
| `clang-format-warn` | commit | Python | warn only (exit 0, `verbose: true`) when clang-format would change a changed line |
| `no-pr-refs` | commit-msg | Python | refuse `#123`, `owner/repo#123`, `GH-123`, GitHub pull or issue links |
| `tidy-changed` | pre-push | Python calling WSL | as today's pre-push: clang-tidy on files changed against `upstream/master`. Refuses a compile error or a CI-level warning on a changed line; reports older warnings and the stricter checks; skips (and says why) when the pushed commit isn't HEAD or the files have uncommitted edits. |

- **Why not `pygrep` for line endings** (Claude's call, from the builder check). `pygrep` reads the working tree. Git for
  Windows has `core.autocrlf=true`, so working-tree files are CRLF while the index is LF. A `pygrep` CR check would
  refuse every C++ file. The check has to read the staged blob, as today's hook does.
- **Known behaviour change.** pre-commit stashes unstaged changes while hooks run, then restores them. The current
  hooks never touch the working tree. This is accepted, as standard pre-commit behaviour.
- **Merge commits.** On a merge commit, R5 and R1–R3 see master's added lines too, as today. Keeping the private
  patterns narrow (they match nothing upstream) keeps merges unblocked.

### Part 2: tidy on `compile_commands.json`, and VS Code tasks

- **`tidy/compile_commands.py`** (WSL) writes `compile_commands.json` for KFParticle_sPHENIX with the CI job's
  flags, as `run_tidy.sh` computes them today:
  - `-Wall -Werror -Wshadow -Wno-dangling -std=c++20`, `--gcc-toolchain`, `-DHomogeneousField`;
  - the repo include paths, then the release's `-isystem` paths;
  - the generated forwarding headers for the three includes whose installed path differs from the repo path.

  It reads the stack environment by running the setup script once (`bash -c 'source …; env -0'`) and parsing
  the result. The JSON goes into the WSL work folder, not the checkout.
- **Running tidy:** the stack's own `run-clang-tidy -p <dir>` (LLVM 20, in `utils/bin`). Output paths are made
  repo-relative, so the VS Code problem matcher can open them.
- **VS Code tasks** (Windows window, calling `wsl.exe -d Ubuntu -- python3 -m …`):
  - `KFP check` (with inputs for events, base SHA and options);
  - `KFP check, quick`;
  - `KFP check, refresh conditions`;
  - `clang-tidy KFP`, with a problem matcher feeding the Problems panel;
  - `dev-tools tests, fast`.

### Part 3: the harness as the `kfpcheck` package (WSL)

The old harness is the behaviour reference: archived once as a local zip before the port starts, never committed.

**Side by side until cutover** (Claude's call):
- The new harness gets its own work folder, `~/kfpcheck`, with its own builds, runs, history and conditions
  table. It starts its history fresh.
- It takes the **same lock file** as the old one (`~/kfp_check/check.lock`), so the two never run at the same
  time. Concurrent runs would exceed WSL's memory and spoil the CPU grading.
- Neither prunes the other's builds.

| Module | Responsibility (ported from) |
|---|---|
| `cli.py` | subcommands `check`, `status`, `refresh-conditions`, `install`; argument checks (`check.sh` args, `check.ps1`) |
| `config.py` | read `config.local.toml`; refuse unknown or missing keys with a clear message |
| `lock.py` | one check at a time (`fcntl.flock`) |
| `jobs.py` | one job = `systemd-run --user --scope` (memory cap, no swap) + `timeout` + apptainer, in its own session; stopping the scope ends every process; CPU monitor in Python; output-folder safety check (`lib/jobs.sh`, `kc_stack_exec`) |
| `build.py` | base build at the merge-base (cached per pin and SHA, old ones pruned), new build from the working tree (`lib/build.sh`) |
| `conditions.py` | the lazy conditions table, exactly as made lazy on 2026-12-10 (`lib/conditions.sh`) |
| `compare.py` | run the compare macro, nTuple identity, perf and physics grading against thresholds, history CSV, verdict (`lib/compare.sh`, `perf.sh`, `gate.sh`) |
| `scenarios.py` | the 6 failure scenarios and their `.expect` files (`lib/scenarios.sh`) |
| `status.py` | `status`: what is running, the last run's log, the cached builds and the available releases (old `status.sh`, `list_jobs.sh`, `show_log.sh`, `list_builds.sh`, which writes the list used when moving the pin) |
| `install.py` | the WSL setup, including the repository-key check (`setup/verify_key.sh`); the key file lives in the private work folder, its path in the private config: CVMFS client and config with verified package, quota, apptainer, and the checks that it worked (`setup/install_wsl.sh`) |

**Process lifetime** is the most delicate part, and it gets the most tests.
- Signal handlers for TERM, INT and HUP turn the signal into a normal exit, and one `finally` block stops this
  check's scopes (`kfpcheck-<pid>-*`) and removes its RAM folders.
- Python opens files non-inheritable by default, so the lock is no longer held by job scopes after a hard kill.
- In exchange, a new check that gets the lock first stops leftover `kfpcheck-<pid>-*` scopes whose owning process
  no longer exists, and says so.
- `kill -9` of the check itself can't be caught. That leftover-scope sweep is the answer to it.
- **Stopping a VS Code task sends HUP.** Measured 2026-12-10: when `wsl.exe` is killed on Windows, the process in
  WSL gets SIGHUP, not TERM or INT. A test stops a running check exactly that way (kill the `wsl.exe` that started
  it) and asserts that no scope, RAM folder or lock is left.

**Dropped in the trim** (decided with Brent 2026-12-10; they remain in the archive zip):
- **memcheck, deferred** (Brent, 2026-12-10; changed in the design exam from "dropped"): the `--memcheck` stage,
  its grading and container scripts, the 15-event profiling queue and its three readers. It is not ported now: it
  was the costliest feature and had never run end to end on a real commit. It comes back later as an **opt-in
  option** (valgrind or AddressSanitizer, its own small design), because it is the only leak check there is.
  Until then, the check grades no leaks or uninitialised reads;
- the parser scenarios;
- online jobs (jobs always read the conditions table);
- the disk-write accounting (the free-space check stays);
- the one-off setup probes: `cdb_probe`, `debug_build`, `diag_job`, `git_probe`, `hash_url`, `make_compare_fixture`,
  `probe_libs`, `release_assets`, `smoke`, `write_probe` (the others are folded into `status`, `install` and
  `refresh-conditions`);
- ShellCheck (little bash remains).

**Perf grading change:** peak memory is graded only from a minimum event count. A 50-event run showed an 8.6%
swing that a full run did not. The builder picks the minimum from the reference data and states it.

## Testing and cutover

- Unit tests in pytest for every module. The bash tests of kept features are the list of cases to carry over;
  each must fail against a deliberately broken version before it counts.
- **Parity.** Before cutover, the old and new harness run on the same commit and must agree on: every stage's
  outcome, the nTuple comparison and the scenario results. Performance grades (and so the verdict) are compared on
  **full-event runs only**. On short runs they flake: a 50-event run gave CHANGED on a memory swing that a full run
  did not (design exam, 2026-12-10).
- **Cutover**, after parity and Brent's yes:
  1. the VS Code tasks switch to the new harness;
  2. the old folder is deleted;
  3. the zip stays.

## Order of work

Each step ends with its "how it works" note and a hands-on walkthrough before the next starts.

1. Hooks on pre-commit (the old hooks stay until it passes the same hook tests).
2. `compile_commands.json`, tidy, and the VS Code tasks.
3. The harness, module by module: config, lock and jobs first (process lifetime), then build, conditions,
   compare, scenarios, status, install. Then parity and cutover.

**Carried over as tests, not finished in bash** (Brent, 2026-12-10). The old ledger had two open tests:
- a check must never print an all-clear it didn't earn (missing output, a skipped stage);
- stopping a check (TERM, INT or HUP) in any stage leaves nothing in the RAM area.

Both are written for the port. They test existing behaviour, so they are not new features.

**Installer** (Brent, 2026-12-10): tested with stand-ins for sudo, apt and the CVMFS config first. Then one
supervised real run with Brent present, on this already-installed machine, where it must detect the existing
setup and change nothing, before the old installer is deleted.

## Accepted risks and later items

- **Exact compare vs "same candidates"** (design exam). Brent's criterion is that the candidates are identical at
  the end. The compare macro matches candidates by run, event and track IDs, but compares every value exactly and
  counts a leaf present on one side only as a difference. A harmless edit such as a branch changed from `float` to
  `double` therefore reports CHANGED. That is unchanged in the port (no new checks). It is a candidate for later: a
  type-aware tolerance, or PASS on an identical candidate set with value differences reported separately.
- **Unverified: whether Jenkins runs valgrind on pull requests.** Check: a recent PR's Jenkins checks list. Until
  the opt-in memcheck returns, no local check catches a new leak.

## Left to the builder

- Exact module internals, function names and test layout.
- The memory-grading minimum event count (stated with its reason).
- How `run-clang-tidy` output is filtered to changed lines for pre-push.
- Whether the pre-commit config path ends up absolute in the installed hook (check, then pass an absolute path).
