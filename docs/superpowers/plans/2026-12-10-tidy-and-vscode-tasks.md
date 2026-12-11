# Tidy on compile_commands.json, and VS Code tasks: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or
> superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** replace the bash pre-push hook and `tidy/run_tidy.sh` with Python on the stack's `run-clang-tidy` and a
generated `compile_commands.json`, and start tidy and the KFP check from VS Code tasks.

**Architecture:** Two sides, as now.
- **WSL side** (stack Python, stdlib only): `tidy/` sources the sPHENIX setup once, writes `compile_commands.json`
  into the WSL work folder, runs `run-clang-tidy`, and prints the diagnostics with repo-relative paths, as text or as
  JSON.
- **Windows side**: `hooks/pre_push.py` is a pre-commit hook at the `pre-push` stage. It decides whether to run,
  builds the branch's changed lines with the Part 1 diff parser, calls the WSL side through `wsl.exe --cd`, and
  refuses on CI warnings or compile errors on changed lines.

VS Code tasks call the same two entry points, plus the old harness's `check.ps1` until Part 3's cutover.

**Tech Stack:**
- Python: Windows 3.12 (`.venv`) for the hook. WSL's own `python3` (3.14, stdlib only) runs `tidy/`; the stack
  environment is used only for the child processes (`clang-tidy`, `run-clang-tidy`), via `stack_env`.
- The stack's `run-clang-tidy` and `clang-tidy` (LLVM 20.1.8, `/cvmfs/.../opt/sphenix/utils/bin`).
- pre-commit 4.7.0, pytest 9.2.0, VS Code `tasks.json`.

**Spec:** `docs/superpowers/specs/2026-12-10-devtools-migration-design.md`, section "Part 2".

## Global Constraints

- Python instead of bash: no new bash file. The one place bash stays is `bash -c 'source <setup> …; env -0'`, which
  reads the stack environment (spec: "It reads the stack environment by running the setup script once").
- Standard library only, on both sides. Nothing is installed in WSL.
- The CI job's flags, unchanged: `-Wall -Werror -Wshadow -Wno-dangling -std=c++20`, `--gcc-toolchain=<stack gcc
  root>`, `-DHomogeneousField`. Then the repo include paths (`-I<dir of the file>`, `-Ioffline/packages/KFParticle_sPHENIX`,
  `-Ioffline/framework`, `-Ioffline/packages`, `-Isimulation/g4simulation`, `-Igenerators`, `-I<fwd>`). Then
  `-isystem` `$OFFLINE_MAIN/include`, `$ROOTSYS/include`, `$OPT_SPHENIX/include`, `$OPT_SPHENIX/include/eigen3`.
- Forwarding headers, as now:
  - `calotrigger/TriggerAnalyzer.h` → `offline/packages/trigger/TriggerAnalyzer.h`;
  - `calotrigger/TriggerRunInfo.h` → `offline/packages/trigger/TriggerRunInfo.h`;
  - `dedxfitter/bethe_bloch.h` → `calibrations/tpc/dEdx/bethe_bloch.h`.
- Setup script: `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/bin/sphenix_setup.sh -n <release>`.
  The release comes from `SPHENIX_RELEASE` in `config.local.toml`, default `ana.590`. The distro comes from
  `WSL_DISTRO`, default `Ubuntu`.
- Generated files go to the WSL work folder `~/kfpcheck/tidy/<checkout folder name>/` (one per worktree), never into a
  checkout.
- Privacy: nothing private in a tracked file. The CVMFS repository path is public; hosts and user names are not.
- Every hook prints to stderr (VS Code shows only stderr when a push fails).
- Existing behaviour is kept unless a line below says it is dropped:
  - refuse on a compile error anywhere in a checked file, or a CI warning on a changed line;
  - report the count of older warnings, and the stricter checks' hits on changed lines (report only);
  - also write those stricter hits to `tidy/logs/strict-last-push.log`, emptied at the start of each push;
  - skip with a one-line reason when the pushed commit isn't HEAD, the changed files have uncommitted edits, or
    there is no merge-base with `upstream/master`;
  - print one line on every path (pass, no C++, headers only).
- Dropped (dead or redundant): the hicpp-alias tag (it only appears with a clang-tidy without hicpp, and the stack's
  LLVM 20 has hicpp); the bash `config.local` and `config.example`; `LLVM_BIN` (Part 1 uses the pinned clang-format).
- No commits by Claude: "commit" steps stage for Brent.

## Review Focus

1. **A change that only deletes lines in a `.cc`** (an `#include` removed, so an unchanged line no longer compiles)
   must still be checked and refused. Pinned in Task 3 (`test_deletion_only_file_is_checked`) and in Task 2's
   slow test.
