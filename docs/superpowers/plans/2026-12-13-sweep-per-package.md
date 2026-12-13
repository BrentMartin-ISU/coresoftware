# Sweep v2, plan 2: per-package coverage (and the deferred review fixes)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `sweep.py --package <folder>` sweeps any coresoftware package with that package's own flags and its own
baseline, lists files its Makefile.am does not build, and `--list-packages` shows where every package stands. The
eight minor findings deferred by the last two reviews are fixed along the way.

**Architecture:** A new pure module `tidy/makefile_am.py` reads a package's `Makefile.am`: its compile flags and
whether a file is built. `compile_commands.write` and `tidy.analyze` take extra flags and an optional output folder;
the push hook's path through them is unchanged. `sweep.py` gains `--package` and `--list-packages`, per-package
baselines and last-run files.

**Tech Stack:** Python 3 stdlib, the stack's LLVM 20 in WSL; pytest.

**Spec:** `docs/superpowers/specs/2026-12-13-analyzer-sweep-v2-design.md`, section 3 (and its success criteria).

## Global Constraints

- The push hook's behaviour must not change: `tidy.py --json` on KFP identical before and after (as in plan 1).
- Package = every `.cc` directly in the folder. A `.cc` whose file name appears nowhere in the package's
  `Makefile.am` is **not built**: analysed and its hits judged, listed apart, and its compile failure never blocks
  (`--accept` refuses only for failures in built files). Any failure still sends gone hits to `not checked`.
