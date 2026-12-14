# Coresoftware Debug Tools: split from dev-tools — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move bug hunting (sweep, rebuilt cases, audit, write-up) out of dev-tools into a new standalone public
repository, Coresoftware Debug Tools, then reshape it into an installable Linux tool with one finding format.

**Architecture:** Lift first (identical code, flat `tidy/` folder, reviewable as a diff against dev-tools), with a
scrub check and CI from the first commit; then package it (`csdebug`), make it Linux-only, add the finding format,
and finally delete the moved parts from dev-tools.

**Tech Stack:** Python 3.12 standard library at run time; pytest, ruff, pre-commit for development; clang-tidy and
run-clang-tidy (LLVM 20) from the sPHENIX stack on CVMFS; GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-13-bug-hunt-repo-design.md` (dev-tools).

## Global Constraints

- New repository folder: `coresoftware-debug-tools`, a sibling folder of the coresoftware checkout (`../coresoftware-debug-tools` from it); GitHub name `coresoftware-debug-tools`; no licence file.
- Claude never commits or pushes. Every "Stage" step leaves changes staged; Brent commits. No `#<PR>` in messages.
- Data rule: nothing from real data or private names in the repository; the CVMFS repository path and release names are allowed.
- Run time: Python 3.12 standard library only. Development pins: pytest, ruff, pre-commit, hash-pinned (`--require-hashes`).
- ruff: line length 120, target py312, rules F, B, I, RUF059 (as dev-tools).
- Files are written with LF line endings.
- No `wsl.exe` call anywhere in the new repository's code or tests; no `DEVTOOLS_` names.
- Every command runs inside Linux (WSL on Brent's machine): `cd` into the WSL path of that sibling folder.
- **Precondition (Brent):** the staged dev-tools work (tier-1 rules, write-up changes, audit drafts, this spec and plan) is committed first. Task 1 copies from that commit; its id is `SOURCE` below.

## Review Focus

1. A coresoftware checkout not named `coresoftware`, or with a space in its path: outputs and keys must still work (today `out_dir` uses `repo.name`).
2. Running a command outside a coresoftware checkout: one clear error line, exit 2, no traceback.
3. The scrub check on a binary or non-UTF-8 file: blocked by kind when it is a run-output kind, otherwise skipped, never a crash.
4. Audit files written before step 4 (no `source` field) still load after it.
5. CVMFS not mounted: stack tests skip with the reason; commands fail with one line naming the missing setup script.

Each has a test in the task that owns it (Tasks 1, 2, 5, 6, 7).

---

### Task 1: The lift

**Files:**
- Create (copied verbatim from dev-tools `SOURCE`): `tidy/{tidy,compile_commands,makefile_am,stack,sweep,cases,audit,writeup}.py`, `tidy/strict-checks.txt`, `tidy/cases/*`, `tests/test_{tidy,compile_commands,makefile_am,sweep,cases,audit,writeup}.py`, `tests/test_tidy_wsl.py` → `tests/test_tidy_stack.py`, `tests/test_sweep_cases_wsl.py` → `tests/test_sweep_cases_stack.py`, the fixtures those tests import from `tests/conftest.py` (only those), `audit/` (whole), `docs/design/2026-12-13-analyzer-sweep-v2-design.md`, `docs/design/2026-12-13-sweep-audit-and-write-up.md`.
- Create: `tidy/settings.py`, `tests/test_settings.py`, `pytest.ini`, `ruff.toml`, `requirements-dev.txt`, `config.example.toml`, `.gitignore`, `README.md`.
- Modify: `tidy/stack.py` (import only), the two stack tests.

**Interfaces:**
- Produces: `settings.load_config(path: Path | None = None) -> dict[str, str]`, keys `("SPHENIX_RELEASE", "PRIVATE_PATTERNS")`, override variable `CSDEBUG_CONFIG`, file `config.local.toml` at the repository root; constants `STACK`, `SETUP`, `DEFAULT_RELEASE` with dev-tools' values. pytest marker `stack`.

- [ ] **Step 1: `git init` the folder; copy the files above with `git show SOURCE:<path>` (bytes, LF).** Ruling (copy `audit/` whole instead of regenerating the 195 rule drafts): same content, simpler.
- [ ] **Step 2: Write `tests/test_settings.py`** (from dev-tools `tests/test_config.py`, keys reduced): `test_missing_file_gives_empty_values`, `test_unknown_key_refused` (`RuntimeError` naming the key), `test_override_variable` (`CSDEBUG_CONFIG` points at a temp file whose `SPHENIX_RELEASE = "ana.1"` is read).
- [ ] **Step 3: Run** `python3 -m pytest tests/test_settings.py -q` — Expected: FAIL, `No module named 'settings'`.
- [ ] **Step 4: Create `tidy/settings.py`**; change `stack.py`'s `devtools_config` import and `sys.path` line to `import settings`. Nothing else in `tidy/` changes.
- [ ] **Step 5: Stack tests launch `python3` directly** (`sys.executable`, `cwd=` the checkout) instead of `wsl.exe`; mark them `@pytest.mark.stack`; skip with reason "CVMFS stack not mounted" when `settings.SETUP` is not a file (Review Focus 5). `pytest.ini`: `pythonpath = tidy`, marker `stack`.
- [ ] **Step 6: `.venv`** — `python3 -m venv .venv && .venv/bin/pip install --require-hashes -r requirements-dev.txt` (pytest, ruff, pre-commit and dependencies, Linux wheels, hashes generated as dev-tools' header describes).
- [ ] **Step 7: Run** `.venv/bin/python -m pytest -q -m "not stack"` and `.venv/bin/ruff check . && .venv/bin/ruff format --check .` — Expected: all pass. Then `.venv/bin/python -m pytest -q -m stack` — Expected: pass (Brent's WSL has CVMFS).
- [ ] **Step 8: README** (what it is, install, the four commands as today, the data rule in two lines, "came from dev-tools `SOURCE`"); `.gitignore`: `config.local.toml`, `.venv/`, `__pycache__/`, `docs/sweep/`.
- [ ] **Step 9: Stage everything.**

### Task 2: Scrub check

**Files:** Create `checks/scrub.py`, `tests/test_scrub.py`, `.pre-commit-config.yaml`. Modify `pytest.ini` (`pythonpath = tidy checks`).

**Interfaces:** `scrub(files: dict[str, bytes], patterns: list[str]) -> list[str]` (one message per problem, `"<path>: <why>"`); `machine_patterns(env: Mapping[str, str]) -> list[str]` (copied from dev-tools `hooks/rules.py`); `main(argv: list[str]) -> int` (files from argv, patterns = `PRIVATE_PATTERNS` + machine patterns; exit 1 on any message).

- [ ] **Step 1: Tests:** `test_private_pattern_blocked` (pattern `secret-host` in `a.py` → one message naming `a.py`); `test_run_output_kinds_blocked` (`x.root`, `run.log`, `p.last.json`, `docs/sweep/write-up.md` each → message); `test_url_with_port_blocked` (`http://h.example:8080/x`); `test_ssh_key_name_blocked` (`id_ed25519`); `test_cvmfs_path_allowed` (`/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0` → no message); `test_binary_not_crashing` (bytes `b"\xff\xfe\x00"` in `a.bin` → no message, Review Focus 3).
- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_scrub.py -q` — Expected: FAIL, no module `scrub`.
- [ ] **Step 3: Implement** (text = bytes decoded with `errors="ignore"`; kinds by name before content).
- [ ] **Step 4: Run** — Expected: PASS. Then `.pre-commit-config.yaml`: local hook `scrub` (`entry: .venv/bin/python checks/scrub.py`, all files) plus ruff check and format; `.venv/bin/pre-commit run --all-files` — Expected: all pass on the lifted tree.
- [ ] **Step 5: Stage.**

### Task 3: CI

**Files:** Create `.github/workflows/ci.yml`; `tests/test_ci_workflow.py`.

- [ ] **Step 1: Test** `test_ci_runs_lint_tests_scrub`: parse the YAML as text; assert it runs `ruff check`, `ruff format --check`, `pytest -m "not stack"` and `checks/scrub.py`, on `push` and `pull_request`, and contains neither `cvmfs` mount steps nor a host with a port.
- [ ] **Step 2: Run** — Expected: FAIL (no file).
- [ ] **Step 3: Write the workflow:** `ubuntu-24.04`, Python 3.12, `pip install --require-hashes -r requirements-dev.txt`, the four commands; scrub over `git ls-files`.
- [ ] **Step 4: Run** — Expected: PASS. Ruling: the CI cases job moves to Task 6, because `cases.py` needs the stack until Task 6 makes the toolchain configurable — costs nothing, the job was informational anyway.
- [ ] **Step 5: Stage.**

### Task 4: Step-1 done-check (no code)

- [ ] **Step 1:** In one coresoftware checkout at one commit, run dev-tools' `tidy/sweep.py --package offline/packages/KFParticle_sPHENIX` and the new repo's; a throwaway script in the session scratchpad compares the two `.last.json` files by `(file, check, normalised message)` and count. Expected: identical. Also run the new repo's `tidy/cases.py` — Expected: `cases: N ok, 0 failed`.
- [ ] **Step 2:** Show Brent the full staged file list (`git -C <new repo> diff --cached --name-only`) and the scrub result. **Stop here for Brent: he commits, creates the GitHub repository, pushes, turns on Actions.** Tasks 5–8 start after his first push.

### Task 5: Package and one command (step 2, light review)

**Files:** Move `tidy/*.py` → `csdebug/` (`tidy.py` → `csdebug/clang_tidy.py`), `checks/scrub.py` → `csdebug/scrub.py`, `tidy/cases/` → `csdebug/cases/`, `tidy/strict-checks.txt` → `csdebug/`; create `pyproject.toml`, `csdebug/__init__.py`, `csdebug/__main__.py`, `csdebug/cli.py`, `tests/test_cli.py`.

**Interfaces:** command `csdebug` (`[project.scripts] csdebug = "csdebug.cli:main"`), subcommands `sweep`, `cases`, `audit`, `writeup`, `scrub`, each passing the remaining argv to that module's existing `main(argv) -> int`.

- [ ] **Step 1: Tests:** `test_subcommands_listed` (`main(["--help"])` output names all five); `test_outside_checkout_one_line` (`main(["sweep"])` with cwd a temp folder → exit 2, stderr one line, no `Traceback`; Review Focus 2).
- [ ] **Step 2: Run** — Expected: FAIL (no package).
- [ ] **Step 3: Move with `git mv`**, imports become `from csdebug import ...`; `pip install -e .` into `.venv`; `pytest.ini` pythonpath removed; README commands become `csdebug <sub>`.
- [ ] **Step 4: Run the whole suite and `pre-commit run --all-files`** — Expected: all pass, same test count as before plus the new ones.
- [ ] **Step 5: Stage.**

### Task 6: Linux only (step 3, full review)

**Files:** Modify `csdebug/settings.py`, `csdebug/stack.py`, `csdebug/compile_commands.py`, docstrings, README, `.github/workflows/ci.yml`; tests in `tests/test_settings.py`, `tests/test_compile_commands.py`.

**Interfaces:** settings key `STACK` (default `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0`; the value `none` means clang-tidy and run-clang-tidy from `PATH` and no release headers); `cache_dir() -> Path` = `$XDG_CACHE_HOME/csdebug` else `~/.cache/csdebug`; `out_dir(repo: Path) -> Path` = `cache_dir() / <checkout name>-<8 hex of the resolved path's sha256>`.

- [ ] **Step 1: Tests:** `test_cache_dir_respects_xdg`; `test_out_dir_differs_for_same_named_checkouts` and `test_out_dir_with_space_in_path` (Review Focus 1); `test_stack_none_uses_path_tools`; `test_missing_setup_one_line` (STACK pointing at an empty folder → `RuntimeError` naming the setup script; Review Focus 5); `test_no_wsl_mentions` (no `wsl` in any `csdebug/*.py`, case-insensitive).
- [ ] **Step 2: Run** — Expected: FAIL on each.
- [ ] **Step 3: Implement**; outputs move from `~/kfpcheck/tidy/<name>`; README: one line "Windows: run inside WSL".
- [ ] **Step 4: CI cases job:** container with LLVM 20 and GCC 14 libstdc++, `STACK=none`, `csdebug cases`, `continue-on-error: true`; extend `test_ci_workflow.py` to assert the job exists and is informational.
- [ ] **Step 5: Run the suite, the stack tests and a KFP sweep** — Expected: all pass; the KFP sweep's hits equal Task 4's.
- [ ] **Step 6: Stage.**

### Task 7: Finding format (step 4, full review)

**Files:** Create `csdebug/finding.py`, `tests/test_finding.py`; modify `sweep.py` (last-run writing), `audit.py` (`Entry`, `hits`, key), `writeup.py` (reads findings).

**Interfaces:**
```python
@dataclass(frozen=True)
class Finding:
    source: str            # "static" now; later "runtime", "mining", "physics"
    file: str              # checkout-relative, or absolute outside the checkout
    line: int
    col: int
    check: str             # analyzer check or rule name
    message: str
    evidence: tuple        # static: the analyzer paths, as today's "paths"
    @property
    def key(self) -> tuple[str, str, str, str]: ...  # (source, file, check, message with "line N")
def to_json(findings: list[Finding]) -> dict: ...   # {"version": 1, "findings": [...]}
def from_json(data: dict) -> list[Finding]: ...
```
Audit `Entry` gains `source: str = "static"`; its key becomes `(source, file, check, message)`. Ruling: a default instead of a conversion script, so every existing audit file loads unchanged (Review Focus 4) — costs one optional field.

- [ ] **Step 1: Tests:** `test_round_trip` (to_json → from_json equal); `test_key_normalises_line_numbers`; `test_old_audit_file_loads` (an audit file without `source` loads, keys carry `"static"`); `test_last_run_has_findings` (sweep's last-run file has `version` 1 and `findings`); `test_writeup_same_text_from_findings` (a fixed run renders the same write-up text as before the change).
- [ ] **Step 2: Run** — Expected: FAIL.
- [ ] **Step 3: Implement**; `sweep.py` keeps its run-level fields (`files`, `not_built`, `failed`, `failed_built`, `release`, `finished`) beside `findings`.
- [ ] **Step 4: Run the suite and a KFP sweep + write-up** — Expected: pass; the write-up's text matches the pre-change one apart from the run time.
- [ ] **Step 5: Stage.**

### Task 8: dev-tools cleanup (step 5, light review)

Starts only after Brent has pushed the new repository with Tasks 1–4.

**Files (dev-tools):** delete `tidy/sweep.py`, `tidy/cases.py`, `tidy/audit.py`, `tidy/writeup.py`, `tidy/cases/`, `audit/`, `docs/sweep/`, `tests/test_sweep.py`, `tests/test_sweep_cases_wsl.py`, `tests/test_cases.py`, `tests/test_audit.py`, `tests/test_writeup.py`, the sweep tests in `tests/test_tidy_wsl.py`; modify `vscode/tasks.json` (drop "sweep audit stubs", "sweep write-up" and any sweep task), `tests/test_vscode_tasks.py` (labels list), README and `docs/how-it-works/tidy.md` (sweep sections → one line pointing to the new repository).

- [ ] **Step 1:** Update `tests/test_vscode_tasks.py` to the reduced label list. Run — Expected: FAIL (tasks still listed).
- [ ] **Step 2:** Delete and edit as listed.
- [ ] **Step 3:** Run dev-tools' fast suite and `pre-commit run --all-files` — Expected: all pass; `git grep -n -E "sweep\.py|writeup\.py|audit\.py|cases\.py"` finds only the pointer line and design history.
- [ ] **Step 4: Stage.**