2. **WSL, the distro or CVMFS unavailable** must refuse the push with a message naming the cause, not pass silently.
   Pinned in Task 3 (`test_wsl_failure_refuses`).
3. **Paths:** the diagnostics print `/mnt/c/Users/...`, and git prints `offline/...`. Both must meet as repo-relative
   paths, also for another worktree (`coresoftware-eventeval`). Pinned in Task 2 (`test_paths_made_repo_relative`)
   and Task 1 (`test_out_dir_per_checkout`).
4. **Only headers changed:** no `.cc` to run, so it must pass with "only headers changed" and not call WSL. Pinned in
   Task 3.
5. **A warning that names a CI check and a stricter check** (`[a,b]`) counts as CI and can refuse, as now. Pinned in
   Task 3 (`test_classify_mixed_names_is_ci`).

---

### Task 1: `compile_commands.json` with the CI flags (WSL side)

**Files:**
- Create: `tidy/stack.py`, `tidy/compile_commands.py`
- Test: `tests/test_compile_commands.py`

**Interfaces:**
- Produces:
  - `tidy/stack.py`: `SETUP: str` (the setup script path above); `stack_env(release: str) -> dict[str, str]`, which
    runs `bash -c 'source "$0" -n "$1" >/dev/null 2>&1; env -0' SETUP release` and splits on NUL. It raises
    `RuntimeError("…not readable (is CVMFS mounted in WSL?)")` when SETUP is missing.
  - `tidy/compile_commands.py`:
    - `FWD: dict[str, str]` (installed include path → repo path, the three above);
    - `write_fwd(repo: Path, fwd: Path) -> None`;
    - `compile_args(repo: Path, file: str, env: Mapping[str, str], fwd: Path) -> list[str]` returns
      `["clang++", "-c", file, <the flags in Global Constraints order>]`. `file` is repo-relative; `-I` paths are
      repo-relative, as clang-tidy resolves them against the entry's `directory` = repo.
    - `out_dir(repo: Path) -> Path` = `~/kfpcheck/tidy/<repo.name>`;
    - `write(repo: Path, files: list[str], env: Mapping[str, str]) -> Path` writes `fwd/` and
      `compile_commands.json` (entries `{"directory": str(repo), "file": file, "arguments": [...]}`) into
      `out_dir(repo)` and returns that folder.
  - The gcc root for `--gcc-toolchain` is `dirname(dirname(<g++ found on env["PATH"]>))`, via
    `shutil.which("g++", path=env["PATH"])`.

- [ ] **Step 1: Write the failing tests** (they run on Windows: pure functions, a fake env, `tmp_path`):
  - `test_flags_in_ci_order`: `compile_args(Path("/r"), "offline/packages/KFParticle_sPHENIX/A.cc", env, Path("/f"))`
    with `env = {"OFFLINE_MAIN": "/o", "ROOTSYS": "/rs", "OPT_SPHENIX": "/os", "PATH": <tmp dir holding bin/g++>}`
    equals the exact list, in order: `clang++, -c, <file>, -Wall, -Werror, -Wshadow, -Wno-dangling, -std=c++20,
    --gcc-toolchain=<tmp root>, -DHomogeneousField, -Ioffline/packages/KFParticle_sPHENIX` (dir of the file),
    `-Ioffline/packages/KFParticle_sPHENIX, -Ioffline/framework, -Ioffline/packages, -Isimulation/g4simulation,
    -Igenerators, -I/f, -isystem, /o/include, -isystem, /rs/include, -isystem, /os/include, -isystem,
    /os/include/eigen3`.
  - `test_fwd_headers_point_into_the_checkout`: after `write_fwd(repo, fwd)`, `fwd/calotrigger/TriggerAnalyzer.h`
    reads `#include "<repo>/offline/packages/trigger/TriggerAnalyzer.h"\n`, and likewise for the other two.
  - `test_out_dir_per_checkout`: `out_dir(Path("/mnt/c/x/coresoftware-eventeval"))` ends with
    `kfpcheck/tidy/coresoftware-eventeval`, and differs from the one for `coresoftware`.
  - `test_write_makes_one_entry_per_file`: `write` (with `out_dir` monkeypatched to `tmp_path`) gives valid JSON
    with one entry per file, `directory` = repo.
  - `test_stack_env_without_cvmfs`: `stack_env` with `SETUP` monkeypatched to a missing path raises `RuntimeError`
    whose text contains `CVMFS`.
