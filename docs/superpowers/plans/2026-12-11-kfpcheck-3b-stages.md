# kfpcheck 3b: the check's stages — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `python3 -m kfpcheck check` runs a whole check after preflight: conditions, base and new builds, both jobs,
the completeness gate, the nTuple comparison, perf and physics grading with the CPU repeat, the history row and the
verdict, with the old harness's messages and exit codes (0 PASS, 3 CHANGED, 1 FAIL).

**Architecture:** On top of 3a (`config`, `lock`, `jobs`, `lifetime`, `cli`). The new pieces are:
- `repo.py`: git through Windows `git.exe`;
- `build.py`;
- `conditions.py`;
- `compare.py`: the gate, the guard, the compare and physics macros, coverage;
- `verdict.py`: grading, history and the verdict;
- `check.py`: the stage sequence `cli.check` calls after preflight.

Every ROOT or build run goes through one new helper, `jobs.in_container`. The macros and container scripts move
into `kfpcheck/macros/` and `kfpcheck/container/`.

**Tech Stack:** Python 3.14 stdlib, pytest; systemd user scopes, apptainer, the sPHENIX stack from CVMFS (as 3a).

**Spec:** `docs/superpowers/specs/2026-12-10-devtools-migration-design.md` (Part 3). **Behaviour reference:** the old
harness, `../coresoftware/Claude outputs/kfp_check/` — `check.sh` from line 101 on, `lib/build.sh`,
`lib/conditions.sh`, `lib/compare.sh`, `lib/perf.sh`, `lib/gate.sh`; its tests `tests/test_build.sh`,
`test_conditions.sh`, `test_gate.sh`, `test_perf.sh` are the list of fast cases to carry over (one pytest case per
old case, kept features only).

## Global Constraints

- Everything in 3a's Global Constraints holds: side by side, the old lock, scope flags, bind allow-list, output
  safety, messages `stage: text` / `FAIL <stage>: <reason>` (with ` (log: <path>)` when there is one), exit 0/3/1,
  fast WSL suite under 30 s with its time ledgered per task, standard pieces only, no commits by Claude.
- **Paths:**
  - the checkout is `config.REPO = PACKAGE.parent.parent / "coresoftware"` (the side-by-side contract of Part 1);
  - the package is `offline/packages/KFParticle_sPHENIX`;
  - builds go to `WORK/builds/base-<release>-<sha>` and `WORK/builds/new`;
  - the conditions table is `WORK/conditions/newcdbtag_<timestamp>_<release>.txt`;
  - the history is `WORK/perf_history.csv`;
  - run logs go to `WORK/runs/<ts>/`.
- **Git** runs as `git.exe --no-optional-locks -C <wslpath -w REPO> …` and is read-only. It strips `\r` from output.
  The upstream ref is `refs/remotes/upstream/master`.
- **Private (config.local.toml only), new keys:**
  - `KFPCHECK_CDB_TIMESTAMP` (the CDB timestamp, which is a run number);
  - `KFPCHECK_PROXY_PORT` (the loopback SOCKS port of the conditions tunnel);
  - `KFPCHECK_TUNNEL_HINT` (the text telling Brent how to start the tunnel).

  No run number, host, port or ssh command appears in a tracked file. `config.example.toml` gets placeholders. The
  copied `Fun4All_HF.C` has its default `inputDST` (lines 115–116 of the old one, which carry a run number)
  replaced by `""`; the job always passes the DST.
- **Thresholds** (from `lib/perf.sh`):
  - CPU 10 %, memory 5 %, yield 2 %, mass error and fit width 2 %;
  - other machine load above 0.5 cores makes the timing unreliable.
- **Memory is graded only at `MEM_MIN_EVENTS = 989`** (the full DST). The only measurement is a 50-event run that
  swung 8.6 % against a full run that did not; nothing in between was measured, so only full runs grade memory.
  Below that, perf prints `memory not graded under 989 events`.
- **Conditions:**
  - the table is used if younger than 7 days, or with `--offline`;
  - it is refreshed through the tunnel when old, missing or `--refresh`;
  - a stale table is used with a warning when the tunnel is down;
  - an exposed proxy (any listener on the port that is not 127.0.0.1 or ::1) is a FAIL before anything is dumped;
  - a dump replaces the table only with a valid file;
  - every line must be `<key> <path>`, with the path under `/cvmfs/sphenix.sdcc.bnl.gov/calibrations/` and no `..`.