- Package flags: the generic CI flags plus, from every `AM_CPPFLAGS` line (all of them, inside `if` blocks too, with
  `\` continuations joined): `-D...`; `-I`/`-isystem` whose path starts with `$(VAR)` or `${VAR}` for a VAR set in
  the stack environment (substituted); `-fopenmp`. Known and already covered, so skipped: `$(includedir)`,
  `$(srcdir)`, `` `root-config --incdir` ``. Anything else is reported as `flag not understood`, never dropped
  silently. A VAR the stack does not set is reported the same way.
- Baselines: `~/kfpcheck/tidy/<checkout>/sweep/<package path, / as __>.json`, last-run beside it. The old KFP files
  (`sweep-baseline.json`, `sweep-baseline.last.json`) are moved there once, by `sweep.py`, with a stderr line.
- Header filter: the package folder (regex-escaped).
- No commits by Claude; stage each task. Stdlib only; ruff clean.

## Review Focus

1. **A `Makefile.am` with `\` continuations and an `if` block** (AM_CPPFLAGS split over lines, a second one under
   `if`): every flag found. Test: `test_continuations_and_if_blocks` (Task 1).
2. **A file name that is a substring of another** (`Foo.cc` vs `MyFoo.cc` in the Makefile.am): `Foo.cc` must not
   count as built because `MyFoo.cc` is. Test: `test_built_matches_whole_names` (Task 1).
3. **Old KFP baseline and new one both present** (migration ran in another worktree): never overwrite; stop with a
   message naming both. Test: `test_migration_never_overwrites` (Task 3).
4. **A not-built file fails to compile next to a hit in a built file that disappeared:** the gone hit is `not
   checked`, `--accept` still allowed. Test: `test_not_built_failure_does_not_block_accept` (Task 3).
5. **`--list-packages` with no runs yet, and with a corrupt last-run file:** shows "never run" / names the file,
   never a traceback. Test: `test_list_packages_never_run_and_corrupt` (Task 4).

---

### Task 1: Reading Makefile.am

**Files:** Create `tidy/makefile_am.py`; Test `tests/test_makefile_am.py`

**Interfaces:**

- Produces in `tidy/makefile_am.py`:
  - `def cppflags(text: str, env: Mapping[str, str]) -> tuple[list[str], list[str]]` — (flags to add, flags not
    understood), per the Global Constraints, in order of appearance, duplicates removed.
  - `def is_built(name: str, text: str) -> bool` — `name` (e.g. `PHActsGSF.cc`) appears in `text` as a whole word
    (preceded by start, whitespace, `/`, `=` or `(`; followed by end, whitespace or `\`).

- [ ] **Step 1: Failing tests:**
  - `test_defines_and_known_includes`: `AM_CPPFLAGS = -I$(includedir) -isystem$(OFFLINE_MAIN)/include -DRAVE
    -DRaveDllExport=` with env `{"OFFLINE_MAIN": "/o"}` → flags `["-isystem/o/include", "-DRAVE", "-DRaveDllExport="]`, none unknown.
  - `test_braces_and_split_isystem`: `-I${G4_MAIN}/include` and `-isystem $(XERCESCROOT)/include` (space) → substituted.
  - `test_root_config_and_srcdir_skipped`: `` -isystem`root-config --incdir` -I$(srcdir) `` → no flags, none unknown.
  - `test_fopenmp_kept`.
  - `test_unknown_flag_and_unset_var_reported`: `-I/abs/path -isystem$(NOSUCH)/include -O2` → all three unknown.
  - `test_continuations_and_if_blocks`: `AM_CPPFLAGS = \` / `  -DA \` / `  -DB` then `if FOO` / `AM_CPPFLAGS += -DC` /
    `endif` → `-DA -DB -DC`.
  - `test_built_matches_whole_names`: text `libx_la_SOURCES = \` / `  MyFoo.cc \` / `  Bar.cc` → `is_built("Bar.cc")`,
    not `is_built("Foo.cc")`.
  - `test_real_makefiles` (fast, reads the coresoftware checkout beside dev-tools, skipped if absent): KFP gives
    `-DHomogeneousField`; trackreco's 4 files `AssocInfoContainer.cc`, `AssocInfoContainerv1.cc`, `PHActsGSF.cc`,
    `PHTrackSetCopyMerging.cc` are not built and every other trackreco `.cc` is; across all 136 Makefile.am, with
    env holding OFFLINE_MAIN, ROOTSYS, OPT_SPHENIX, G4_MAIN, XERCESCROOT, XERCESROOT, nothing is unknown.
- [ ] **Step 2:** run → FAIL at import. **Step 3:** implement. **Step 4:** run → PASS; fast suite + ruff. If
  `test_real_makefiles` finds unknown flags, extend the known forms only for forms that are clearly include paths or
  defines; list any other in the ledger as a ruling.
- [ ] **Step 5:** stage.

### Task 2: Flags and output folder through compile_commands and analyze

**Files:** Modify `tidy/compile_commands.py`, `tidy/tidy.py`, `tidy/cases.py`; Test `tests/test_compile_commands.py`, `tests/test_cases.py`

**Interfaces:**

- `compile_commands.compile_args(repo, file, env, fwd, extra: Sequence[str] = ())` — `extra` appended after the
  generic flags, before `-I{directory}`.
- `compile_commands.write(repo, files, env, extra: Sequence[str] = (), folder: Path | None = None) -> Path` —
  `folder` defaults to `out_dir(repo)`.
- `tidy.analyze(repo, files, checks, header_filter, extra: Sequence[str] = (), folder: Path | None = None)`.
- `cases.py` passes `folder = out_dir(<dev-tools checkout>) / "cases"` (fixes deferred minor: two checkouts sharing
  `~/kfpcheck/tidy/cases`).

- [ ] **Step 1: Failing tests:** `test_extra_flags_after_generic` (compile_args order); `test_write_to_given_folder`
  (write with `folder=tmp` creates `tmp/compile_commands.json`, nothing in `out_dir(repo)`); in `test_cases.py`,
  `test_cases_folder_is_per_checkout` (the folder `cases.py` passes contains the dev-tools checkout's folder name).
- [ ] **Step 2-4:** fail, implement, pass. Then the must-not-change check: `tidy.py --json` on KFP before/after
  identical (record "before" first, at the start of this task).
- [ ] **Step 5:** stage.

### Task 3: `--package`, per-package baselines, not-built files

**Files:** Modify `tidy/sweep.py`, `tidy/compile_commands.py` (`package_sources`); Test `tests/test_sweep.py`

**Interfaces:**

- `compile_commands.package_sources(repo: Path, package: str) -> list[str]` (`kfp_sources` becomes
  `package_sources(repo, KFP)`; keep `kfp_sources` as that one-liner for `tidy.py`).
- `sweep.baseline_path(repo: Path, package: str) -> Path` — `out_dir(repo) / "sweep" / (package.replace("/", "__") + ".json")`.
- `sweep.migrate(repo: Path) -> str | None` — moves the old KFP files to the new path; returns the message printed, or
  None when nothing to do; `RuntimeError` naming both paths when old and new both exist.
- `sweep.py [--package DIR] [--accept] [--baseline PATH] [FILE.cc ...]`; DIR must hold a `Makefile.am` (else exit 2);
  FILE arguments must lie inside DIR. Output adds `not built: <file>` lines (stdout) and `sweep: flag not
  understood in <DIR>/Makefile.am: <flag>` lines (stderr) before the summary.
- Last-run file gains `"package"`, `"not_built": [...]` and `"finished": "<ISO 8601 UTC>"` (fixes deferred minor:
  stale file looked current).

- [ ] **Step 1: Failing tests** (fake checkout with `.clang-tidy`, a package folder holding `Makefile.am` + `.cc`
  files; `analyze` monkeypatched; record the `extra` and `header_filter` it receives):
  - `test_package_flags_and_header_filter_passed` (`--package pkg` with `AM_CPPFLAGS = -DX` → analyze got `-DX` in
    `extra` and `re.escape("pkg")` as header filter).
  - `test_not_built_listed` (one `.cc` not in Makefile.am → `not built: pkg/Dead.cc` on stdout, in last-run `not_built`).
  - `test_not_built_failure_does_not_block_accept` (error in the not-built file, a baseline hit in a built file gone
    → `not checked`, `--accept` exit 0).
  - `test_built_failure_still_blocks_accept`.
  - `test_unknown_flag_reported`.
  - `test_package_without_makefile_is_an_error`, `test_file_outside_package_is_an_error`.
  - `test_migration_moves_old_kfp_files`, `test_migration_never_overwrites`.
  - `test_last_run_has_finished_and_package`.
- [ ] **Step 2-4:** fail, implement, pass; fast suite + ruff.
- [ ] **Step 5:** KFP sweep for real (default package): the migration message once, then the same 2 hits as before.
  Stage.

### Task 4: `--list-packages`

**Files:** Modify `tidy/sweep.py`; Test `tests/test_sweep.py`

**Interfaces:**

- `sweep.py --list-packages`: one line per folder in the checkout holding a `Makefile.am` and at least one `.cc`,
  sorted: `<package>  never run` or `<package>  <files> files, <failed> failed, <not built> not built, <hits> hits,
  <new> new since baseline, run <finished>`. Reads only last-run and baseline files: no analysis, seconds.
  A corrupt last-run file: `<package>  last run unreadable (<path>)`. Exit 0.

- [ ] **Step 1: Failing tests:** `test_list_packages_never_run_and_corrupt`, `test_list_packages_after_a_run`
  (a last-run and baseline written by a monkeypatched sweep → the line's numbers).
- [ ] **Step 2-4:** fail, implement, pass. **Step 5:** stage.

### Task 5: The other deferred review fixes

**Files:** Modify `tidy/sweep.py`, `tidy/cases.py`, `docs/how-it-works/tidy.md`, `tests/test_tidy_wsl.py`; Test `tests/test_sweep.py`, `tests/test_cases.py`

Each with a failing test first:

- [ ] `load` rejects `"count": true` (bool is an int in Python) → `test_bool_count_rejected`.
- [ ] OSError writing the baseline or last-run → exit 2 with `sweep: cannot write <path>: <reason>` →
  `test_unwritable_baseline_folder` (a file where the folder should be).
- [ ] `expected.toml` with a non-table entry (top-level `flagged = false`) → exit 2 with a message naming it →
  `test_non_table_entry_rejected`.
- [ ] stderr notes are tested: `test_subset_note_printed`, `test_no_baseline_note_printed`.
- [ ] The slow test asserts that the sweep found hits at all: run it on `KFParticle_candidateSelection.cc` (known hit)
  and assert the first run reports `1 new` or more.
- [ ] Docs define "K accepted" (baseline hits still present) in `tidy.md` and the sweep docstring.
- [ ] Fast suite + ruff; stage.

### Task 6: First real packages, and docs

- [ ] **Step 1:** From the coresoftware root, sweep `offline/packages/trackreco` and
  `simulation/g4simulation/g4detectors` (do not `--accept`). Record per package: files, failed (built / not built),
  flags not understood, hits, time. This settles the design's accepted risk (generic includes + Makefile.am flags).
- [ ] **Step 2:** If more than a few built files fail to compile in either package, stop after this step and report
  to Brent with the first error of each failing file: the design's fallback (real compile commands from a build) is
  his call. Otherwise continue.
- [ ] **Step 3:** `tidy.md`: `--package`, the flag rules (what is taken, skipped, reported), not-built files,
  baseline/last-run locations and the one-time migration, `--list-packages`. A VS Code task "clang-analyzer sweep
  package" taking the folder through an input prompt; its label in `tests/test_vscode_tasks.py`.
- [ ] **Step 4:** Fast and slow suites; stage. Report the two packages' numbers to Brent.
