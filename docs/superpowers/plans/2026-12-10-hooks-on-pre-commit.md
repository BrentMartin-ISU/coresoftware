# Hooks on pre-commit (Part 1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the bash/awk git hooks in `dev-tools` with Python hooks run by the pre-commit framework, with the same
rules and the same messages, then switch the coresoftware clone over.

**Architecture:**
- **Two pygrep hooks:** no CR, and a final newline.
- **Four stdlib-only Python scripts** in `hooks/`:
  - `project-rules`: R1–R3 and R5 on the added lines of the staged diff;
  - `commit-msg`: R4;
  - `clang-format-warn`: warn only;
  - `pre-push`: clang-tidy through WSL.
- **One `.pre-commit-config.yaml`** in dev-tools. Every hook is `repo: local`, and its entry is a path relative to the
  root of the repo being committed: `../coresoftware-devtools/hooks/…`.
- **pre-commit and pytest** come from a hash-pinned requirements file, installed into a git-ignored virtual environment.

**Tech Stack:**
- Python 3.12 (Windows, standard library only in the hooks);
- pre-commit, pytest;
- Git for Windows;
- WSL Ubuntu for clang-tidy, through the existing `tidy/run_tidy.sh` until Part 2 replaces it.

**Spec:** `docs/superpowers/specs/2026-12-10-devtools-migration-design.md`, "Part 1: hooks on pre-commit". The design
exam outcomes are part of the spec.

## Revision 2026-12-10: size check (Brent asked whether ~400 lines of Python are needed)

This revision supersedes the tasks below where they differ.

- **R4 becomes `pygrep`** at the commit-msg stage: pre-commit passes the message file. Task 3 has no script; its 8
  cases become end-to-end tests in Task 6. The regex skips lines starting with `#`, via `^(?!#)` per line.
- **The pre-push clang-tidy moves to Part 2.** The stack ships `clang-tidy-diff.py`, which runs clang-tidy on a
  diff's changed lines only and needs `compile_commands.json` (Part 2). Task 5 is removed from Part 1. Task 7
  instead installs a 1-line `.git/hooks/pre-push` shim, `exec bash ../coresoftware-devtools/hooks/pre-push "$@"`, so
  today's bash pre-push keeps running until Part 2. The bash `hooks/pre-push` is not deleted in Task 7.
- **R1–R3 stay on added lines,** because master KFP has `exit(1)` at `KFParticle_Container.cc:94`. R5 stays in the
  same script.
- **Expected Python in Part 1:** about 110 lines (rules about 80, clang-format-warn about 30), plus tests.

## Global Constraints

- **Where things run.** Hooks run under Windows git from VS Code, on Windows Python 3.12. Hook scripts use the
  standard library only.
- **Line endings.** `core.autocrlf=false` is already set in the clone (2026-12-10), so the working tree equals the
  index. Files are written with LF; check with `file` or `git ls-files --eol` after every edit.
- **No downloads at hook install.** Every hook is `repo: local`. pip installs only with `--require-hashes` from
  `requirements-hooks.txt`.
- **Hook entries.** They are relative: `python ../coresoftware-devtools/hooks/<script>.py`. No absolute or user path
  appears in any tracked file; R5 refuses it.
- **Messages.** The rule ids and texts stay as today. Tests match `R1`, `R2`, `R3`, `R5`, `K.cc:9`, `Big.cc:3001` and
  `link`. Output goes to stderr.
- **Private values.** They live only in `config.local.toml`, which is git-ignored. `config.example.toml` holds
  placeholders. The existing shell `config.local` stays until Part 2, because `tidy/run_tidy.sh` still reads it.
- **No commits by Claude.** Every "Commit" step means: stage the files and leave them for Brent.
- **Old hooks stay active** (`core.hooksPath`) until Task 7 switches over.

## Review Focus

1. **A merge from master adding thousands of lines** must finish within 20 s and must not refuse upstream's own code.
   This is pinned by the 3000-line test in Task 2.
2. **A commit made inside the dev-tools worktree** must resolve `../coresoftware-devtools/hooks/…` too. This is pinned
   in Task 6.