- **Dropped by the spec, not ported:** online jobs (exit 5), memcheck, the parser scenarios, the disk-write
  accounting (the free-space line stays). The scenarios stage arrives in 3c. Until then, without
  `--no-scenarios`, the check prints `scenarios: not ported yet (plan 3c)`, and that line is not graded.

## Review Focus

1. **An all-clear that wasn't earned** (a side's `perf.txt` missing, the event count short, no `KFPPHYS_DONE` in
   the compare log, a skipped stage) must never print PASS. Task 7 `test_no_unearned_pass` covers this.
2. **A working tree with a symlink, CRLF files or untracked files in the package:**
   - a symlink is a `FAIL build new`;
   - CRLF is normalized;
   - untracked files are built.

   Task 2 covers this.
3. **The conditions proxy listening beyond loopback, or a dump that fails half-way:** FAIL before any dump, and the
   old table survives. Task 4 covers this.
4. **A noisy CPU:**
   - a CPU flag the repeat doesn't confirm is dropped, and the verdict line says so;
   - a busy machine makes CPU ungraded ("unreliable").

   Task 6 covers this.
5. **A failed build:**
   - it leaves no prefix, so a half build is never "cached";
   - pruning keeps the current base and the one in use, and never touches `~/kfp_check`.

   Task 3 covers this.

---

### Task 1: macros, container scripts, config keys, `jobs.in_container`

**Files:**
- Create:
  - `kfpcheck/macros/`: copies of the old `reference/Fun4All_HF.C` (scrubbed as above), `HF_selections.C`,
    `compareKFPBuilds.C`, `physicsSummary.C`, `channels.txt`, `dump_conditions.C`;
  - `kfpcheck/container/`: copies of the old `stack/build_kfp.sh`, `run_root.sh`, `dump_conditions.sh`, unchanged;
  - `kfpcheck/tests/test_privacy.py`.
- Modify:
  - `kfpcheck/config.py`: the `REPO`, `PKG` and `MACROS` constants, and the new keys as `Config` fields
    `cdb_timestamp: int | None`, `proxy_port: int | None`, `tunnel_hint: str`; `load` refuses a non-numeric
    timestamp or a port outside 1–65535 with `ConfigError`;
  - `hooks/devtools_config.py`: KEYS;
  - `config.example.toml`;
  - `kfpcheck/jobs.py`;
  - `kfpcheck/cli.py`: `Fail` moves to a new `kfpcheck/errors.py` (cli imports it), so the stage modules can
    raise it without importing `cli`.
- Test: `kfpcheck/tests/test_jobs.py`.

**Interfaces:**
- Produces:
  - `jobs.in_container(name, seconds, binds, script, args, *, log: Path, env=None, mem_max=None, kill_after=15) ->
    int`. It makes a fresh `SHM/ctmp-*`, runs `scoped(name, …, container_argv(binds, ctmp, script, args), stdout=log
    file)`, and removes the ctmp in `finally`. It returns the exit code (124 on a timeout).
  - `run_side` uses `in_container`, and its `macros` keyword defaults to `config.MACROS`.

- [ ] **Step 1: Failing tests.**
  - `test_in_container_cleans_ctmp`, fast: `in_container` with `config.SIF` monkeypatched to a fake `apptainer` on
    PATH (a script that records its argv and exits 7) returns 7, leaves no `ctmp-*`, and the recorded argv ends
    `… bash <script> <args>`;
  - `test_keys_validated`: timestamp `"abc"` and port `70000` raise `ConfigError`;
  - `test_no_private_values` (`test_privacy.py`): for each non-empty private value in the real
    `config.local.toml` (the DST path, its file name and the run number in it, the kappa CSV path, the timestamp,
    the tunnel hint), no file in `git ls-files` of dev-tools contains it. It skips when no config.local.toml
    exists.
- [ ] **Step 2: Run, expect FAIL.** **Step 3: Implement.** Copy the files; `grep -c 00079516 kfpcheck/macros/*`
  gives 0. **Step 4: Run** the fast suite and `test_jobs.py -m slow -k normal`, expect PASS.
