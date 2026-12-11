# kfpcheck 3a: config, lock and jobs (process lifetime): Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
> superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** the first piece of the Python harness: the package skeleton, its config, the one-check-at-a-time lock,
and jobs that run in their own systemd scope and are always cleaned up, whether the check ends, fails, or is
stopped by TERM, INT, HUP or `kill -9`.

**Architecture:**
- `kfpcheck/` is a stdlib-only Python package in dev-tools, run by WSL's `python3`.
- The modules are `config.py`, `lock.py`, `jobs.py` (scopes, RAM folders, container command, one job of one side)
  and `lifetime.py`. `lifetime.py` turns TERM, INT and HUP into a normal exit, and has one `finally` that stops this
  check's scopes and removes its RAM folders.
- `cli.py` gets the `check` argument checks and the preflight. The stages after preflight come in plans 3b and 3c.
- WSL-side tests run with pytest from a hash-pinned venv in WSL (`~/kfpcheck/venv`). One slow Windows test runs that
  suite, so the Windows pytest and the VS Code task still cover everything.

Part 3 is split into three plans:
- **3a** (this one): the package skeleton, config, lock and jobs;
- **3b**: build, conditions, compare, perf and verdict;
- **3c**: scenarios, status, install, history; then parity with the old harness and the cutover.

**Tech Stack:**
- WSL Ubuntu, `python3` 3.14 (stdlib only), systemd user scopes, `timeout`, apptainer with the sPHENIX image from
  CVMFS;
- pytest 9.2.0 in WSL (`requirements-wsl.txt`, hash-pinned).

**Spec:** `docs/superpowers/specs/2026-12-10-devtools-migration-design.md`, section "Part 3" (modules `config.py`,
`lock.py`, `jobs.py`, `cli.py`; "Process lifetime"; "Side by side until cutover").

**Behaviour reference:** the old harness in `../coresoftware/Claude outputs/kfp_check/`:
- `lib/common.sh`: `kc_lock`, `kc_shm_ok`, `kc_bind_ok`, `kc_scoped`, `kc_stack_exec`;
- `lib/jobs.sh`: `kc_run_side`, `kc_perf_finish`, `kc_no_leftovers`, `kc_job_timeout`;
- `lib/build.sh`: `kc_shmdir`;
- `stack/cpu_monitor.sh` and `stack/run_job.sh`;
- `check.sh` (arguments, preflight, `kc_check_cleanup`, the traps);
- `tests/test_jobs_slow.sh` and `tests/test_check_slow.sh` (interrupt cases).

## Global Constraints