3. **A path that git quotes** in the diff (a space or a non-ASCII name, such as `"b/a b.cc"`) must still be parsed,
   with the rules applied. This is pinned in Task 2.
4. **Staged binary files and deleted files** must not be refused for CRs or a missing final newline, and the rules
   must ignore them. This is pinned in Task 6 for binary files and Task 2 for deletions.
5. **The pre-push hook when WSL or the distro can't start** must refuse with a clear message, not pass silently.
   This is pinned in Task 5.

---

### Task 1: Python toolchain and config

**Files:**
- Create: `requirements-hooks.txt`, `config.example.toml`, `hooks/devtools_config.py`, `tests/test_config.py`,
  `pytest.ini`
- Modify: `.gitignore` (add `.venv/`, `config.local.toml`, `__pycache__/`)

**Interfaces:**
- Produces: `load_config(path: Path | None = None) -> dict[str, str]`. The keys are `LLVM_BIN`, `WSL_DISTRO`,
  `SPHENIX_RELEASE` and `PRIVATE_PATTERNS`, and every missing key defaults to `""`.
  - The path is chosen in this order: the argument, then the `DEVTOOLS_CONFIG` environment variable, then
    `<dev-tools>/config.local.toml`.
  - An unknown key raises `ValueError("unknown key in <path>: <key>")`.
  - A missing file returns all defaults.

- [ ] **Step 1:** Write `requirements-hooks.txt`.
  1. Run `python -m pip download --only-binary=:all: -d <scratch>/wheels pre-commit pytest` into the session
     scratchpad.
  2. Write one line per wheel: `name==version --hash=sha256:<pip hash output>`.
  3. Add a top comment saying the file was generated this way, and the date.
- [ ] **Step 2:** Create the environment and confirm the pin works:
  `python -m venv .venv && .venv/Scripts/python -m pip install --require-hashes -r requirements-hooks.txt`.
  Expected: the install succeeds and `.venv/Scripts/pre-commit --version` prints the pinned version.
- [ ] **Step 3:** Write the failing tests in `tests/test_config.py`:
  - `test_missing_file_gives_defaults`: `load_config(tmp/"none.toml") == {"LLVM_BIN": "", "WSL_DISTRO": "", "SPHENIX_RELEASE": "", "PRIVATE_PATTERNS": ""}`.
  - `test_values_read`: a file with `PRIVATE_PATTERNS = 'a[.]b'` gives `["PRIVATE_PATTERNS"] == "a[.]b"`.
  - `test_unknown_key_refused`: `FOO = "x"` raises `ValueError` matching `unknown key`.
  - `test_env_override`: with `DEVTOOLS_CONFIG` pointing to a file, `load_config()` reads that file.
- [ ] **Step 4:** Run `.venv/Scripts/python -m pytest tests/test_config.py -q`. Expected: FAIL, because
  `devtools_config` doesn't exist.