- [ ] **Step 5: Stage.**

### Task 2: `repo.py`, the two revisions

**Files:**
- Create: `kfpcheck/repo.py`.
- Test: `kfpcheck/tests/test_repo.py`.

**Interfaces:**
- Produces:
  - `git(*args) -> str`, which raises `RepoError` on a non-zero exit;
  - `base_sha(override: str | None) -> str`, the full SHA of the override, or the merge-base of HEAD and upstream;
  - `upstream_fresh() -> bool | None`: `ls-remote upstream refs/heads/master` with a 20 s timeout against the local
    ref. It returns `None` when there is no answer.
  - `changed_files(sha) -> int`, counting tracked diffs plus untracked files in the package;
  - `export_base(sha, dest)`: `git archive` of the package, extracted with `tarfile` (`filter="data"`), stripped of
    its 3 leading path parts; it refuses any link;
  - `export_new(dest, src=None)`: the working tree's package, or `src` (`KFPCHECK_NEW_SRC`, which must be a folder
    inside `WORK`), copied with `symlinks=True`; it refuses any link;
  - both exports strip `\r` at line ends in every file, and raise `RepoError` on a link.

- [ ] **Step 1: Failing tests.** These run fast in a throwaway git repo built in `tmp_path` that has a package
  folder at the same relative path:
  - `REPO` is monkeypatched;
  - `git.exe` is swapped for `git` through a module constant `GIT`.

  The tests:
  - `test_export_new_includes_untracked_and_normalizes_crlf`;
  - `test_export_rejects_symlink` (in the tree, and in the archive);
  - `test_base_sha_override_and_merge_base`;
  - `test_changed_files_counts_untracked`.

  One more test runs slow against the real checkout through `git.exe`: `test_real_checkout_export`.
- [ ] **Step 2: FAIL. Step 3: Implement. Step 4: PASS. Step 5: Stage.**

### Task 3: `build.py`

**Files:**
- Create: `kfpcheck/build.py`.
- Test: `kfpcheck/tests/test_build.py`.

**Interfaces:**
- Consumes `repo.export_base`, `repo.base_sha`, `jobs.in_container`, `jobs.shmdir`.
- Produces:
  - `base_prefix(sha) -> Path` and `NEW_PREFIX`;
  - `build(src, prefix, log) -> bool`:
    - it removes `prefix`, then runs `build_kfp.sh` in the scope `build-<prefix name with dots → _>` for 1800 s;
    - its binds are `rw` src, `rw` `SHM/build-<name>`, `rw` prefix, and `ro` `kfpcheck/container`, with make -j4;
    - it returns True only if `prefix/lib/libkfparticle_sphenix.so` exists; otherwise it removes `prefix`.
  - `ensure_base(sha, log) -> str` returns `"cached"` or `"built <N>s"`, and raises `BuildError` on failure;
  - `prune_bases(in_use: Path | None)` keeps the current merge-base's build and `in_use`, and removes the others
    under `WORK/builds/base-*` only. It removes nothing when the merge-base can't be resolved.

- [ ] **Step 1: Failing tests.**
  - Fast, with `in_container` monkeypatched:
    - `test_failed_build_leaves_no_prefix`;
    - `test_cached_base_not_rebuilt`;
    - `test_prune_keeps_current_and_in_use`: it plants `~/kfp_check`-like folders outside `WORK` and checks they
      survive;
    - `test_unresolvable_base_prunes_nothing`.
  - Slow:
    - `test_build_working_tree` installs the library;
    - `test_broken_source_fails` uses a copy with one `.cc` emptied, and leaves no prefix.
- [ ] **Step 2: FAIL. Step 3: Implement. Step 4: PASS** (ledger the slow times). **Step 5: Stage.**

### Task 4: `conditions.py` and `kfpcheck refresh-conditions`

**Files:**
- Create: `kfpcheck/conditions.py`.
- Modify: `kfpcheck/cli.py`, adding the subcommand `refresh-conditions`, which takes the lock, refreshes, and prints
  `conditions: table refreshed through the tunnel` or a FAIL.
- Test: `kfpcheck/tests/test_conditions.py`.

