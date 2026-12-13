# clang-analyzer sweep Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A by-hand `tidy/sweep.py` that runs the `clang-analyzer-*` checks over KFParticle_sPHENIX and prints only
what changed since an accepted baseline.

**Architecture:** `sweep.py` reuses `tidy.py`'s pipeline (stack, `compile_commands.json`, `run-clang-tidy`, the
diagnostic parser) through one function extracted from `tidy.run`. New logic is the baseline: pure functions that key
hits without line numbers, count them, diff them and merge an accept. A VS Code task runs it into the Problems panel.

**Tech Stack:** Python 3 (stdlib only) in WSL, the stack's LLVM 20 `run-clang-tidy`; pytest on Windows from `.venv`.

**Spec:** `docs/superpowers/specs/2026-12-13-clang-analyzer-sweep-design.md`

## Global Constraints

- Checks: `-checks=-*,clang-analyzer-*` (the leading `-*` drops the repo's list). Nothing else.
- Default files: every `.cc` of KFParticle_sPHENIX (`compile_commands.kfp_sources`); header filter `KFParticle_sPHENIX`.
- Report only: never from a hook, never blocks. Exit 0 when the sweep ran (whatever it found), 2 when it could not.
- A file that was not checked (compile error, tool failure) is never reported as clean or as fixed.
- Hit key: (file, check names joined by `,`, message), no line or column; counted per key.
- The baseline changes only with `--accept`.
- New-hit lines use `path:line:col: warning: message [checks]` (VS Code's `$gcc` matcher).
- Summary line, exact form: `sweep: N new, M fixed, K accepted, F files failed to compile, took Ts`.
- No commits by Claude: each task ends with its files **staged** for Brent to review and commit.
- Stdlib only; ruff check + ruff format clean (the pre-commit hooks run them).

## Review Focus

1. **A file that fails to compile.** Its baseline hits must show as not checked, not as fixed, and `--accept` must
   refuse (exit 2) rather than drop them. Test: `test_failed_file_hits_are_unchecked_not_fixed` (Task 1),
   `test_accept_refuses_with_compile_failures` (Task 2).
2. **A run on a subset of files** (`sweep.py KFParticle_DST.cc`). Baseline hits of files not checked must not look
   fixed, and `--accept` must keep them. Test: `test_unchecked_files_ignored`, `test_accept_keeps_other_files` (Task 1).
3. **A corrupt or hand-edited baseline.** Must exit 2 naming the file, never fall back to "no baseline" (which would
   report everything as new and then let `--accept` overwrite it). Test: `test_corrupt_baseline_is_an_error` (Task 1).
4. **Identical hits in one file.** Baseline 2, now 3 → 1 new; now 1 → 1 fixed. Test: `test_counts_per_key` (Task 1).
5. **A hit whose line moved** (lines added above it). Must not be new. Test: `test_moved_line_is_not_new` (Task 1).

---

### Task 1: Baseline logic (pure)

**Files:**

- Create: `tidy/sweep.py` (pure part only in this task)
- Test: `tests/test_sweep.py`


**Interfaces:**

- Consumes: `tidy.Diagnostic` (fields `path, line, col, level, message, checks: tuple[str, ...]`).
- Produces (all in `tidy/sweep.py`):
  - `Key = tuple[str, str, str]` — (path, ",".join(checks), normalised message)
  - `def key(d: Diagnostic) -> Key` — message with `\bline \d+` replaced by `line N`
  - `def count(diagnostics: Iterable[Diagnostic]) -> Counter[Key]` — warnings whose checks include a `clang-analyzer-` name only
  - `class Diff(NamedTuple): new: Counter[Key]; fixed: Counter[Key]; unchecked: Counter[Key]`
  - `def diff(baseline: Counter[Key], current: Counter[Key], checked: set[str] | None, failed: set[str]) -> Diff` —
    `checked` is `None` on a full run (every key compared) or the `.cc` files of a subset run (only keys of those
    files compared, on both sides: a header's hits can't be pinned to one `.cc`, so a subset run skips headers).
    Then `new = current - baseline` and `fixed = baseline - current` (Counter subtraction), except that a fixed key
    goes to `unchecked` instead when its file is in `failed`, or when `failed` is non-empty and the file is a header
    (the header's only includer may be the file that failed).
  - `def accept(baseline: Counter[Key], current: Counter[Key], checked: set[str] | None) -> Counter[Key]` —
    `current` on a full run; on a subset run, baseline entries of other files kept and the checked files' replaced
  - `def load(path: Path) -> Counter[Key] | None` — `None` when the file does not exist; `RuntimeError` naming the
    path when it exists but is not the format below
  - `def save(path: Path, hits: Counter[Key]) -> None` — creates the parent folder; LF; sorted for stable diffs
  - Baseline format: `{"version": 1, "hits": [{"file": ..., "check": ..., "message": ..., "count": n}, ...]}`

- [ ] **Step 1: Write the failing tests** in `tests/test_sweep.py`, with a helper
  `w(path, line, msg, check="clang-analyzer-core.NullDereference")` returning a warning `Diagnostic`:
  - `test_moved_line_is_not_new`: baseline `count([w("K.cc", 10, "m")])`, current `count([w("K.cc", 40, "m")])`,
    `checked={"K.cc"}`, `failed=set()` → `diff(...)` has empty `new` and `fixed`.
  - `test_line_number_in_message_normalised`: `key(w("K.cc", 1, "Assuming x at line 12"))[2] == "Assuming x at line N"`.
  - `test_counts_per_key`: baseline two identical hits; current three → `sum(new.values()) == 1`; current one →
    `sum(fixed.values()) == 1`.
  - `test_only_analyzer_warnings_counted`: an `error`-level diagnostic and a warning with checks
    `("bugprone-x",)` → `count(...) == Counter()`.
  - `test_failed_file_hits_are_unchecked_not_fixed`: baseline hit in `K.cc`, current empty, `checked={"K.cc"}`,
    `failed={"K.cc"}` → `fixed` empty, `unchecked == baseline`.
  - `test_failed_run_keeps_header_hits_unchecked`: baseline hit in `K.h`, current empty, `checked=None`,
    `failed={"K.cc"}` → `fixed` empty, `unchecked` holds the `K.h` hit.
  - `test_unchecked_files_ignored`: baseline hit in `Other.cc`, current hit in `K.h`, `checked={"K.cc"}` →
    `new` and `fixed` both empty.
  - `test_full_run_compares_everything`: same inputs with `checked=None` → one new (`K.h`), one fixed (`Other.cc`).
  - `test_accept_keeps_other_files`: baseline hits in `K.cc` and `Other.cc`, current one different hit in `K.cc`,
    `checked={"K.cc"}` → result holds `Other.cc`'s hit and only the new `K.cc` hit.
  - `test_save_load_round_trip` (tmp_path, nested folder): `load(save(...))` equals the input;
    `test_missing_baseline_is_none`: `load(tmp_path / "nope.json") is None`.
  - `test_corrupt_baseline_is_an_error`: files containing `"{"`, `"[]"` and `'{"version": 2, "hits": []}'` each
    raise `RuntimeError` matching the file name.

- [ ] **Step 2: Run them to see them fail**

Run: `.venv/Scripts/python -m pytest -q tests/test_sweep.py`
Expected: FAIL at import (`No module named 'sweep'`).

- [ ] **Step 3: Implement the Interfaces above in `tidy/sweep.py`**, module docstring in the style of `tidy.py`'s
  (usage line, what it prints, exit codes). Import `Diagnostic` from `tidy` (WSL runs it as a script from `tidy/`,
  the tests via `pythonpath = tidy`, so a plain `import tidy` works in both).

- [ ] **Step 4: Run them to see them pass, and the fast suite**

Run: `.venv/Scripts/python -m pytest -q tests/test_sweep.py` then `.venv/Scripts/python -m pytest -q -m "not slow"`
Expected: all pass.

- [ ] **Step 5: Stage** `tidy/sweep.py tests/test_sweep.py` (`git add --`), no commit.

### Task 2: The sweep command

**Files:**

- Modify: `tidy/tidy.py` (extract `analyze`; `run`'s behaviour and output unchanged)
- Modify: `tidy/sweep.py` (add `run`, `main`)
- Test: `tests/test_sweep.py` (fast), `tests/test_tidy_wsl.py` (slow)


**Interfaces:**

- Consumes: Task 1's functions.
- Produces:
  - `tidy.analyze(repo: Path, files: list[str], checks: str, header_filter: str) -> tuple[list[Diagnostic], dict[str, str]]`
    — the body of today's `run` from `stack.stack_env` through the `tool_failed` raise; returns the diagnostics and
    the stack env (`run --json` needs it for the version and `--list-checks`). `tidy.run` calls it.
  - `sweep.py [--accept] [--baseline PATH] [FILE.cc ...]`, from the checkout root. Default baseline:
    `compile_commands.out_dir(repo) / "sweep-baseline.json"` (one per checkout, beside its `compile_commands.json`,
    so accepting on one branch's worktree never changes another's; the spec's single `~/kfpcheck/tidy/` file is
    refined to this).
  - `def summary(d: Diff, accepted: int, failed: int, seconds: float) -> str` — the Global Constraints line,
    `took` rounded to whole seconds.

- [ ] **Step 1: Write the failing fast tests** in `tests/test_sweep.py`:
  - `test_summary_line`: `summary(Diff(Counter({k: 2}), Counter({k2: 1}), Counter()), 7, 1, 83.4)` ==
    `"sweep: 2 new, 1 fixed, 7 accepted, 1 files failed to compile, took 83s"`.
  - `test_accept_refuses_with_compile_failures`: monkeypatch `tidy.analyze` (as imported in `sweep`) to return
    `[Diagnostic("K.cc", 1, 1, "error", "boom", ())]`; `sweep.main(["--accept", "--baseline", str(tmp)])` returns 2,
    stderr names `K.cc`, and the baseline file does not exist afterwards. Run with `monkeypatch.chdir` into a folder
    holding an empty `.clang-tidy` and pass `K.cc` as the file.

- [ ] **Step 2: Run them to see them fail**

Run: `.venv/Scripts/python -m pytest -q tests/test_sweep.py`
Expected: FAIL (`summary` / `main` not defined).

- [ ] **Step 3: Extract `tidy.analyze`** and make `tidy.run` call it; nothing else in `tidy.py` changes.

- [ ] **Step 4: Implement `run`/`main` in `sweep.py`.** Order: check `.clang-tidy` like `tidy.run`; files default to
  `compile_commands.kfp_sources(repo)`; time `analyze(repo, files, "-*,clang-analyzer-*", "KFParticle_sPHENIX")`;
  `failed` = paths of `error` diagnostics; `checked` = `None` when no files were given, else the given files
  (a subset run also prints `sweep: subset run, header hits not compared`); load, diff, print new hits (with their current line/col, sorted), then one
  `fixed: path: message [check] (xN)` and one `not checked: …` line per key, then the summary to stderr. With
  `--accept`: refuse (exit 2, naming the failed files) if any failed, else `save(accept(...))` and print
  `sweep: accepted N hits into <path>`. `RuntimeError` → `sweep: <message>` on stderr, exit 2. No baseline: print
  `sweep: no baseline yet, every hit is new (run with --accept to keep them)` before the summary.

- [ ] **Step 5: Run the fast suite**

Run: `.venv/Scripts/python -m pytest -q -m "not slow"`
Expected: all pass, including `test_tidy.py` unchanged.

- [ ] **Step 6: Add the slow test** `test_sweep_accept_then_quiet` to `tests/test_tidy_wsl.py`: in the `clone`
  fixture, run `sweep.py --baseline <clone>/b.json` on `DST` through `wsl.exe` (same call shape as `tidy_json`, with
  `to_wsl` for the baseline path) → exit 0, stderr's last line matches
  `^sweep: \d+ new, 0 fixed, 0 accepted, 0 files failed to compile, took \d+s$`; then `--accept` → exit 0; then
  again → last line matches `^sweep: 0 new, 0 fixed, \d+ accepted, 0 files`. Also re-run
  `test_deletion_breaks_compile`, which goes through the extracted `analyze`.

Run: `.venv/Scripts/python -m pytest -q tests/test_tidy_wsl.py`
Expected: PASS (minutes). Report the time the sweep took on one file.

- [ ] **Step 7: Run it on all of KFP once** from the coresoftware root:
  `wsl.exe -- python3 ../coresoftware-devtools/tidy/sweep.py`. Report the summary line and the hit count to Brent;
  do not `--accept`, the first triage is his.

- [ ] **Step 8: Stage** `tidy/tidy.py tidy/sweep.py tests/test_sweep.py tests/test_tidy_wsl.py`, no commit.

### Task 3: VS Code task and docs

**Files:**

- Modify: `vscode/tasks.json`, `tests/test_vscode_tasks.py`, `docs/how-it-works/tidy.md`, `README.md`


**Interfaces:**

- Consumes: the `sweep.py` command line from Task 2.

- [ ] **Step 1: Update the test first.** In `tests/test_vscode_tasks.py`, add `"clang-analyzer sweep KFP"` to
  `LABELS` right after `"clang-tidy KFP"`, rename `test_template_is_json_with_the_five_labels` to `..._six_labels`,
  and extend `test_tidy_task_has_matcher` to check both tidy labels' matchers. Run
  `.venv/Scripts/python -m pytest -q tests/test_vscode_tasks.py` → FAIL.

- [ ] **Step 2: Add the task** to `vscode/tasks.json` after "clang-tidy KFP", same shape, args
  `["--cd", "${workspaceFolder}", "--", "python3", "../coresoftware-devtools/tidy/sweep.py"]`, detail
  `"clang-analyzer over KFParticle_sPHENIX, in WSL; only hits new since the accepted baseline"`. Run the test → PASS.

- [ ] **Step 3: Docs.** In `docs/how-it-works/tidy.md`, a section "The analyzer sweep": what it checks and why
  (paths, not patterns), the baseline key and where it lives, `--accept` and when it refuses, the not-checked rule,
  that it is KFP-only by decision (2026-12-13). In `README.md`, extend the `tidy/` row with the sweep and add the
  by-hand command under the clang-tidy one.

- [ ] **Step 4: Run the fast suite** `.venv/Scripts/python -m pytest -q -m "not slow"` → all pass.

- [ ] **Step 5: Stage** the four files, no commit. Remind Brent to copy the updated `vscode/tasks.json` into
  `coresoftware/.vscode/`.
