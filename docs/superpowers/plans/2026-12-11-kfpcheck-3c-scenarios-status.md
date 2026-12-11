# kfpcheck 3c: failure scenarios and status — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** the check runs the 6 failure scenarios on the working-tree build as a graded stage, and
`python3 -m kfpcheck status` tells Brent what is running, how the last check ended, which builds are cached and
which releases he could pin.

**Architecture:** On top of 3b.
- `scenarios.py` reads the `.expect` files, runs each scenario through `jobs.run_side` with a new `scenario`
  keyword, and checks every expectation.
- `check.stage_scenarios` replaces the "not ported yet" line.
- `status.py` only reads: it never takes the lock, sweeps scopes or touches the RAM area.
- A check now also writes its stage lines to `runs/<ts>/check.log`, so `status` can show how the last one ended.

**3d is folded in as Task 4** (Brent, 2026-12-11): `install.py`, tested with stand-ins only. The one supervised
real run on this machine is Brent's: he runs it himself, in a terminal where sudo can ask for his password. Parity
and cutover remain plan 3e (they need Brent's yes).

**Tech Stack:** Python 3.14 stdlib, pytest; systemd user scopes, apptainer, the sPHENIX stack from CVMFS (as 3b).

**Spec:** `docs/superpowers/specs/2026-12-10-devtools-migration-design.md` (Part 3: `scenarios.py`, `status.py`).
**Behaviour reference:** the old harness, `../coresoftware/Claude outputs/kfp_check/`:
- `lib/scenarios.sh`, the `scenarios/` folder (not `scenarios/parser/`), `check.sh` lines 229–239;
- `setup/status.sh`, `list_jobs.sh`, `show_log.sh`, `list_builds.sh`;
- `tests/test_scenarios.sh` is the list of fast cases to carry over (kept features only).

## Global Constraints

- Everything in 3a's and 3b's Global Constraints holds:
  - side by side, with the old lock;
  - messages `stage: text` / `FAIL <stage>: <reason> (log: <path>)`;
  - exit codes 0/3/1;
  - the fast WSL suite stays under 30 s, with its time ledgered per task;
  - no private values in tracked files;
  - no commits by Claude.
- **Scenario files** are copied unchanged from the old `scenarios/` into `kfpcheck/scenarios/`:
  `common.C` and `01`–`05b` (`.C` and `.expect`). The `.expect` format is unchanged:
  - one `key=value` per line; `#` lines and empty lines are skipped; a trailing `\r` is stripped;
  - the keys are `exit`, `contains`, `lacks`, `absent`, `present`, `events`, `same_as` and `nevents`;
  - `nevents` (default 20) is how many events the job runs.
- **Scenario messages**, with the old texts:
  - `scenarios: <p>/<n> ok` when all hold;
  - otherwise one line per broken expectation, indented two spaces: `failed <name>: <why>`. Then
    `FAIL scenarios: <p>/<n> ok, <names, sorted, space-separated> failed (log: <run>)`;
  - the reasons are the old ones: `scenario file not loaded`, `job exited <rc>, expected <v>`,
    `log lacks "<v>"`, `log has "<v>"`, `output <v> written`, `no output <v> written`,
    `<n> events processed, expected <v>`, `output differs from <v> (log: <path>)`, `unknown expectation <key>`,
    `job processes left running`, `did not load the new build's KFParticle library`.
- **Scenarios run on the new build only** (`build.NEW_PREFIX`), as job `scenario-<name>`, after perf and before
  history. Each job's log is copied to `run/scenario-<name>.log`.
- **Dropped:** the parser scenarios and `--parser-scenarios` (spec); the CVMFS config dump and the container list
  in status (install shows the config; the check uses one fixed image); the `available.txt` file, since nothing
  reads it: `status` prints the releases instead.

## Review Focus

1. **A scenario that failed to load must never hold.** `Fun4All_HF.C` prints `KFPCHECK_SCENARIO loaded` only when
   both the load and the call worked. Without that line, every expectation could still pass on the default macro.
   Task 2 `test_not_loaded_fails` covers this.
2. **`KFPCHECK_SCENARIO` left in Brent's shell would silently change the base and new jobs.** `run_side` copies
   `os.environ`. The old `check.sh` unset the variable first. Task 1 `test_scenario_env_scrubbed` covers this.
3. **`same_as` naming a scenario that did not run, or whose output is gone,** must fail, never pass by default.
   Task 2 `test_same_as_missing_output_fails` covers this.
4. **An empty or missing scenario folder** (a packaging slip) would give `0/0 ok`, a silent pass. Instead it is
   `FAIL scenarios: no scenarios found in <dir>`. Task 2 `test_no_scenarios_found_fails` covers this.
5. **`status` while a check runs** must leave that check alone: no lock taken (not even briefly, or a check
   starting at that moment would be refused), no scope stopped, no RAM folder removed. Task 3
   `test_status_leaves_running_check_alone` covers this.

---

### Task 1: scenario files and `run_side(scenario=…)`

**Files:**
- Create: `kfpcheck/scenarios/` (the copies named in the Global Constraints).
- Modify: `kfpcheck/jobs.py` (`run_side`).
- Test: `kfpcheck/tests/test_jobs.py`.

**Interfaces:**
- Produces:
  - `config.SCENARIOS = PACKAGE / "scenarios"`;
  - `jobs.run_side(name, prefix, nevents, conditions, *, macros=None, mem_max="3200M", timeout=None,
    scenario: Path | None = None) -> int`.
- With `scenario`, every `*.C` of `scenario.parent` is copied into the job's macro folder next to the macros, and
  the job's env gets `KFPCHECK_SCENARIO=<macro folder>/<scenario.name>`. Without it, the env has no
  `KFPCHECK_SCENARIO`, even if the caller's environment has one.

- [ ] **Step 1: Failing tests.** Fast. `in_container` is monkeypatched to record its `env`, and the macro folder's
  file names at call time, then return 0. `config.load` is monkeypatched to a config whose DST and kappa CSV are in
  one tmp folder.
  - `test_scenario_env_scrubbed`: with `KFPCHECK_SCENARIO=/x/evil.C` set through monkeypatch.setenv, a plain
    `run_side` passes an env with no `KFPCHECK_SCENARIO` key.
  - `test_scenario_file_copied`: `run_side(..., scenario=config.SCENARIOS / "01-empty-descriptor.C")` passes
    `KFPCHECK_SCENARIO` ending `/macros-<name>/01-empty-descriptor.C`. At call time that folder holds
    `Fun4All_HF.C`, `common.C` and `01-empty-descriptor.C`.
- [ ] **Step 2: Run, expect FAIL.** **Step 3: Implement**, and copy the files. Check that
  `diff -r <old>/scenarios kfpcheck/scenarios` shows only `Only in <old>/scenarios: parser`. **Step 4: Run** the
  fast suite, expect PASS.
- [ ] **Step 5: Stage.**

### Task 2: `scenarios.py` and the scenarios stage

**Files:**
- Create: `kfpcheck/scenarios.py`, `kfpcheck/tests/test_scenarios.py`.
- Modify:
  - `kfpcheck/check.py`: `stage_scenarios` in place of the "not ported yet" line;
  - `docs/how-it-works/kfpcheck-check.md`: the scenarios stage, what each `.expect` key means, and how to add a
    scenario.
- Test: `kfpcheck/tests/test_scenarios.py`, `kfpcheck/tests/test_check.py`.

**Interfaces:**
- Consumes `jobs.run_side(..., scenario=)`, `jobs.no_leftovers()`, `compare.compare(a, b, log) -> Compared`
  (status 0 means identical), `compare.LIB`, `build.NEW_PREFIX`, `config.SCENARIOS`.
- Produces:
  - `read_expect(path: Path) -> list[tuple[str, str]]`: the `(key, value)` pairs in file order;
  - `nevents(expect) -> int`: 20 by default;
  - `check_one(name: str, out: Path, rc: int, expect, run: Path) -> list[str]`: the `failed <name>: <why>`
    lines, empty when everything holds. For `same_as=<other>` it compares `SHM/run/scenario-<other>` with `out`,
    logging to `run/compare-<name>-<other>.log`. A missing folder gives `output differs from <other> (log: …)`
    with the log saying the folder is missing;
  - `run_all(prefix: Path, table: Path, run: Path, folder: Path = config.SCENARIOS) -> tuple[int, int, list[str]]`:
    every `<folder>/*.expect` in sorted order, each name passing `jobs.valid_name` → `(ok, n, failure lines)`. It
    adds the leftover-process and library checks to each scenario's own lines. A failure in one scenario never
    stops the next;
  - `check.stage_scenarios(prefix: Path, table: Path, run: Path) -> None`: says the stage line or raises `Fail`;
    `n == 0` raises `Fail("scenarios", f"no scenarios found in {folder}")`.

- [ ] **Step 1: Failing tests.**
  - Fast: hand-made `out` folders with a `job.log`, as in the old `test_scenarios.sh`. Each passes and fails once:
    - `test_present_and_lacks` (ported);
    - `test_exit`;
    - `test_contains`;
    - `test_absent`;
    - `test_events` (counts `Fun4AllServer::run - processing event` lines);
    - `test_unknown_key`;
    - `test_crlf_expect_file`;
    - `test_not_loaded_fails` (every other expectation holds, the `loaded` line is missing → exactly
      `["failed zz: scenario file not loaded"]`);
    - `test_same_as_missing_output_fails`.
  - Fast `run_all`, with `jobs.run_side` monkeypatched to write per-name logs:
    - `test_run_all_counts`: 3 scenarios, one broken → `(2, 3, [...])`, and the third still ran;
    - `test_wrong_library_fails`;
    - `test_leftovers_fail` (`no_leftovers` monkeypatched False);
    - `test_no_scenarios_found_fails` (an empty folder through `stage_scenarios`).
  - Fast in `test_check.py`:
    - `test_scenario_failure_gives_fail`: the stage raises → exit 1, the indented detail lines before the
      `FAIL scenarios:` line, no `PASS`;
    - `test_no_scenarios_skips`: `--no-scenarios` → no `scenarios:` line at all.
  - Slow `test_real_scenarios`: `run_all` on the new build gives `(6, 6, [])`. It reuses the 3b slow fixture's new
    build, per 3b Ruling 20. Then, with a tmp copy of the folder where `01`'s `contains=` is edited, exactly
    `failed 01-empty-descriptor: log lacks "<edited text>"`. Ledger the time.
- [ ] **Step 2: FAIL. Step 3: Implement. Step 4: PASS** (ledger the fast-suite time).
- [ ] **Step 5: The note** (the section named above).
- [ ] **Step 6: Stage.**

### Task 3: `check.log` and `kfpcheck status`

**Files:**
- Create: `kfpcheck/status.py`, `kfpcheck/tests/test_status.py`.
- Modify:
  - `kfpcheck/lifetime.py`: `_say` also appends to a log file;
  - `kfpcheck/cli.py`: `check` sets that log to `run/check.log` right after preflight; the `status` command;
    the usage line `(use: check, status, refresh-conditions)`;
  - `kfpcheck/config.py`: `STACK = Path("/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0")`, with `SETUP` derived
    from it;
  - `docs/how-it-works/kfpcheck-check.md`: a short `status` section.
- Test: `kfpcheck/tests/test_status.py`, `kfpcheck/tests/test_cli.py`.

**Interfaces:**
- Produces:
  - `lifetime.log_to(path: Path | None) -> None`: from then on, `_say` appends each line to `path` as well. A write
    error there is ignored, as the print's is;
  - `status.report() -> list[str]`: the lines below;
  - `cli.main(["status"]) -> 0`. It runs outside `lifetime.guarded`, and extra arguments give
    `FAIL args: status takes no arguments`.
- `report()` lines, in order:
  - `setup: <cvmfs2 --version first line>, <apptainer --version>, /cvmfs/sphenix.sdcc.bnl.gov mounted` (or
    `NOT mounted`). A missing tool shows as `cvmfs2 missing` / `apptainer missing`;
  - `running: no check` or `running: a check holds the lock (pid <p>)`. The pid is read from `/proc/locks` by the
    lock file's inode, and the lock is never taken. Then `scopes: none` or the active `kfpcheck-*` unit names,
    and `job processes: none` or their count and pids (the old `list_jobs.sh` pattern);
  - `last run: <runs/ts>: <last line of its check.log>`. Or `last run: <runs/ts>: no check.log` for a run from
    before this change or one stopped early. Or `last run: none`;
  - `builds:` one line per folder in `WORK/builds`: name, `complete`/`incomplete` (a base needs `build.DONE`, new
    needs `build.LIB`), its size by `cli.human`, and its age in days;
  - `releases: pinned <release> (<complete|incomplete|missing>), newest complete: <last 5 complete ana.N in
    STACK/release, version-sorted>`. A release counts as complete when it has `lib64`.

- [ ] **Step 1: Failing tests.**
  - Fast `test_status.py`, with `config.WORK`, `config.STACK` and `config.OLD_LOCK` monkeypatched to tmp folders,
    `jobs._systemctl` to a canned listing, and a fake `pgrep`:
    - `test_status_leaves_running_check_alone`: a `Lock` held by the test; a fake `SHM` with a `run/` folder.
      `report()` says `a check holds the lock (pid <os.getpid()>)`, the test's lock is still held, `run/` still
      exists, and `_systemctl` was called only with `list-units`;
    - `test_no_check_running`;
    - `test_last_run_line`: two run folders, and the newest's `check.log` ends `PASS …` → that line;
    - `test_last_run_without_log`;
    - `test_builds_complete_and_incomplete`;
    - `test_releases`: `ana.10`, `ana.9` (no `lib64`), `ana.11` → version order, ana.9 left out, and the pin
      marked.
  - Fast `test_cli.py`:
    - `test_check_writes_check_log`: preflight and stages faked; every printed line is also in `run/check.log`;
    - `test_status_takes_no_args`;
    - `test_unknown_command_lists_status`.
  - Slow `test_status_real`: `python3 -m kfpcheck status` on this machine exits 0. Its `setup:` line says
    `mounted`, and it prints the five line kinds.
- [ ] **Step 2: FAIL. Step 3: Implement. Step 4: PASS** (ledger the fast-suite time).
- [ ] **Step 5: The note** (the status section).
- [ ] **Step 6: Stage.**

### Task 4: `kfpcheck install` (was plan 3d)

**Behaviour reference:** the old `setup/install_wsl.sh` and `setup/verify_key.sh`.

**Global Constraints for this task:**
- **Private config:** two new keys.
  - `KFPCHECK_CVMFS_KEY`: the path of the repository key, kept in the private work folder
    (`~/kfpcheck/keys/sphenix.sdcc.bnl.gov.pub`);
  - `KFPCHECK_CVMFS_SERVER`: the server URL with `@fqrn@`, as written to `CVMFS_SERVER_URL`. The whitelist is
    `<server with @fqrn@ → sphenix.sdcc.bnl.gov>/.cvmfswhitelist`.

  `config.example.toml` gets placeholders, and the privacy test gains both keys.
- **Pinned downloads,** copied from the old installer, verified with `hashlib.sha256` before any install:
  - Apptainer 1.6.0, the trixie and plain hashes;
  - the CVMFS release package URL and its hash.

  A mismatch is `FAIL install: checksum mismatch for <url>: not installing`.
- **The desired CVMFS files,** with the old contents:
  - `/etc/cvmfs/keys/sdcc.bnl.gov/sphenix.sdcc.bnl.gov.pub` (the key, mode 644);
  - `/etc/cvmfs/config.d/sphenix.sdcc.bnl.gov.conf` (`CVMFS_SERVER_URL`, `CVMFS_PUBLIC_KEY`);
  - `/etc/cvmfs/default.local` (`CVMFS_REPOSITORIES`, `CVMFS_CLIENT_PROFILE=single`, `CVMFS_HTTP_PROXY=DIRECT`,
    `CVMFS_QUOTA_LIMIT=8000`).
- **Changes nothing on a set-up machine.** Every step is first planned by reading only. A file whose content is
  already the desired one is `unchanged`. `cvmfs_config setup` runs only after a file changed, and autofs is
  enabled only when it is not active. When nothing needs changing, the installer never calls `sudo`, `apt-get`
  or `dpkg`, and prints `install: nothing to change`.
- **Every outside command goes through one runner,** `install.sh(argv) -> CompletedProcess`, and every root write
  goes through `sudo install -D -m 644 <staged file> <dest>`. The `/etc/cvmfs` root is the module constant `ETC`.
  So the tests use stand-ins on PATH (`sudo` that runs its arguments, and recording `apt-get`, `dpkg`,
  `cvmfs_config`, `systemctl`), a tmp `ETC`, and a fake `fetch(url) -> bytes`.
- **Lines:** `install: <step>: <what happened>`, with the steps `key`, `cvmfs client`, `cvmfs config`, `mount`,
  `apptainer`, `releases` (the `status` releases line).
- **Download folder:** downloads are staged under `~/kfpcheck/install-tmp` (mode 700) and removed in `finally`.

**Files:**
- Create: `kfpcheck/install.py`, `kfpcheck/tests/test_install.py`, `docs/how-it-works/kfpcheck-install.md`.
- Modify:
  - `kfpcheck/config.py` and `hooks/devtools_config.py`: the two keys;
  - `config.example.toml`;
  - `kfpcheck/cli.py`: the `install` command (no arguments, outside `guarded`, not under the lock);
  - `kfpcheck/tests/test_privacy.py`.

**Interfaces:**
- Consumes `status.report`'s releases line (Task 3), `config.load`.
- Produces:
  - `verify_key(key: Path, whitelist: bytes) -> str`: the `RESULT:` text. It raises `InstallError` unless the
    body's sha1 equals the hash line and `openssl pkeyutl -verifyrecover` with the key gives that hash (the old
    algorithm);
  - `desired_files(cfg) -> dict[Path, bytes]`;
  - `plan(cfg) -> list[str]`: the steps that need a change, from reading only;
  - `install(cfg, fetch=urllib_fetch) -> int`;
  - `cli.main(["install"])`.