- [ ] **Step 5:** Implement `hooks/devtools_config.py` with `tomllib`. Write `config.example.toml` with the four keys,
  placeholders and one comment line each (from today's `config.example`). Create Brent's `config.local.toml` from his
  `config.local` values: `PRIVATE_PATTERNS`, `LLVM_BIN`, `WSL_DISTRO` and `SPHENIX_RELEASE`, where present. Never show
  its contents.
- [ ] **Step 6:** Run the tests. Expected: 4 passed. `pytest.ini` sets `testpaths = tests` and declares the `slow`
  marker.
- [ ] **Step 7: Commit** (stage): the requirements, example config, loader, tests, `pytest.ini` and `.gitignore`.

### Task 2: project-rules (R1–R3, R5 on added lines)

**Files:**
- Create: `hooks/rules.py`, `tests/conftest.py`, `tests/test_rules.py`

**Interfaces:**
- Consumes: `load_config()` (Task 1).
- Produces:
  - `AddedLine(file: str, line: int, text: str, function: str)` (a NamedTuple);
  - `parse_added(diff: str) -> list[AddedLine]`. It parses `git diff --cached --function-context --no-color
    --no-ext-diff -U…` output and unquotes git-quoted paths. `function` is the last line seen in the hunk that starts
    at column 0 with `[A-Za-z_]`, contains `(`, and does not end with `;`. This is today's awk rule;
  - `kfp_rule_hits(lines: list[AddedLine]) -> list[str]`;
  - `private_rule_hits(lines: list[AddedLine], patterns: list[str]) -> list[str]`;
  - `machine_patterns(env: Mapping[str, str]) -> list[str]`: `[Uu]sers[/\\]+<USERPROFILE basename>`,
    `/home/<USERNAME>([/"' ]|$)` and `<COMPUTERNAME>`, each escaped;
  - `main() -> int`: 0 for clean, 1 for refused. It prints `pre-commit: project rules broken by added lines:`, the
    indented hits, then `pre-commit: commit refused (fix the files above, or skip once with git commit --no-verify)`;
  - `tests/conftest.py` fixture `repo(tmp_path) -> Path`: a git repo with `core.autocrlf false`, `user.email t@t`,
    and the base `offline/packages/KFParticle_sPHENIX/K.cc` from `hooks/tests/test_rules.sh`, committed.

Rule texts are copied from `hooks/pre-commit`:
- `R1 <file>:<line>: Fun4AllReturnCodes::<NAME> (KFParticle returns only EVENT_OK or DONOTREGISTERSUBSYSTEM)`;
- `R2 …: DONOTREGISTERSUBSYSTEM in InitRun (Fun4AllServer exits on any non-EVENT_OK code there; disable the module instead)`;
- `R3 …: exit/abort in KFParticle (a failing KFP must not end the job; return DONOTREGISTERSUBSYSTEM from Init)`;
- `R5 <file>:<line>: a private path or host (this machine, or PRIVATE_PATTERNS in the config)`.

R1–R3 apply only under `offline/packages/KFParticle_sPHENIX/`. They ignore everything after `//` on the line. The R3
regex is `(^|[^A-Za-z0-9_])(std::)?(exit|abort|_Exit|quick_exit)\s*\(`, or `gSystem->Exit\s*\(`. R5 is one combined
regex over every added line.

- [ ] **Step 1:** Write the failing tests in `tests/test_rules.py`, one per case of `hooks/tests/test_rules.sh`, with
  the same names and expectations. Each test stages the edit, runs `python hooks/rules.py` in the repo with
  `DEVTOOLS_CONFIG` pointing to a temp config with `PRIVATE_PATTERNS = 'secret-gw[.]example'`, and asserts the exit
  code and output text:
  - no hit (the old ABORTRUN is not reported) → 0;
  - ABORTEVENT → 1 with `R1`;
  - in a comment → 0;
  - DONOTREGISTERSUBSYSTEM in Init → 0;
  - in InitRun → 1 with `R2` and `K.cc:9`;
  - `exit(1);` → 1 with `R3`;
  - `m_exitCode = 2; bool exited = false;` → 0;
  - outside KFP → 0;
  - the user folder → 1 with `R5`;
  - the CVMFS repository path → 0;
  - `secret-gw.example` → 1 with `R5`;
  - 3000 lines plus a `/home/<USERNAME>/x` line → 1 with `Big.cc:3001`, in ≤ 20 s.

  Add the Review Focus cases:
  - `test_quoted_path`: a file `offline/packages/KFParticle_sPHENIX/a b.cc` adding `exit(1);` → 1 with `R3`;
  - `test_deletion_ignored`: deleting `K.cc` (which holds ABORTRUN) → 0.
- [ ] **Step 2:** Run `.venv/Scripts/python -m pytest tests/test_rules.py -q`. Expected: all fail, because
  `rules.py` doesn't exist.
- [ ] **Step 3:** Implement `hooks/rules.py` with the interfaces above. It runs `git diff` twice through `subprocess`:
  KFP with `--function-context`, everything with `-U0`.
- [ ] **Step 4:** Run the tests. Expected: 14 passed, with the 3000-line case under 20 s.
- [ ] **Step 5: Commit** (stage).

### Task 3: commit-msg (R4): SUPERSEDED, now pygrep in Task 6 (see Revision)

**Files:**
- Create: `hooks/commit_msg.py`, `tests/test_commit_msg.py`

**Interfaces:**
- Produces: `refs_in(message: str) -> list[str]`, giving hit lines as `line <n>: <match>`, ignoring lines that
  start with `#`. Also `main(argv) -> int`, which reads the file named in `argv[1]`.
- The regexes are copied from `hooks/commit-msg`:
  - `(^|[^&A-Za-z0-9_/])#[0-9]+\b`;
  - `github\.com/\S+/(pull|issues)/[0-9]+|[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#[0-9]+|\bGH-[0-9]+`.

  Link hits carry `(a link or reference)`. The refusal message is the same as today's.

- [ ] **Step 1:** Write the failing tests: the 7 commit-msg cases of `test_rules.sh`, with the same messages and
  expectations. `PR 4554` → 0; `(#4554)` → 1; PR link → 1 with `link`; issue link → 1 with `link`;
  `owner/repo#4554` → 1 with `link`; `GH-4554` → 1 with `link`; a repo link without a number → 0. Add
  `test_comment_lines_ignored`: `# see #12` only → 0.
- [ ] **Step 2:** Run them. Expected: FAIL (no module).
- [ ] **Step 3:** Implement `hooks/commit_msg.py`.
- [ ] **Step 4:** Run them. Expected: 8 passed.
- [ ] **Step 5: Commit** (stage).

### Task 4: clang-format-warn

**Files:**
- Create: `hooks/clang_format_warn.py`, `tests/test_clang_format_warn.py`

**Interfaces:**
- Consumes: `load_config()["LLVM_BIN"]`.
- Produces: `changed_ranges(diff_u0: str) -> list[tuple[int, int]]`, the new-side ranges `(first, last)` with
  0-length hunks skipped. Also `main() -> int`, which **always returns 0**.
  - For each staged C++ file (`.cc .cpp .cxx .C .h .hh .hpp`), it runs `clang-format --style=file
    --assume-filename=<f> --lines=a:b…` on the staged blob (`git show :<f>`).
  - When the output differs, it prints `pre-commit: WARNING clang-format would change these changed lines in <f>:` and
    the first 20 diff lines.
  - When `clang-format` isn't found in `LLVM_BIN`, it does nothing.

- [ ] **Step 1:** Write the failing tests:
  - `test_changed_ranges` on a canned diff: `@@ -3,0 +4,2 @@` → `[(4, 5)]`; `@@ -1 +1 @@` → `[(1, 1)]`;
    `@@ -5,2 +4,0 @@` → `[]`;
  - `test_warns_on_bad_format`: needs clang-format, and is skipped if `LLVM_BIN` has none. It stages
    `int  f( ){return 1;}` in a repo with a `.clang-format` of `BasedOnStyle: LLVM` → exit 0, output contains
    `WARNING clang-format`;
  - `test_silent_without_clang_format`: `LLVM_BIN` points to an empty folder → exit 0, no output.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run them. Expected: pass (or 1 skipped, where clang-format is absent).
- [ ] **Step 5: Commit** (stage).

### Task 5: pre-push: MOVED TO PART 2 (clang-tidy-diff.py; see Revision)

**Files:**
- Create: `hooks/pre_push.py`, `tests/test_pre_push.py`, `tests/fixtures/tidy_log.txt`

**Interfaces:**
- Consumes: `load_config()` (`WSL_DISTRO`, default `Ubuntu`) and `tidy/run_tidy.sh` (run inside WSL, unchanged in
  Part 1).
- Produces:
  - `to_wsl(path: Path) -> str`: `C:\x\y` → `/mnt/c/x/y`;
  - `changed_lines(diff_u0: str) -> set[str]`: a set of `path:line`;
  - `parse_log(text: str, repo: str) -> list[str]`: warning and error lines, normalised to `path:line message [checks]`
    with repo-relative paths;
  - `split_warnings(warns: list[str], ci: set[str], strict: set[str]) -> tuple[list[str], list[str]]`: a warning is
    strict-only when one of its check names is in `strict` and none is in `ci`;
  - `main() -> int`.

  `main` behaves like `hooks/pre-push`, with the same message texts:
  - It reads the pushed range from pre-commit's environment: `PRE_COMMIT_TO_REF` is the local SHA.
  - It skips with a message when the SHA isn't HEAD, when there's no merge-base with `upstream/master`, when no C++
    files changed, or when changed files have uncommitted edits.
  - For each changed `.cc`, it runs `wsl.exe -d <distro> -- bash <to_wsl(run_tidy.sh)> <file>`, with
    `CORESOFTWARE_WSL`, `EXTRA_CHECKS` and `HEADER_FILTER` passed through `WSLENV`.
  - It refuses (returns 1) on compile errors or CI warnings on changed lines.
  - It reports older warnings and strict hits, and appends strict hits to `tidy/logs/strict-last-push.log`.
  - If WSL fails to start or no log appears, it prints `pre-push: no clang-tidy log for <f> (WSL: <stderr first
    line>)` and returns 1.

- [ ] **Step 1:** Write the failing unit tests:
  - `test_to_wsl`;
  - `test_changed_lines` on a canned diff;
  - `test_parse_log` on `tests/fixtures/tidy_log.txt`. That's a synthetic log: 2 warnings, 1 error and a
    `[clang-tidy-config]` line, which is dropped;
  - `test_split_warnings` (ci / strict / both);
  - `test_skips_when_not_head` → 0 and `not HEAD` in the output;
  - `test_wsl_unavailable_refuses`: `WSL_DISTRO = "NoSuchDistro"` with one changed `.cc` → 1 and
    `no clang-tidy log`.
- [ ] **Step 2:** Write the slow test, `@pytest.mark.slow test_refuses_ci_warning_on_changed_line`:
  1. Build a mini repo with the real `.clang-tidy` from `../coresoftware`, as `tidy/tests/test_run_tidy.sh` does.
  2. Commit a base and an `upstream/master` ref, then a branch adding `int __reserved_name = 1;` in `pkg/Bad.cc`.
  3. Run `main()` with `PRE_COMMIT_TO_REF=HEAD`.
  4. Expected: 1, with `bugprone-reserved-identifier` in the output.
- [ ] **Step 3:** Run `pytest tests/test_pre_push.py -q -m "not slow"`. Expected: FAIL (no module).
- [ ] **Step 4:** Implement.
- [ ] **Step 5:** Run the unit tests, then `pytest tests/test_pre_push.py -q -m slow` (about 2 min). Expected: all pass.
- [ ] **Step 6: Commit** (stage).

### Task 6: .pre-commit-config.yaml and the end-to-end test

**Files:**
- Create: `.pre-commit-config.yaml`, `tests/test_precommit_e2e.py`

**Interfaces:**
- Consumes: the four scripts (Tasks 2–5).
- Produces: the config. Every hook is `repo: local`.

| id | language | entry / args | stages | other |
|---|---|---|---|---|
| `no-cr` | `pygrep` | `\r` | pre-commit | `types: [text]` |
| `final-newline` | `pygrep` | `\A\Z\|\n\Z` (empty file, or ends in a newline), `args: [--multiline, --negate]` | pre-commit | `types: [text]` |
| `project-rules` | `system` | `python ../coresoftware-devtools/hooks/rules.py` | pre-commit | `pass_filenames: false`, `always_run: true` |
| `clang-format-warn` | `system` | `python ../coresoftware-devtools/hooks/clang_format_warn.py` | pre-commit | `pass_filenames: false`, `always_run: true`, `verbose: true` (the script picks the C++ files itself; pre-commit's file types may not tag `.C`) |
| `no-pr-refs` | `pygrep` | `^(?!#).*((^|[^&A-Za-z0-9_/])#[0-9]+\b|github\.com/\S+/(pull|issues)/[0-9]+|[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#[0-9]+|\bGH-[0-9]+)` (pipes are regex alternation) | commit-msg | |

If the pinned pre-commit warns that `system` is deprecated in favour of `unsupported`, use the name the pinned
version expects, and record a Ruling.

- [ ] **Step 1:** Write the failing end-to-end tests. The fixture `layout(tmp_path)` creates
  `tmp/coresoftware-devtools/` (a copy of `hooks/` and `.pre-commit-config.yaml`) and `tmp/coresoftware/` (a git
  repo with `autocrlf false`). It then runs `pre-commit install -c <abs config> -t pre-commit -t commit-msg` in
  `tmp/coresoftware`. Tests, each a real `git commit`:
  - `test_clean_commit_passes`;
  - `test_cr_refused` (a file with `a\r\n`, output contains `no-cr`);
  - `test_missing_final_newline_refused`;
  - `test_empty_file_passes`;
  - `test_binary_with_cr_passes` (bytes `\x00\r\n`);
  - `test_r1_refused` (output `R1`);
  - `test_commit_msg_ref_refused` (`-m "fix (#12)"`);
  - `test_entry_cwd_is_repo_root`: in a worktree created at `tmp/wt` with `git worktree add ../wt`, a commit with an
    R3 hit is refused (`R3`). That proves `../coresoftware-devtools/…` resolves from a worktree root too.
- [ ] **Step 2:** Run them. Expected: FAIL (there's no config yet).
- [ ] **Step 3:** Write `.pre-commit-config.yaml` per the table.
- [ ] **Step 4:** Run the whole suite, `pytest -q -m "not slow"`. Expected: all pass. Then compare against the old
  hooks: `bash hooks/tests/test_rules.sh` still passes (21), so both pass the same cases.
- [ ] **Step 5: Commit** (stage).

### Task 7: switch the clone over, and the how-it-works note

**Files:**
- Create: `docs/how-it-works/hooks.md`
- Modify: `README.md`, `hooks/README.md` (install and skip instructions)
- Delete (after the switch is verified): `hooks/pre-commit`, `hooks/commit-msg`, `hooks/pre-push`,
  `hooks/tests/test_rules.sh`

- [ ] **Step 1:** Ask Brent for a yes before switching. It changes how every commit in the three worktrees is checked.
- [ ] **Step 2:** Switch over:
  1. `git -C ../coresoftware config --unset core.hooksPath`;
  2. `../coresoftware-devtools/.venv/Scripts/pre-commit install -c <absolute path of .pre-commit-config.yaml>
     -t pre-commit -t commit-msg -t pre-push`, run in `../coresoftware`.

  Check that the installed hook script holds the absolute config path, and record whether pre-commit kept it
  absolute.
- [ ] **Step 3:** Verify without committing:
  1. In `../coresoftware`, stage a scratch file `offline/packages/KFParticle_sPHENIX/zz_scratch.cc` containing
     `exit(1);`.
  2. Run `pre-commit run -c <config> --hook-stage pre-commit`. Expected: `project-rules` fails with `R3`.
  3. Unstage and delete the scratch file.
  4. Run `pre-commit run -c <config> --hook-stage commit-msg --commit-msg-filename <file with "x (#1)">`. Expected:
     refused.
  5. Run `git status` in all three worktrees. Expected: clean, as before.
- [ ] **Step 4:** Rollback, written into `hooks.md`: `pre-commit uninstall -t pre-commit -t commit-msg -t pre-push`,
  then `git config core.hooksPath <dev-tools>/hooks` (with the old scripts restored from git).
- [ ] **Step 5:** Write `docs/how-it-works/hooks.md` in plain terms, for a reader new to pre-commit:
  - what runs when (commit, message, push);
  - where each rule lives;
  - why the paths are relative;
  - how to skip one hook (`SKIP=clang-format-warn git commit …`) or all of them (`--no-verify`);
  - how to add a rule;
  - why line endings are now LF on disk (and that an autoconverter can be added if Windows tools keep writing CRLF).

  Update both READMEs.
- [ ] **Step 6:** Delete the old bash hooks and `hooks/tests/test_rules.sh`, which the pytest suite now covers. Run
  `pytest -q -m "not slow"`. Expected: all pass.
- [ ] **Step 7: Commit** (stage). Then the hands-on walkthrough with Brent: one real commit and one push of his,
  with the note open.