- [ ] **Step 2: Run them, expect FAIL** (`ModuleNotFoundError: compile_commands`). Run:
  `.venv/Scripts/python -m pytest -q tests/test_compile_commands.py`. `pytest.ini` gets `pythonpath = hooks tidy`.
- [ ] **Step 3: Implement** `tidy/stack.py` and `tidy/compile_commands.py` to the interfaces. The CLI
  `python3 tidy/compile_commands.py [FILE…]` (default: every `.cc` of `offline/packages/KFParticle_sPHENIX`), run from
  the checkout root, reads the release from the config (see Task 2's `release()`) and prints the folder written.
- [ ] **Step 4: Run the tests, expect PASS.**
- [ ] **Step 5: Probe in WSL** (`wsl.exe -d Ubuntu --cd <coresoftware> -- python3 ../coresoftware-devtools/tidy/compile_commands.py`).
  Expected: it prints `~/kfpcheck/tidy/coresoftware`; the JSON has one entry per KFP `.cc`; the `--gcc-toolchain`
  folder holds `bin/g++`.
- [ ] **Step 6: Stage** `tidy/stack.py tidy/compile_commands.py tests/test_compile_commands.py pytest.ini`.

### Task 2: `tidy/tidy.py`: run-clang-tidy, repo-relative output (WSL side)

**Files:**
- Create: `tidy/tidy.py`
- Test: `tests/test_tidy.py`

**Interfaces:**
- Consumes: Task 1 (`stack_env`, `write`, `out_dir`); `hooks/devtools_config.load_config` (imported by path from
  `../hooks`).
- Produces:
  - `Diagnostic(NamedTuple)`: `path: str, line: int, col: int, level: str` ("warning" | "error"), `message: str`,
    `checks: tuple[str, ...]` (the names inside the trailing `[...]`, empty if none).
  - `parse_diagnostics(text: str, repo: str) -> list[Diagnostic]`:
    - it reads lines matching `<path>:<line>:<col>: (warning|error): <message>`;
    - it makes the path repo-relative (with `repo` as prefix, case-insensitive, `\` read as `/`);
    - it drops duplicates (a header warning repeats once per `.cc`), keeping first-seen order.
  - `release() -> str` reads `SPHENIX_RELEASE` from the config, default `"ana.590"`.
  - CLI, run from the checkout root: `tidy.py [--json] [--checks LIST] [--header-filter RE] [FILE…]`.
    - Default files: every `.cc` of KFParticle_sPHENIX. Default header filter: `KFParticle_sPHENIX`.
    - It runs `run-clang-tidy -quiet -p <out_dir> -header-filter RE [-checks LIST] <file regexes>` with the stack
      env. Each file regex is `re.escape` of the absolute path, anchored with `$`.
    - Text mode prints `path:line:col: level: message [checks]`, one per line, then `tidy: N warnings, M errors in K
      files` to stderr. Exit 0.
    - `--json` prints one object: `{"version": "<clang-tidy --version line>", "ci_checks": [<clang-tidy
      --list-checks -p <out_dir> <first file>, the repo's .clang-tidy only>], "diagnostics": [<Diagnostic as dict>…]}`.
      Exit 0.
    - A tool failure (setup unreadable, `run-clang-tidy` missing, no output and non-zero exit) prints `tidy: <cause>`
      to stderr and exits 2.

- [ ] **Step 1: Write the failing tests** (Windows, pure):
  - `test_parse_warning_with_checks`: `"/mnt/c/U/coresoftware/offline/a/B.cc:12:3: warning: msg here [bugprone-x,cert-y]"`
    with repo `/mnt/c/U/coresoftware` → `Diagnostic("offline/a/B.cc", 12, 3, "warning", "msg here",
    ("bugprone-x", "cert-y"))`.
  - `test_paths_made_repo_relative`: a Windows path in another case (`C:\Users\u\Coresoftware\x\Y.h:1:1: warning: m
    [c]` with repo `c:/users/u/coresoftware`) → path `x/Y.h`.
  - `test_error_without_checks`: `"…/K.cc:5:1: error: unknown type name 'Foo'"` → level `error`, checks `()`.
  - `test_notes_and_chatter_ignored`: `note:` lines, `12 warnings generated.`, source snippets and `^` lines give
    nothing.
  - `test_header_warning_deduplicated`: the same header line twice → one Diagnostic.
- [ ] **Step 2: Run, expect FAIL** (`ModuleNotFoundError: tidy`).
- [ ] **Step 3: Implement `tidy/tidy.py`** to the interface.
- [ ] **Step 4: Run the fast tests, expect PASS.**
- [ ] **Step 5: Write two slow tests** (`@pytest.mark.slow`, in `tests/test_tidy_wsl.py`, `timeout` 600 s each).
  Each works in a `git clone --shared` of `../coresoftware` under `tmp_path` and runs `tidy.py --json` there through
  `wsl.exe`.
  - `test_same_findings_as_run_tidy`: on `offline/packages/KFParticle_sPHENIX/KFParticle_DST.cc`, the set of
    `(path, line, checks)` equals what `tidy/run_tidy.sh` writes to its log for the same file (parse the log with
    `parse_diagnostics`). This is the parity test. It is deleted with `run_tidy.sh` in Task 5, after it has passed
    once.
  - `test_deletion_breaks_compile`: delete the `#include "KFParticle_DST.h"` line of `KFParticle_DST.cc` in the
    clone. Expected: at least one `error` diagnostic in `KFParticle_DST.cc`.
- [ ] **Step 6: Run the slow tests, expect PASS** (`-m slow`). Record each run time in the ledger.
- [ ] **Step 7: Stage** `tidy/tidy.py tests/test_tidy.py tests/test_tidy_wsl.py`.

### Task 3: `hooks/pre_push.py` on pre-commit's pre-push stage (Windows side)

**Files:**
- Create: `hooks/pre_push.py`
- Modify: `.pre-commit-config.yaml` (add hook `tidy-changed`, `stages: [pre-push]`, `language: unsupported`, `entry:
  python ../coresoftware-devtools/hooks/pre_push.py`, `pass_filenames: false`, `always_run: true`, `verbose: true`)
- Test: `tests/test_pre_push.py`

**Interfaces:**
- Consumes: `rules.parse_added` (Part 1); the JSON of Task 2's `tidy.py --json`; `devtools_config.load_config`.
- Produces:
  - `read_strict(path: Path) -> list[str]`: exact check names only (comments after `#`, blanks, wildcards and
    `-name` lines dropped).
  - `changed_lines(diff: str) -> dict[str, set[int]]`, built from `parse_added` on a `git diff -U0
    --src-prefix=a/ --dst-prefix=b/ base sha` (the prefixes fix Part 1's deferred minor for this hook).
  - `classify(diag: dict, ci: set[str], strict: set[str]) -> str` returns `"strict"` when one of its checks is in
    `strict` and none is in `ci`, else `"ci"`.
  - `run_tidy(repo: Path, files: list[str], checks: list[str], header_filter: str) -> dict` calls WSL. It raises
    `TidyFailed(message)` on a non-zero exit or output that is not JSON. Tests replace it through the env variable
    `DEVTOOLS_TIDY_CMD` (a command whose stdout is used in place of WSL's), so no test needs WSL.
  - `main() -> int`. It reads `PRE_COMMIT_TO_REF` (the pushed sha; pre-commit sets it at the pre-push stage), with
    the base = `git merge-base refs/remotes/upstream/master <sha>`.
    - Changed C++ files: `git diff --name-only --diff-filter=ACMR base sha -- *.cc *.h *.C *.cpp *.hpp`. Files with
      only deletions are included.
    - Header filter: the package folder names of the changed `.cc`, joined with `|`.
    - Messages (stderr), with exits:
      - `pre-push: <sha7> is not HEAD, clang-tidy not run (it checks the working tree)` (0);
      - `pre-push: no merge-base with upstream/master, clang-tidy not run` (0);
      - `pre-push: no C++ files changed against upstream/master, nothing to check` (0);
      - `pre-push: the changed files have uncommitted edits, clang-tidy not run (commit or stash them first)` (0);
      - `pre-push: only headers changed, no .cc to run clang-tidy on` (0);
      - `pre-push: compile errors in <file>:` plus up to 10 lines (1);
      - `pre-push: clang-tidy warnings on lines this branch changed:` plus the lines as `    path:line message
        [checks]` (1);
      - `pre-push: <file>: N older warnings in its files (not on changed lines, not refused)`;
      - `pre-push: stricter checks (report only), N on changed lines:` plus the lines, also written to
        `tidy/logs/strict-last-push.log`;
      - `pre-push: clang-tidy clean on K file(s), no warnings on changed lines` (0);
      - `pre-push: clang-tidy could not run in WSL (<distro>): <TidyFailed message>` (1);
      - last, on 1: `pre-push: push refused (fix the lines above, or skip once with git push --no-verify)`.

- [ ] **Step 1: Write the failing tests.** They use a throwaway repo with a fake `refs/remotes/upstream/master`
  (`git update-ref`), `PRE_COMMIT_TO_REF` set, and `DEVTOOLS_TIDY_CMD` pointing at a script printing canned JSON.
  - `test_read_strict_exact_names_only`: `"a-b  # c\n\n*x\n-y\nc.d\n"` → `["a-b", "c.d"]`.
  - `test_classify_mixed_names_is_ci`: checks `("a", "s")`, ci `{"a"}`, strict `{"s"}` → `"ci"`; checks `("s",)` →
    `"strict"`.
  - `test_warning_on_changed_line_refuses`: the canned warning sits on an added line → exit 1, the line printed,
    `push refused` last.
  - `test_warning_on_old_line_reports_count`: the canned warning sits on an unchanged line → exit 0 and `1 older
    warnings`.
  - `test_compile_error_anywhere_refuses`: a canned `error` on an unchanged line → exit 1.
  - `test_deletion_only_file_is_checked`: the branch only deletes a line of `A.cc` → the fake tidy is called with
    `A.cc` (the fake records its argv to a file).
  - `test_strict_hit_reported_and_logged`: a canned hit of a strict-only check on a changed line → exit 0, printed
    under `stricter checks (report only)`, and present in the strict log (the log path is overridable by
    `DEVTOOLS_STRICT_LOG` for the test).
  - `test_only_headers_changed`: only `A.h` changed → exit 0, the message, and the fake not called.
  - `test_not_head_skips`, `test_dirty_changed_file_skips`, `test_no_upstream_skips`: each exits 0 with its message.
  - `test_wsl_failure_refuses`: the fake exits 2 with `tidy: … CVMFS …` on stderr → exit 1, and the message names
    WSL and includes that text.
  - `test_pre_push_stage_e2e`: install with `-t pre-push` in the Part 1 `layout` fixture plus a bare remote. A `git
    push` of a branch with a canned changed-line warning is refused, and `tidy-changed` appears once in the output.
- [ ] **Step 2: Run, expect FAIL** (`ModuleNotFoundError: pre_push`).
- [ ] **Step 3: Implement `hooks/pre_push.py`** and the config entry to the interface.
- [ ] **Step 4: Run the whole fast suite, expect PASS.**
- [ ] **Step 5: Parity, once, real.** In a `git clone --shared` of `../coresoftware` under the scratchpad, with
  `refs/remotes/upstream/master` set from the clone's:
  - make a branch that adds one line raising a CI warning (`int unused_shadow = 0;` inside a function of
    `KFParticle_DST.cc`) and one line raising a stricter-only check;
  - commit it there with `--no-verify`;
  - run the old `bash hooks/pre-push` (stdin `refs/heads/x <sha> refs/heads/x <zero>`) and the new `pre_push.py`
    (`PRE_COMMIT_TO_REF=<sha>`).

  Expected: the same refused `path:line [checks]` set, the same stricter set, the same exit code. Ledger both
  outputs' last lines and run times.
- [ ] **Step 6: Stage** `hooks/pre_push.py .pre-commit-config.yaml tests/test_pre_push.py`.

### Task 4: VS Code tasks

**Files:**
- Create: `vscode/tasks.json` (template)
- Test: `tests/test_vscode_tasks.py`

**Interfaces:**
- Consumes: Task 2's CLI (`tidy.py`), the Part 1 `.venv`, and the old harness `Claude outputs/kfp_check/check.ps1`
  (parameters `-Events`, `-Offline`, `-Refresh`, `-NoScenarios`, `-Base`).
- Produces: a `tasks.json` that the user copies to `coresoftware/.vscode/tasks.json` (ignored by upstream's
  `.gitignore`). Labels (from the spec):
  - `KFP check`: `check.ps1` with `-Events ${input:events} -Base ${input:base}`;
  - `KFP check, quick`: `-Events 50 -NoScenarios`;
  - `KFP check, refresh conditions`: `-Refresh`;
  - `clang-tidy KFP`: `wsl.exe -d Ubuntu --cd ${workspaceFolder} -- python3 ../coresoftware-devtools/tidy/tidy.py`,
    with a problem matcher `$gcc` whose `fileLocation` is `["relative", "${workspaceFolder}"]`;
  - `dev-tools tests, fast`: `../coresoftware-devtools/.venv/Scripts/python -m pytest -q -m "not slow"`, `cwd`
    `${workspaceFolder}/../coresoftware-devtools`.

  The KFP check tasks call the old harness until Part 3's cutover switches them (spec "Cutover", step 1).
- [ ] **Step 1: Write the failing tests:**
  - `test_template_is_json_with_the_five_labels`: `json.loads` succeeds (no comments in the template), and the
    labels are exactly the five above.
  - `test_relative_paths_only`: no string in the file contains a drive letter, `Users` or `/home/`.
  - `test_tidy_task_has_matcher`: the `clang-tidy KFP` task has the `$gcc` matcher with the relative fileLocation.
- [ ] **Step 2: Run, expect FAIL** (file missing).
- [ ] **Step 3: Write `vscode/tasks.json`.**
- [ ] **Step 4: Run, expect PASS.** Then copy the template into `../coresoftware/.vscode/` and run the commands of
  `clang-tidy KFP` and `dev-tools tests, fast` once in a terminal, as written in the template. Expected: lines of the
  form `offline/...:L:C: warning: ...` (what the problem matcher reads), and the tests pass.
- [ ] **Step 5: Stage** `vscode/tasks.json tests/test_vscode_tasks.py`.

### Task 5: switch over, delete the old scripts, the how-it-works note

**Files:**
- Create: `docs/how-it-works/tidy.md`
- Modify:
  - `docs/how-it-works/hooks.md` (push row, install, rollback);
  - `README.md` and `hooks/README.md` (the `tidy/` row, setup, the pre-push section);
  - `hooks/devtools_config.py` and `config.example.toml` (drop `LLVM_BIN`);
  - Brent's `config.local.toml` (drop the line; ignored file).
- Delete: `hooks/pre-push`, `tidy/run_tidy.sh`, `tidy/tests/test_run_tidy.sh`, `config.example`, the ignored
  `config.local`, `tidy/.fwd/`, and the parity test `test_same_findings_as_run_tidy`.

- [ ] **Step 1: Ask Brent for a yes before switching** (it changes how every push is checked).
- [ ] **Step 2: Switch.** In `../coresoftware`:
  1. delete the shim `.git/hooks/pre-push` first, since pre-commit would keep it as `pre-push.legacy` and run it too;
  2. run `pre-commit install -c ../coresoftware-devtools/.pre-commit-config.yaml -t pre-push`.

  Then check that `.git/hooks/pre-push.legacy` does not exist.
- [ ] **Step 3: Verify without pushing:** `pre-commit run -c <config> --hook-stage pre-push --from-ref <base>
  --to-ref HEAD` on the current branch. Expected: one of the pass/skip lines above, and exit 0.
- [ ] **Step 4: Write `docs/how-it-works/tidy.md`** for a reader new to compile databases:
  - what `compile_commands.json` is, and why it is generated rather than built;
  - where it goes;
  - the two sides and why (git on Windows, the stack in WSL);
  - how changed lines are found;
  - what refuses and what only reports;
  - the VS Code tasks and how to copy them;
  - how to add a stricter check;
  - rollback (`git checkout <last commit with them> -- hooks/pre-push tidy/run_tidy.sh`, uninstall `-t pre-push`,
    write the shim back).

  Update the other docs listed.
- [ ] **Step 5: Delete the old files** listed above. Run the fast suite, expect all PASS. Run `-m slow`, expect PASS.
- [ ] **Step 6: Stage.** Then the hands-on walkthrough with Brent: one real push of his, and the `clang-tidy KFP`
  task once, with the note open.
