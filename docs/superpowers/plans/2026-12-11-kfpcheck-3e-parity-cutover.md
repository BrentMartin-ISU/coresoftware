# kfpcheck 3e: parity and cutover — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** prove the new harness gives the same answers as the old one. Then, with Brent's yes, make the new one the
only one: the VS Code tasks call it, it has its own lock, nothing points at the old harness, and the old folders are
gone (the archive zip stays).

**Architecture:**
- Task 1 removes the last test dependencies on the old harness. It is safe to do before parity.
- Task 2 runs both harnesses on the same inputs with a one-off comparison script (git-ignored, not committed).
- Then a **stop for Brent's yes**.
- Task 3 moves the lock, switches the tasks and updates the docs.
- Task 4 deletes the old folders.
- Task 5 is the residual-migration review Brent asked for at the end of the migration.

**Tech Stack:** Python 3.14 stdlib, pytest; the old bash harness as the reference.

**Spec:** `docs/superpowers/specs/2026-12-10-devtools-migration-design.md` ("Testing and cutover", "Side by side until
cutover").

## Global Constraints

- **Parity**, from the spec: the old and new harness run on the same commit and must agree on:
  - every stage's outcome;
  - the nTuple comparison;
  - the scenario results.

  **Performance grades, and so the verdict, are compared on full-event runs only** (989 events).
- **Cutover** happens only after parity **and Brent's yes**: (1) the VS Code tasks switch to the new harness; (2) the
  old folder is deleted; (3) the zip stays (`Claude outputs/kfp_check-archive-2026-12-10.zip`).
- Deleting is irreversible. The ask names every path that will be removed, and its size.
- No commits by Claude; no private values in tracked files; the fast WSL suite stays under 30 s.
- Parity output (logs, numbers) stays in the git-ignored workspace. It is real-run data and never goes to GitHub.

## Review Focus

1. **A lock no check takes any more.** After the move, both `status` and the Windows-side slow test must look at the
   new lock path. Covered by Task 3 `test_lock_path` and a `grep` for `kfp_check` that finds nothing.
2. **The tasks' options are split into words.** A `promptString` passed as one argument would reach `kfpcheck` as
   one word (`"--events 500"`) and be refused. The PowerShell shell splits it. Covered by Task 3
   `test_check_task_runs_kfpcheck` plus one real run of the quick task.
3. **A slow test that still reads the old harness's folders** would fail only after the deletion. Task 1 makes them
   independent first. Task 4 runs the slow suite after the deletion.
4. **Noise taken for disagreement.** A CPU flag can differ between two full runs made at different times. A
   disagreement only in CPU flags gets one rerun of the pair before it counts. Covered by Task 2's rules.
5. **Old-harness work data with no other copy.** `~/kfp_check` holds the old run logs and the old
   `perf_history.csv`, which are not in the zip. The ask says so and offers to keep `perf_history.csv`.

---

### Task 1: the slow tests stop using the old harness

**Files:**
- Create: `kfpcheck/tests/builds.py`, with `new_prefix(log: Path) -> Path` moved from `test_scenarios.py`. It builds
  `build.NEW_PREFIX` from the working tree when its library is missing, then prints and returns it.
- Modify:
  - `kfpcheck/tests/test_scenarios.py`: use the helper;
  - `kfpcheck/tests/test_jobs.py`: the slow fixture uses `builds.new_prefix`, `config.MACROS` and
    `conditions.table_path()` (seeded as in `test_check.seed_table`) instead of `OLD_HOME` and `OLD_PREFIX`;
  - `kfpcheck/tests/test_check.py`: `seed_table` loses the old-table fallback and fails with
    `no conditions table: run python3 -m kfpcheck refresh-conditions`. It runs only after this machine's new table
    exists (it does: the slow tests seeded it).

- [ ] **Step 1:** `grep -n "kfp_check\|OLD_HOME\|OLD_PREFIX\|OLD_TABLES" kfpcheck/tests/*.py` lists the references.
  Expected: only `test_build.py`'s prune guard and the lock tests (Task 3) remain after this task.
- [ ] **Step 2:** Run `test_jobs.py -m slow` with the old prefix path made unreadable to the test by monkeypatch.
  Expected: FAIL before the change; ledger the RED.
- [ ] **Step 3: Implement. Step 4:** the fast suite, then `test_jobs.py test_scenarios.py -m slow`: PASS. Ledger the
  times.
- [ ] **Step 5: Stage.**

### Task 2: parity runs

**Files:** `.superpowers/sdd/<this plan>/parity.py` (git-ignored, one-off). It runs a harness and keeps its output
lines. It normalizes each run to `{stage: outcome}` and prints a table of agreement.

**Normalization** (the stage name is the text before the first `:`; a `FAIL <stage>:` line is outcome `FAIL`):

| Stage | Compared as |
|---|---|
| preflight, build base, build new, run base, run new | `ok` / `FAIL` |
| conditions | `table` / `refreshed` / `WARNING` / `FAIL` |
| base | the 7-character sha |
| complete | `ok` (the old harness prints nothing when it passes: missing counts as `ok`) / `FAIL` |
| compare | `identical`, or the sorted set of differing channels, or `FAIL` |
| coverage | the text |
| perf | `<i> improved, <d> degraded`, plus the sorted indented flag lines (full runs only) |
| scenarios | `<p>/<n> ok`, or `FAIL` with the sorted names |
| verdict | `PASS` / `CHANGED: <i> improved, <d> degraded` / `FAIL <stage>` (the counts only on full runs) |
| history, disk, memcheck, parser scenarios | ignored (history and disk differ in wording; the others were dropped) |

**The cases**, each run old then new (one lock, so never together), both with `--base <merge-base sha>`:

| Case | Options | Must agree on |
|---|---|---|
| A, the working tree | full (989 events), with scenarios | everything in the table |
| B, a deliberate change | `--events 200 --no-scenarios`, with `KFPCHECK_NEW_SRC` = an export of the working tree where `KFParticle_nTuple.cc` gets `m_calculated_mother_mass_err *= 2;` after every `motherParticle.GetMass(m_calculated_mother_mass, m_calculated_mother_mass_err);` | stage outcomes, compare channel set, verdict word |
| C, a broken build | `--events 20 --no-scenarios`, with `KFPCHECK_NEW_SRC` = an export whose `KFParticle_sPHENIX.cc` is `this is not C++` | `FAIL build new` in both, nothing after it |

Each harness's source copy lives in its own work folder (`~/kfp_check/...` for the old, `~/kfpcheck/...` for the new),
because each harness accepts `KFPCHECK_NEW_SRC` only from inside its own folder. Both copies come from one export.

- [ ] **Step 1:** Write `parity.py`. Check its normalizer on the lines of one saved run of each harness (the 3b
  manual run and a short old run). Expected: the same keys for both.
- [ ] **Step 2:** Run C, then B, then A (cheapest first, so a broken setup shows early). Ledger each table.
- [ ] **Step 3:** A disagreement only in CPU flag lines in A: rerun A's pair once. Any other disagreement: find the
  cause (systematic-debugging) before continuing. Fix it if it is in the new harness, and record it as a ruling if it
  is a deliberate difference (e.g. 3b's ruling on the `complete` line).
- [ ] **Step 4: STOP.** Report the three tables to Brent and ask for the cutover yes. The ask names: the old code
  folder `Claude outputs/kfp_check` (size), the old work folder `~/kfp_check` in WSL (size, including its builds,
  runs and history), what is not in the zip, and that the zip stays.

### Task 3: the new harness alone (after Brent's yes)

**Files:**
- Modify:
  - `kfpcheck/config.py`: `OLD_LOCK` becomes `LOCK = WORK / "check.lock"`;
  - `lock.py`, `status.py`, `tests/sleeper.py` and the tests that patch it;
  - `tests/test_kfpcheck_wsl.py:45` (the lock path);
  - `kfpcheck/build.py`'s docstring (no "old harness" pruning note);
  - `vscode/tasks.json` and `tests/test_vscode_tasks.py`;
  - `docs/how-it-works/kfpcheck-lifetime.md`: the side-by-side section becomes one paragraph of history, and the
    lock row changes;
  - `docs/how-it-works/tidy.md`: the task table;
  - `README.md` if it names the old harness;
  - Brent's local `coresoftware/.vscode/tasks.json`, a copy of the template (git-ignored there).

**The tasks** (the same three labels; the options are now kfpcheck's):

| Label | Command (PowerShell shell, as before) |
|---|---|
| KFP check | `wsl.exe -d Ubuntu --cd '${workspaceFolder}/../coresoftware-devtools' -- python3 -m kfpcheck check ${input:checkOptions}` |
| KFP check, quick | the same with `--events 50 --no-scenarios` |
| KFP check, refresh conditions | the same with `--refresh` |

The `checkOptions` description becomes `kfpcheck options, e.g. --events 500 --base 1a2b3c4 --offline (empty = full
check)`.

- [ ] **Step 1: Failing tests.**
  - `test_lock_path`: `config.LOCK == config.WORK / "check.lock"`, and `Lock().path == config.LOCK`;
  - `test_check_task_runs_kfpcheck`: each of the three tasks has the PowerShell shell, its command starts
    `wsl.exe -d Ubuntu --cd '${workspaceFolder}/../coresoftware-devtools' -- python3 -m kfpcheck check`, and quick
    and refresh carry their options;
  - `test_relative_paths_only` still holds.
- [ ] **Step 2: FAIL. Step 3: Implement.** Then `grep -rn "kfp_check" kfpcheck tests vscode hooks tidy README.md
  docs/how-it-works`. Expected: only the lifetime note's history paragraph and the prune-guard test.
- [ ] **Step 4:** the fast suites (WSL and Windows): PASS. Copy the template to `coresoftware/.vscode/tasks.json`.
  Run the **KFP check, quick** command exactly as the task does, from PowerShell. Expected: the stage lines and a
  `PASS`/`CHANGED` verdict.
- [ ] **Step 5: Stage.**

### Task 4: delete the old harness (after Brent's yes)

- [ ] **Step 1:** Check that the zip holds every file of `Claude outputs/kfp_check`: list both, and compare names,
  sizes and modification times. Expected: nothing in the folder is newer than the zip or missing from it. Otherwise
  stop and ask.
- [ ] **Step 2:** If Brent asked for it, copy `~/kfp_check/perf_history.csv` to `~/kfpcheck/old_perf_history.csv`.
- [ ] **Step 3:** Delete `Claude outputs/kfp_check` and, in WSL, `~/kfp_check`, through a script file with set -u and
  a guard on both paths (never `$VAR` in `wsl.exe bash -c`). Expected: both gone; the zip still there.
- [ ] **Step 4:** The slow suites after the deletion: `test_jobs`, `test_scenarios`, `test_check` and `test_status`
  (`-m slow`): PASS. Run `python3 -m kfpcheck status`: the lock line and the builds list show only the new folders.
- [ ] **Step 5:** Update the memories that name the old harness's files (its ledger is now in the zip).

### Task 5: residual migrations

- [ ] **Step 1:** Collect the review list Brent asked for at the end of the migration:
  - the `Improve:` notes;
  - the deferred minors of Parts 1–3;
  - what is still custom where a standard tool exists;
  - leftover bash;
  - code duplicated between `hooks/`, `tidy/` and `kfpcheck/`;
  - whether `Claude outputs/tools/` (the old tidy copy) is still used.

  Each item gets the spot, the idea, and the size of the change.
- [ ] **Step 2:** Give it to Brent in the final message, for him to choose from. Nothing in it is fixed unasked.