**Interfaces:**
- Consumes `jobs.in_container`, `config.load()`.
- Produces:
  - `table_path() -> Path`;
  - `proxy_state(ss_lines: str | None = None) -> "loopback" | "exposed" | "none"`. With `None`, it runs
    `ss -ltnH "sport = :<port>"`.
  - `validate(path) -> str | None`, the reason a table is bad, or None;
  - `age_days(path) -> int`;
  - `plan(offline: bool, refresh: bool) -> "use" | "refresh" | "stale"`. It raises `errors.Fail("conditions", …)`,
    whose tunnel messages end with `config.tunnel_hint`;
  - `dump(out, log) -> bool`:
    - it runs `dump_conditions.sh` in the scope `conditions-dump` for 1200 s;
    - the env is `ALL_PROXY`, `HTTPS_PROXY` and `https_proxy` set to `socks5h://127.0.0.1:<port>`, with
      `NO_PROXY=localhost,127.0.0.1`;
    - it validates the result, then makes it the table with `os.replace`;
    - a failure leaves the old table unchanged.

- [ ] **Step 1: Failing tests (all fast):**
  - the `plan` cases of the old `test_conditions.sh`;
  - `test_exposed_proxy_fails_before_dump`, with `0.0.0.0:<port>` and `*:<port>`;
  - `test_failed_dump_keeps_table` and `test_invalid_dump_keeps_table` (fake `in_container`);
  - the `validate` cases: a path outside the calibrations area, `..`, an extra field, no payload lines.

  The real dump runs only when the tunnel is up: the slow `test_real_dump` skips otherwise, and says so.
- [ ] **Step 2: FAIL. Step 3: Implement. Step 4: PASS. Step 5: Stage.**

### Task 5: `compare.py`, the gate and the comparison

**Files:**
- Create:
  - `kfpcheck/compare.py`;
  - `kfpcheck/tests/macros/make_variant.C`, copied from the old `tests/make_variant.C`.
- Test: `kfpcheck/tests/test_compare.py`.

**Interfaces:**
- Produces:
  - `side_complete(side, dir, nevents, prefix) -> list[str]`, the reasons, as `kc_side_complete`. The event line
    is `Fun4AllServer::run - processing event`; the lib check requires `<prefix>/lib/libkfparticle_sphenix.so` as
    a prefix of the logged path.
  - `complete_gate(base_dir, new_dir, nevents, base_prefix, new_prefix) -> list[str]`;
  - `guard_outputs(base_dir, new_dir) -> str | None`;
  - `compare(base_dir, new_dir, log) -> Compared(status: 0|1|2, lines: list[str])`, with status as `kc_compare`.
    It runs the compare macro (`compareKFPBuilds.C+` with `DecayTree 20 base new`) in the scope `compare` for
    1200 s, and `physicsSummary.C` in the scope `physics` for 600 s. Both run through `run_root.sh` in
    `SHM/macros-compare`, and both write to the same log.
  - `parse_compare_log(text) -> Compared`, which does the pure parsing (`KFPCOMPARE`, `KFPCOMPARE_FAILED`,
    `KFPCOMPARE_DIFF`, `KFPPHYS_DONE`);
  - `coverage(base_dir) -> str`, which gives `untested channels: …` or `""`, read from `macros/channels.txt`.

- [ ] **Step 1: Failing tests.**
  - Fast:
    - the cases of the old `test_gate.sh` that are not about scenarios;
    - `parse_compare_log` cases: identical, differing, failed pairs, unpaired, `base_entries=0`, missing
      `KFPPHYS_DONE`, a malformed `KFPCOMPARE` line → 2.
  - Slow, on one 20-event output made once per module through `run_side`:
    - `test_compare_identical` (a side against a copy of itself) gives 0;
    - `test_compare_variant` (one nTuple changed with `make_variant.C`) gives 1 and lists that file;
    - `test_guard_missing_file` gives 1 with `… missing on new`.
- [ ] **Step 2: FAIL. Step 3: Implement. Step 4: PASS. Step 5: Stage.**

### Task 6: `verdict.py`, grading, history and the verdict

**Files:**
- Create: `kfpcheck/verdict.py`.
- Test: `kfpcheck/tests/test_verdict.py`.