- **Side by side.** The new work folder is `~/kfpcheck`. The new RAM area is `/run/user/<uid>/kfpcheck`
  (containers don't see `/run/user`). The lock is the **old** one, `~/kfp_check/check.lock`, so the two harnesses
  never run at once. Nothing here deletes anything under `~/kfp_check` or the old RAM area
  `/run/user/<uid>/kfp_check`.
- **Scope names** are `kfpcheck-<pid>-<name>`, as the old harness, with `name` matching `^[A-Za-z0-9_-]+$`.
- **Every scope** is started with `systemd-run --user --scope --unit=<unit> -q -p TimeoutStopSec=15
  -p MemorySwapMax=0`, in its own session (`start_new_session=True`), around
  `timeout --kill-after=<k> <seconds> <command>`. Jobs also get `-p MemoryMax=<cap>` and `--kill-after=30`; other
  scopes get `--kill-after=15`. After a scope ends, it is stopped and `reset-failed`, as the old harness does.
- **Job limits:** `MemoryMax` 3200M (1.5 × the measured 2.16 GB peak), with no swap. The timeout is
  `max(600, 3 * (100 + 0.4 * nevents))` seconds.
- **Container:**
  - `apptainer exec --no-home --no-mount tmp,cwd --pwd /tmp -B /cvmfs -B <ctmp>:/tmp <binds> <SIF> bash <script>
    <args>`;
  - SIF `/cvmfs/sphenix.sdcc.bnl.gov/singularity/sdcc_a9.sif`;
  - `<ctmp>` is a fresh `ctmp-XXXXXXXX` folder in the RAM area, removed by its exact path afterwards.
- **Bind allow-list** (`kc_bind_ok`), with every rule kept: an absolute path; no `..`, `,` or `:`; it must exist;
  its resolved path must also hold no `,` or `:`; and it must lie inside `~/kfpcheck`, the RAM area, the dev-tools
  `kfpcheck/` folder, or the folder holding the DST. The bind uses the resolved path.
- **Output safety:** after a job, any entry in its output folder that is not a regular file or a folder, or a
  `job.log` the job wrote itself, makes the job's result 3 (unsafe). The host reads or writes nothing in that folder
  before this check.
- **Private values** come only from `config.local.toml` (git-ignored): `KFPCHECK_DST` and `KFPCHECK_KAPPA_CSV`
  (the DST path and the kappa CSV path, as WSL paths). No real path, run number or user name in a tracked file;
  tests use synthetic paths.
- Messages are one line per stage, `stage: text`, or `FAIL <stage>: <reason>`. Exit 0, 3 or 1, as now.
- **Speed (Brent, 2026-12-10: "minimize upkeep but speed is also important").** The fast WSL suite
  (`-m "not slow"`) must finish in under 30 s, so it can run on every change. Only tests that run a real
  ROOT job or a real check are `slow`. Scope tests use `sleep`/`true`, not ROOT. Each task's ledger line gives
  the fast-suite time; if it grows past 30 s, find out why before going on.
- **Upkeep:** standard pieces only (stdlib, pytest, systemd, flock, apptainer). No new dependency beyond
  pytest in WSL.
- No commits by Claude: "commit" steps stage for Brent.

## Review Focus

1. **Stopping a VS Code task sends HUP.** Killing the `wsl.exe` that started a check must leave no scope, no RAM
   folder and no held lock. Pinned in Task 5 (`test_hup_by_killing_wsl_exe`).
2. **`kill -9` of the check:** the next check must stop the leftover `kfpcheck-<deadpid>-*` scopes and say so, and
   must never touch a scope whose pid is alive (an old-harness check, or another of ours). Pinned in Task 3
   (`test_sweep_only_dead_owners`).
3. **A second check while one runs** gets `FAIL preflight: another check is running`, and touches neither the
   holder's RAM folders nor its scopes. Pinned in Task 2 and Task 5.
4. **A planted entry in the RAM area or an output folder** (a symlink, or a folder named `ctmp-zz *`) must never
   make the host delete, read or write outside its own paths. Pinned in Task 3 (`test_planted_names`) and Task 4
   (`test_symlink_in_output_refuses`).
5. **The lock is not inherited by job scopes:** after `kill -9` of the check, a new check can take the lock even
   while an orphan scope still runs. Pinned in Task 5 (`test_lock_not_inherited`).

---

### Task 1: package skeleton, the WSL venv, and config

**Files:**
- Create: `kfpcheck/__init__.py`, `kfpcheck/__main__.py` (calls `cli.main`), `kfpcheck/config.py`,
  `kfpcheck/tests/conftest.py`, `kfpcheck/tests/test_config.py`
- Create: `requirements-wsl.txt`, hash-pinned from `requirements-hooks.txt`: pytest 9.2.0, iniconfig, packaging,
  pluggy, pygments (all `py3-none-any`, so the same hashes)
- Create: `tests/test_kfpcheck_wsl.py`, a slow Windows test that runs the WSL suite
- Modify: `hooks/devtools_config.py` (add `KFPCHECK_DST` and `KFPCHECK_KAPPA_CSV` to `KEYS`);
  `config.example.toml` (both keys, placeholder values)

**Interfaces:**
- Produces:
  - `config.load() -> Config`. `Config` is a frozen dataclass with `dst: Path`, `kappa_csv: Path`, `release: str`
    (default `ana.590`) and `distro: str`. It reads through `devtools_config.load_config` (imported by path, as
    `tidy/stack.py` does).
  - `config.require(cfg, *names) -> None` raises `ConfigError(f"set {name} in config.local.toml")` for an empty
    key.
  - `paths`:
    - `WORK = ~/kfpcheck`;
    - `SHM = /run/user/<uid>/kfpcheck`;
    - `OLD_LOCK = ~/kfp_check/check.lock`;
    - `SIF`;
    - `SETUP` (the stack setup path, the same as `tidy/stack.py`).

- [ ] **Step 0: Archive the old harness, once.** Zip `../coresoftware/Claude outputs/kfp_check/` to
  `../coresoftware/Claude outputs/kfp_check-archive-2026-12-10.zip` (local, git-excluded, never committed). Expected:
  the zip lists `check.sh` and `lib/jobs.sh`.
- [ ] **Step 1: The WSL venv (needs Brent once):** `sudo apt install python3-venv` (signed Ubuntu package).
  Then:
  1. `python3 -m venv ~/kfpcheck/venv`;
  2. `~/kfpcheck/venv/bin/pip install --require-hashes -r requirements-wsl.txt`.

  Expected: `~/kfpcheck/venv/bin/python -m pytest --version` prints 9.2.0.
- [ ] **Step 2: Write the failing tests** (`kfpcheck/tests/test_config.py`, in WSL):
  - `test_defaults_and_required`: an empty config gives `release == "ana.590"`; `require(cfg, "dst")` raises with
    `KFPCHECK_DST` in the text.
  - `test_paths_side_by_side`: `paths.WORK.name == "kfpcheck"`, `paths.SHM.name == "kfpcheck"`, and
    `paths.OLD_LOCK == Path.home() / "kfp_check" / "check.lock"`.
  - In the Windows suite, `tests/test_config.py::test_harness_keys_accepted`: a toml holding `KFPCHECK_DST` loads.
- [ ] **Step 3: Run them, expect FAIL.** In WSL, from dev-tools:
  `~/kfpcheck/venv/bin/python -m pytest -q kfpcheck/tests`.
- [ ] **Step 4: Implement** `config.py`, the `paths` constants (in `config.py`) and the two keys.
- [ ] **Step 5: Run them, expect PASS.** Add `tests/test_kfpcheck_wsl.py` (`@pytest.mark.slow`). It runs
  `wsl.exe -d Ubuntu --cd <dev-tools> -- ~/kfpcheck/venv/bin/python -m pytest -q kfpcheck/tests` with
  `timeout=3600`, and asserts exit 0. Add `kfpcheck/tests` to nothing on Windows: `pytest.ini`'s `testpaths = tests`
  already keeps the Windows run out of it.
- [ ] **Step 6: Stage.**

### Task 2: `lock.py`

**Files:** Create `kfpcheck/lock.py`, `kfpcheck/tests/test_lock.py`

**Interfaces:**
- Produces `class Lock` (a context manager): `Lock(path=paths.OLD_LOCK)`. `__enter__` opens the path (creating its
  folder) and takes `fcntl.flock(LOCK_EX | LOCK_NB)`. It raises `Busy` when the lock is held. Python's descriptor is
  non-inheritable, so no child holds the lock. `held: bool`; `__exit__` releases.

- [ ] **Step 1: Failing tests:**
  - `test_second_holder_refused`: with the lock held in this process, a child `python3 -c` taking it gets `Busy`
    (exit 75).
  - `test_old_harness_lock_respected`: while `flock -n 9` on the same path is held by a bash child, `Lock()` raises
    `Busy`.
  - `test_not_inherited_by_children`: take the lock, start `sleep 30` as a child, release the lock in this process
    and kill this holder's fd. A new `Lock()` succeeds while the `sleep` still runs.
- [ ] **Step 2: Run, expect FAIL.** **Step 3: Implement.** **Step 4: Run, expect PASS.** **Step 5: Stage.**

### Task 3: scopes, RAM folders, the container command (`jobs.py`, part 1)

**Files:** Create `kfpcheck/jobs.py`, `kfpcheck/tests/test_scopes.py`

**Interfaces:**
- Produces:
  - `valid_name(s) -> bool`;
  - `unit(name, owner=os.getpid()) -> str`, which gives `kfpcheck-<owner>-<name>`;
  - `scoped(name, seconds, argv, *, mem_max=None, kill_after=15, stdout=None) -> int`. It returns the command's
    exit code, 124 on a timeout, and raises `ValueError` for a bad name or seconds. It runs through
    `subprocess.Popen(..., start_new_session=True)` and stops the scope afterwards.
  - `stop_scopes(owner=os.getpid()) -> None` stops and reset-fails `kfpcheck-<owner>-*`.
  - `sweep_orphans() -> list[str]` lists the active `kfpcheck-*` scopes, then stops those whose `<owner>` pid no
    longer exists. It returns their names.
  - `shm_ok() -> bool`: `SHM` exists and is a real folder (not a symlink) owned by this user, with mode 700.
  - `shmdir(rel) -> Path`: an empty folder `SHM/rel`, after an `shm_ok` check. `rel` matches
    `^[A-Za-z0-9_.-]+(/[A-Za-z0-9_.-]+)?$`.
  - `bind_ok(path) -> Path | None`, with the allow-list of the Global Constraints. The roots come from
    `config.load()`.
  - `container_argv(binds: list[tuple[str, Path]], ctmp: Path, script: Path, args: list[str]) -> list[str]` builds
    the apptainer command. It raises `ValueError` for a refused bind or a mode other than `ro`/`rw`.

- [ ] **Step 1: Failing tests:**
  - `test_scoped_exit_and_timeout`: `scoped("t1", 600, ["true"])` gives 0; `scoped("t2", 2, ["sleep", "30"])`
    gives 124 within 25 s. Afterwards no `kfpcheck-<pid>-t*` unit is listed, failed or not.
  - `test_bad_names_refused`: `scoped("a b", …)`, `scoped("x", 0, …)` and `shmdir("../x")` raise `ValueError`.
  - `test_sweep_only_dead_owners`: start a scope named with a dead pid (`kfpcheck-<a reaped child's pid>-s`) and one
    named with a live pid (`sleep 60` child). `sweep_orphans()` returns only the first; the second still runs. Clean
    up the second.
  - `test_planted_names`: with `SHM/ctmp-zz *` and a symlink `SHM/run -> <tmp victim>`, `shmdir("run")` raises
    (symlink) and the victim's file survives. `stop_scopes` and the cleanup leave `<tmp victim>/keep-me`.
  - `test_bind_allow_list`: `bind_ok` refuses `/etc`, a relative path, a path with `,`, `..` or `:`, and a symlink
    inside `WORK` pointing at `/etc`. It accepts a folder in `WORK`, and returns resolved paths.
  - `test_container_argv_shape`: the exact list for two binds, starting `apptainer exec --no-home --no-mount
    tmp,cwd --pwd /tmp -B /cvmfs -B <ctmp>:/tmp -B <real>:<path>:ro …`.
- [ ] **Step 2: Run, expect FAIL.** **Step 3: Implement.** **Step 4: Run, expect PASS.** **Step 5: Stage.**

### Task 4: one job of one side (`jobs.py`, part 2)

**Files:** Modify `kfpcheck/jobs.py`; create `kfpcheck/container/run_job.sh` (copied from the old
`stack/run_job.sh`, unchanged: it runs inside the container, which needs bash to source the setup) and
`kfpcheck/tests/test_jobs.py`

**Interfaces:**
- Consumes Task 3.
- Produces:
  - `job_timeout(nevents) -> int`.
  - `run_side(name, prefix: Path, nevents: int, conditions: Path, *, mem_max="3200M", timeout=None) -> int`
    returns 0 ok, 124 timed out, 3 unsafe output, or the job's exit. It also writes:
    - `SHM/run/<name>/job.log`, the host log, with `KFPCHECK_JOB_EXIT <rc>` as its last line;
    - `perf.txt`, completed with `kfp_s`, `mem_peak_bytes` and `other_load`, as `kc_perf_finish` does.

    The prefix and conditions are parameters, because the build and conditions modules arrive in 3b. The env is
    `KFPCHECK_KAPPA_CSV` and `KFPCHECK_CONDITIONS`. Its binds are:
    - ro: the DST folder, the macros copy (`SHM/macros-<name>`), `kfpcheck/container`, the conditions folder and the
      prefix;
    - rw: the output folder.
  - `CpuMonitor(pid, csv: Path, max_samples)` is a thread that samples every 5 s, with the same CSV columns as
    `cpu_monitor.sh`: `t,machine_busy_cores,job_cores`. It skips a sample whose job counter went backwards.
  - `no_leftovers() -> bool`: no `kfpcheck-*` scope is active, activating or deactivating.

- [ ] **Step 1: Failing tests:**
  - Fast:
    - `test_job_timeout`: `job_timeout(10) == 600`, `job_timeout(989) >= 1400`;
    - `test_cpu_monitor_columns`: monitoring a 12 s busy child gives at least one row with
      `job_cores > 0.5`.
  - Slow (`@pytest.mark.slow`), with the old harness's built prefix `~/kfp_check/builds/new` and its conditions
    table, both read-only:
    - `test_normal_job` (20 events): exit 0; `KFPCHECK_LIB <prefix>/lib/libkfparticle_sphenix.so` and `Finished`
      in the log; `perf.txt` has `kfp_s`, `mem_peak_bytes` and `other_load`;
    - `test_timeout_job`: `timeout=20` gives 124, `no_leftovers()`, and no `ctmp-*` left;
    - `test_memory_cap`: `mem_max="300M"` gives non-zero, no `Finished`, the failed scope forgotten;
    - `test_symlink_in_output_refuses`: a symlink planted in the output during the job gives 3, and the decoy
      target is unchanged.
- [ ] **Step 2: Run, expect FAIL.** **Step 3: Implement.** **Step 4: Run fast and slow, expect PASS** (ledger the
  slow run times).
- [ ] **Step 5: Stage.**

### Task 5: `lifetime.py`, `cli.py` check arguments and preflight, and the interrupt tests

**Files:** Create `kfpcheck/lifetime.py`, `kfpcheck/cli.py`, `kfpcheck/tests/test_cli.py`,
`kfpcheck/tests/test_lifetime.py`, `kfpcheck/tests/sleeper.py` (a test check: it takes the lock, makes a RAM
folder, runs a 300 s scope)

**Interfaces:**
- Produces:
  - `lifetime.guarded(body: Callable[[], int]) -> int`, which runs a check:
    1. it installs TERM, INT and HUP handlers that raise `SystemExit(143 / 130 / 129)`;
    2. it sweeps orphan scopes, printing `preflight: stopped leftover scopes of an ended check: <names>` when any
       were found;
    3. it runs `body`;
    4. in `finally`, it stops this pid's scopes and, if the lock was held, removes this check's RAM folders (`run`,
       `host`, `stage`, `src-*`, `macros-*`, `ctmp-*`, `build-*`; real folders only, never following a link) and
       releases the lock.
  - `cli.main(argv) -> int`. Its subcommand `check` takes `--events N`, `--offline`, `--refresh`, `--no-scenarios`
    and `--base SHA`, with the old messages: `FAIL args: --events needs a positive whole number`, `FAIL args:
    --base needs a commit sha (7-40 hex digits)`, `FAIL args: --offline and --refresh exclude each other`. Its
    preflight covers:
    - the lock (`FAIL preflight: another check is running`);
    - 20 GB free (the smaller of `~` and `/mnt/c`);
    - the DST, CSV and SIF readable, with the old messages;
    - `run` folder `WORK/runs/<YYYYmmdd-HHMMSS>`, keeping the last 10.

    After the preflight it prints `FAIL not ported: the stages after preflight come in plan 3b` and exits 1. The
    VS Code tasks keep calling the old harness until cutover.

- [ ] **Step 1: Failing tests:**
  - Fast:
    - `test_args`: each bad argument gives its exact line and exit 1.
    - `test_lock_busy`: with `Lock()` held in a child, `check` prints the busy line, exits 1, and leaves a planted
      `SHM/run/marker` untouched.
    - `test_lock_not_inherited`: start `sleeper.py`, wait for its scope, `kill -9` it. A new `Lock()` succeeds at
      once, `sweep_orphans()` returns the sleeper's scope, and nothing is active afterwards.
  - Slow:
    - `test_signals_clean_up` (parametrized TERM, INT, HUP): start `sleeper.py`, wait for its scope, and send the
      signal. Within 30 s it exits 143, 130 or 129; no `kfpcheck-<pid>-*` unit is left; no RAM folder of it is
      left; the lock is free.
    - Windows suite, `tests/test_kfpcheck_wsl.py::test_hup_by_killing_wsl_exe`: start
      `wsl.exe -d Ubuntu --cd <dev-tools> -- python3 kfpcheck/tests/sleeper.py` from Windows, wait for the scope
      (poll `wsl.exe -- systemctl --user list-units 'kfpcheck-*'`), and kill the `wsl.exe` process. Within 30 s the
      same three assertions hold.
- [ ] **Step 2: Run, expect FAIL.** **Step 3: Implement.** **Step 4: Run, expect PASS.**
- [ ] **Step 5: Write `docs/how-it-works/kfpcheck-lifetime.md`** for a reader new to systemd scopes and signals:
  - what a scope is, and why each job gets one;
  - why `start_new_session`;
  - what TERM, INT and HUP are, and which one VS Code sends;
  - how one `finally` cleans up;
  - why the lock can't leak to a job any more;
  - what `kill -9` leaves, and how the next check sweeps it;
  - side by side with the old harness.
- [ ] **Step 6: Stage.** Then the walkthrough with Brent: start the sleeper from a VS Code terminal, stop it with the
  trash-can button, and watch the leftovers check come back empty.
