# Sweep v2, plan 1: path notes and rebuilt bug cases

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every new sweep hit prints the analyzer's path(s), and a suite of small rebuilt bugs states exactly what
the sweep can and cannot see.

**Architecture:** `tidy.py` gains a notes parser beside the unchanged `parse_diagnostics`; `analyze` returns the paths
per hit as a third value. `sweep.py` prints them and writes a last-run file. A new `tidy/cases.py` runs the same
analyzer checks on `tidy/cases/*.cc` (standard library only) and compares each with `tidy/cases/expected.toml`.

**Tech Stack:** Python 3 stdlib (`tomllib`; WSL has 3.14, the Windows venv 3.12), the stack's LLVM 20; pytest.

**Spec:** `docs/superpowers/specs/2026-12-13-analyzer-sweep-v2-design.md` (sections 1 and 2)

## Global Constraints

- `tidy.py --json` output must stay exactly as today (no `notes` key, same diagnostics in the same order): the
  pre-push hook reads it.
- `parse_diagnostics` and `Diagnostic` keep their behaviour and equality; a hit reached by several paths counts once.
- Baseline format stays version 1. Notes live only in the last-run file.
- Same checks as the sweep: `sweep.CHECKS` (`-*,clang-analyzer-*,-clang-analyzer-optin.performance.Padding`).
- A case whose result differs from its expectation fails, in both directions (a blind spot that starts being
  flagged fails too).
- No commits by Claude: each task ends with its files staged. Stdlib only; ruff check + format clean.

## Review Focus

1. **A warning with no notes, followed by one with notes:** the notes must attach to the second only. Test:
   `test_notes_attach_to_the_warning_before_them` (Task 1).
2. **Code-snippet lines between notes** (`   12 |   x->f();`, `      |   ^`): ignored, not ending the path. Test:
   `test_snippet_lines_do_not_end_a_path` (Task 1).
3. **The same header hit from two `.cc` with different paths:** one hit, two paths; identical paths kept once. Test:
   `test_two_paths_one_hit` (Task 1).
4. **A note after an `error:` line:** belongs to no hit, never to the warning before the error. Test:
   `test_notes_after_an_error_are_dropped` (Task 1).
5. **A case file that fails to compile:** reported as a failure of the suite, not as "not flagged". Test:
   `test_compile_error_is_not_a_blind_spot` (Task 2).

---

### Task 1: Path notes

**Files:**

- Modify: `tidy/tidy.py`, `tidy/sweep.py`
- Test: `tests/test_tidy.py`, `tests/test_sweep.py`, `tests/test_tidy_wsl.py`

**Interfaces:**

- Produces in `tidy/tidy.py`:
  - `class Note(NamedTuple): path: str; line: int; col: int; message: str`
  - `def parse_paths(text: str, repo: str) -> dict[Diagnostic, list[tuple[Note, ...]]]` — for each warning, the
    distinct paths (a path = the `note:` lines after it, up to the next `warning:`/`error:` line), first-seen order;
    warnings without notes map to `[]`. Paths repo-relative like `parse_diagnostics`. Note line regex: the `LINE`
    regex with `note` as the level.
  - `analyze(...) -> tuple[list[Diagnostic], dict[str, str], dict[Diagnostic, list[tuple[Note, ...]]]]` (third
    value added; `tidy.run` ignores it).
- Produces in `tidy/sweep.py`:
  - `def note_lines(paths: list[tuple[Note, ...]]) -> list[str]` — one path: `    {path}:{line}:{col}: note: {msg}`
    per note; several: each preceded by `  path {i} of {n}:`.
  - `def last_run(path: Path) -> Path` — `path.with_name(path.stem + ".last.json")`.
  - Last-run file, written on every run that got results (also without `--accept`): `{"version": 1, "files": [...],
    "failed": [...], "seconds": float, "hits": [{"file", "line", "col", "check", "message", "paths": [[{"file",
    "line", "col", "message"}, ...], ...]}]}` — analyzer warnings only, sorted by file, line, col.

- [ ] **Step 1: Record today's `--json` for KFP** (the must-not-change baseline): from the coresoftware root,
  `wsl.exe -- python3 ../coresoftware-devtools/tidy/tidy.py --json > <workspace>/json-before.json`.