**Interfaces:**
- Produces:
  - `read_perf(dir) -> dict[str, str]`;
  - `grade(base: dict, new: dict, phys: list[str], nevents: int) -> Grades`, with fields `flags: list[str]`,
    `notes: list[str]`, `improved: int`, `degraded: int`, `unreliable: bool` and `cpu_flag: str | None`.
    It does exactly what `kc_perf_flags` does: the same line texts, and a channel that errors counts as degraded.
    It adds the memory rule of the Global Constraints.
  - `confirm_cpu(first: Grades, repeat: Grades) -> Grades`. When the repeat agrees in direction, it adds
    `cpu confirmed by the repeat: …`. Otherwise it drops the flag, subtracts it from its count, and notes
    `cpu change not confirmed by the repeat (…), dropped: …`.
  - `history_row(…) -> str` and `append_history(path, row)`, with the header and columns of the old CSV;
  - `verdict(changed, g: Grades, dropped: bool, label) -> tuple[str, int]`, the line and the exit code (0 or 3), as
    `kc_verdict`.

- [ ] **Step 1: Failing tests (fast):**
  - every case of the old `test_perf.sh`;
  - `test_memory_not_graded_under_full_run`;
  - `test_cpu_unconfirmed_dropped`;
  - `test_cpu_confirmed_kept`;
  - `test_busy_machine_unreliable`;
  - `test_verdict_lines`: PASS, CHANGED, and both notes.
- [ ] **Step 2: FAIL. Step 3: Implement. Step 4: PASS. Step 5: Stage.**

### Task 7: `check.py`, the stage sequence

**Files:**
- Create:
  - `kfpcheck/check.py`;
  - `docs/how-it-works/kfpcheck-check.md`.
- Modify: `kfpcheck/cli.py`. `preflight` returns `(run: Path, line: str)`, and `check` calls
  `check.run(options, run)` in place of the "not ported" FAIL.
- Test:
  - `kfpcheck/tests/test_check.py`;
  - delete `test_preflight_then_not_ported`.

**Interfaces:**
- Consumes everything above.
- Produces `run(options, run: Path) -> int`. Its stages, in this order and with the old texts, are:

  | Stage | What it does |
  |---|---|
  | conditions | `plan` → use, refresh or stale |
  | base | `<sha7> vs working tree (<n> files changed)`, after the freshness check (FAIL when stale, WARNING when unknown) |
  | build base | |
  | build new | |
  | run base, run new | `run_side` plus the checks of `run_checked`; logs, `perf.txt` and the CPU csv copied into `run` |
  | complete | the gate |
  | compare | 0 → `identical`; 1 → `differences in …`, with the differing nTuples copied into `run/ntuples/{base,new}` |
  | coverage | |
  | perf | with the CPU repeat as `base-repeat` / `new-repeat` |
  | scenarios | the line from the Global Constraints |
  | history | appended |
  | disk | `<free> free, took <N>s` |
  | verdict | |

  Every FAIL is raised as `errors.Fail` and printed by `cli.check`.

- [ ] **Step 1: Failing tests.**
  - Fast, with the stage functions monkeypatched to hand-made side folders:
    - `test_no_unearned_pass`, parametrized over: new's `perf.txt` missing; the event count short; no
      `KFPPHYS_DONE`; base with no candidates; a job exit 124. Each gives exit 1, a `FAIL` line, and no line
      starting `PASS`.
    - `test_identical_gives_pass`;
    - `test_difference_gives_changed`, which checks that the nTuples are kept.
  - Slow:
    - `test_check_end_to_end`: `--events 20 --no-scenarios` on the working tree gives exit 0 or 3, the stage lines
      in order, a last line `PASS …` or `CHANGED: …`, no `kfpcheck-*` units, and no RAM folders;
    - `test_broken_new_build` (`KFPCHECK_NEW_SRC` with an emptied `.cc`) gives `FAIL build new: build failed (log:
      …)`.
- [ ] **Step 2: FAIL. Step 3: Implement. Step 4: PASS** (ledger the times).
- [ ] **Step 5: The note**, `docs/how-it-works/kfpcheck-check.md`:
  - the stages in order;
  - what each can say;
  - where the logs go;
  - why the CPU repeat exists;
  - why memory is graded only on full runs;
  - the gate ("good news must be earned").
- [ ] **Step 6: Stage.**