- [ ] **Step 1: Failing tests** (fast, stand-ins only):
  - `test_verify_key_good`: a key pair made with `openssl genpkey` in tmp, and a whitelist signed with
    `openssl pkeyutl -sign` → ok;
  - `test_verify_key_bad`: three cases, each giving its old `RESULT:` reason: a tampered body; another key; no
    `--` line;
  - `test_checksum_mismatch_installs_nothing`: `fetch` returns other bytes → FAIL, and no `dpkg` or `apt-get
    install` was recorded;
  - `test_fresh_machine`: no `cvmfs2` or `apptainer` on PATH, and an empty `ETC` → the three files are written
    with the desired contents, `cvmfs_config setup` ran once, and the apptainer flavour matches the stand-in
    glibc version;
  - `test_installed_machine_changes_nothing`: the tools on PATH, `ETC` holding the desired files, autofs active →
    no `sudo` call at all, the files' mtimes unchanged, and `install: nothing to change`;
  - `test_one_file_differs`: only `default.local` differs → only that file is rewritten, then `cvmfs_config setup`;
  - `test_missing_key_config`: `FAIL install: set KFPCHECK_CVMFS_KEY in config.local.toml`;
  - `test_noble_fallback`: the stand-in `apt-cache` reports no candidate → the sources line is switched to
    `noble-prod` before the cvmfs install;
  - the privacy test covers the two new keys.
- [ ] **Step 2: FAIL. Step 3: Implement.** Copy the old key to `~/kfpcheck/keys/`, and add both keys to the
  git-ignored `config.local.toml`, with the old installer's values. **Step 4: PASS** (ledger the fast-suite time).
  Then a read-only look at the real machine: `python3 -c "from kfpcheck import install, config;
  print(install.plan(config.load()))"` in WSL. Expected: `[]` (this machine is set up).
- [ ] **Step 5: The note** `docs/how-it-works/kfpcheck-install.md`: what it installs; why every download is
  pinned; how to move a pin; the key check; that a re-run changes nothing.
- [ ] **Step 6: Stage.** The supervised real run is listed for Brent in the final message, with the command.