- [ ] **Step 2: Write the failing tests** in `tests/test_tidy.py` (`REPO` prefix as the file's other tests):
  - `test_notes_attach_to_the_warning_before_them`: warning A (no notes), warning B, two notes → `parse_paths` maps
    A to `[]`, B to one path of the two `Note`s.
  - `test_snippet_lines_do_not_end_a_path`: warning, note, `"   12 |   x->f();"`, `"      |   ^"`, note → one path of
    two notes.
  - `test_two_paths_one_hit`: the same warning line twice, each followed by different notes, then a third time with
    the first notes again → one key, two paths; and `parse_diagnostics` on the same text still returns one item.
  - `test_notes_after_an_error_are_dropped`: warning, error, note → the warning's paths are `[]`.
  - `test_parse_diagnostics_unchanged_by_notes`: `parse_diagnostics` on a text with notes equals the same call on it
    with the note lines removed.

  In `tests/test_sweep.py`:
  - `test_note_lines_one_path` and `test_note_lines_two_paths` on `note_lines` (exact strings, from the format above).
  - `test_new_hit_prints_its_notes`: `analyze` monkeypatched to return one analyzer warning plus one path of two
    notes → stdout is the warning line followed by the two note lines.
  - `test_last_run_written_without_accept`: same setup with `--baseline <tmp>/b.json` → `<tmp>/b.last.json` exists,
    holds the hit with its path, and `b.json` does not exist.
  - Update every existing `sweep.analyze` monkeypatch to return three values.

- [ ] **Step 3: Run them to see them fail**

Run: `.venv/Scripts/python -m pytest -q tests/test_tidy.py tests/test_sweep.py`
Expected: the new tests FAIL (`parse_paths` / `note_lines` / `last_run` missing); the rest pass once the
monkeypatches return three values.

- [ ] **Step 4: Implement** the Interfaces above. In `sweep.run`, print each new hit's `note_lines` right after its
  warning line; write the last-run file after the diff, before `--accept`. Update the sweep docstring (notes, last-run
  file).

- [ ] **Step 5: Fast suite and lint**

Run: `.venv/Scripts/python -m pytest -q -m "not slow"`, `ruff check`, `ruff format --check`
Expected: all pass.

- [ ] **Step 6: Must-not-change check.** Re-run Step 1's command into `json-after.json`; compare the two files'
  `diagnostics` arrays and `ci_checks` (the `version` line too).
  Expected: identical.

- [ ] **Step 7: Slow test** — extend `test_sweep_accept_then_quiet` in `tests/test_tidy_wsl.py`: after the first
  run, `<clone>/b.last.json` exists and parses with version 1. Then run the KFP sweep for real from the coresoftware
  root with a scratch `--baseline` and check that the `KFParticle_candidateSelection.cc:201` hit prints the four
  notes seen by hand on 2026-12-13 (lines 183, 185, 185, 199).

Run: `.venv/Scripts/python -m pytest -q tests/test_tidy_wsl.py`
Expected: PASS.

- [ ] **Step 8: Docs** — `docs/how-it-works/tidy.md`, analyzer sweep section: the notes under each new hit
  (terminal only, not the Problems panel), the last-run file and where it lives. Stage all Task 1 files.

### Task 2: Rebuilt bug cases

**Files:**

- Create: `tidy/cases/*.cc` (7 files below), `tidy/cases/expected.toml`, `tidy/cases.py`
- Test: `tests/test_cases.py` (fast), `tests/test_sweep_cases_wsl.py` (slow)

**Interfaces:**

- Consumes: `tidy.analyze` (three values, Task 1), `sweep.CHECKS`.
- Produces in `tidy/cases.py`:
  - `expected.toml`: one table per case file stem: `flagged = "<full check name>"` or `flagged = false` plus
    `reason = "<one line>"` (required when `false`), and `rebuilds = "<real bug>"` for the three rebuilds.
  - `class Result(NamedTuple): case: str; expected: str | None; got: tuple[str, ...]; failed: bool` (`expected` None
    = not flagged; `got` = analyzer check names hit in that file; `failed` = the file had a compile error).
  - `def judge(expected: dict, diagnostics: list[Diagnostic]) -> list[Result]` — one per case in `expected`, sorted.
  - `def ok(r: Result) -> bool` — not failed, and `got == ()` when `expected` is None, else `expected in got`.
  - CLI `python3 tidy/cases.py`: runs `analyze(cases_dir, files, sweep.CHECKS, ".*")`, prints one line per case
    (`ok   null_after_lookup: flagged by clang-analyzer-core.NullDereference` / `BLIND overflow_after_guard: not
    flagged (no array-bounds check)` / `FAIL <case>: expected ..., got ...`), then `cases: N ok, M failed`. Exit 0
    all ok, 1 any not ok, 2 could not run. A `.cc` with no entry in `expected.toml`, or an entry with no file, is a
    failure.

The cases (standard library only, each one bug, each a few lines; the comment at the top says which real bug a
rebuild mirrors):

| File | Bug | Expected |
|---|---|---|
| `null_after_lookup.cc` | pointer from a lookup that can return nullptr, dereferenced unchecked | `clang-analyzer-core.NullDereference` |
| `use_after_free.cc` | `delete p;` then `p->x` | `clang-analyzer-cplusplus.NewDelete` |
| `leak_on_early_return.cc` | `new`, early `return`, `delete` only on the other branch | `clang-analyzer-cplusplus.NewDeleteLeaks` |
| `uninit_read.cc` | local set on one branch, returned on both | `clang-analyzer-core.uninitialized.UndefReturn` |
| `overflow_after_guard.cc` | rebuilds EventEvaluator `:539`: `if (n > max) break; a[n] = ...` with `a[max]` | `false`: no array-bounds check enabled |
| `clone_leak.cc` | rebuilds GlobalVertexMap `CopyTo`: object from a virtual `CloneMe()` declared but defined elsewhere, inserted only inside an inner loop that may not run | `false` (unverified until the first run): allocation not visible |
| `filter_rejects_valid.cc` | rebuilds PID on intermediates: a filter that rejects a valid input by logic | `false`: logic, no checker knows intent |

- [ ] **Step 1: Write the failing fast tests** in `tests/test_cases.py` with hand-made `Diagnostic`s:
  - `test_flagged_case_ok`, `test_blind_spot_ok` (`expected` None, nothing hit), `test_blind_spot_that_fires_fails`
    (`expected` None, a hit → not ok), `test_wrong_check_fails`.
  - `test_compile_error_is_not_a_blind_spot`: an `error` diagnostic in a `flagged = false` case → `failed`, not ok.
  - `test_expected_entry_without_reason_rejected`: `flagged = false` with no `reason` → `judge` raises `ValueError`.
  - `test_every_case_file_has_an_expectation`: the real `tidy/cases/*.cc` stems equal the real `expected.toml` keys
    (fast; reads the files only).

- [ ] **Step 2: Run them to see them fail**

Run: `.venv/Scripts/python -m pytest -q tests/test_cases.py`
Expected: FAIL at import (`No module named 'cases'`).

- [ ] **Step 3: Write the seven cases and `expected.toml`**, then implement `tidy/cases.py`.

- [ ] **Step 4: Fast suite and lint** → all pass.

- [ ] **Step 5: First real run** in WSL from dev-tools root: `wsl.exe -- python3 tidy/cases.py`.
  Expected: 7 ok. If a case differs: a flagged case not flagged means the case is wrong (fix the case so the bug is
  real, never the expectation). A `false` case that is flagged is a finding: record it in the ledger, set its
  expectation to the check that fired, and tell Brent (for `clone_leak` this settles the design's accepted risk).

- [ ] **Step 6: Slow test** `tests/test_sweep_cases_wsl.py`: runs `cases.py` through `wsl.exe` (as
  `test_tidy_wsl.py` does) → exit 0 and last line `cases: 7 ok, 0 failed`.

- [ ] **Step 7: Docs and task** — a "Rebuilt bug cases" part of the analyzer sweep section in
  `docs/how-it-works/tidy.md`: what a case is, the blind-spot list (generated by hand from `expected.toml` for now),
  how to add one. A VS Code task "sweep cases" (wsl `python3 ../coresoftware-devtools/tidy/cases.py`, run with
  `cwd` at dev-tools) and its label in `tests/test_vscode_tasks.py`. Stage all Task 2 files.
