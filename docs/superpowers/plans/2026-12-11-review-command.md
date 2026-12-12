# review: three outside AI reviewers — Implementation Plan

> **Update 2026-12-11 (after the first real run):** Copilot CLI and opencode were removed, at Brent's request:
> Copilot could not receive the change while locked down, and opencode's free quota was spent and misreported as `ok`.
> CodeRabbit is the only reviewer for now; a free, tool-less API reviewer is being looked into (no paid APIs). What is
> current lives in `docs/how-it-works/review.md`; this document is the design as approved.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `python ../coresoftware-devtools/review/review.py --staged|--base <ref>` reviews one change with CodeRabbit,
Copilot and opencode in parallel, privately and locked down, into one findings file that Claude verifies; plus the
`review-pass` skill that holds Claude's side.

**Architecture:** a `review/` folder in dev-tools, Windows Python, standard library only. `checkout.py` builds the
clean sparse temporary checkout; `privacy.py` gates what may leave; one module per reviewer builds its locked-down
command line and parses its output into `ReviewerResult`; `findings.py` owns the run folder, verdicts and counts;
`review.py` is the CLI that runs the three in parallel.

**Tech Stack:** Python 3.12 (`.venv`), git, pytest, ruff; the CLIs `coderabbit` 0.9.9, `copilot` 1.0.125, `opencode`
2.5.1 (never called by tests).

**Spec:** `docs/superpowers/specs/2026-12-11-review-command-design.md` (approved by Brent 2026-12-11).

## Global Constraints

- Claude never commits: every "commit" step is `git add` of the task's files; Brent reviews and commits.
- Standard library only; no new entry in `requirements-hooks.txt`.
- Tests never start a reviewer CLI. Adapters are tested on saved outputs in `tests/review_fixtures/`.
- Saved outputs are scrubbed: no machine user folder, computer name or PRIVATE_PATTERNS (the R5 hook refuses them).
- Windows suite: `.venv/Scripts/python.exe -m pytest -q -m "not slow"`; never run it at the same time as the WSL
  suite. Fast tests stay in seconds; report the timing.
- ruff check and ruff format clean (`review/` added to the hooks' `files:` pattern in Task 1).
- Copilot flags, exactly: `--model auto --no-custom-instructions --disable-builtin-mcps --disallow-temp-dir
  --no-ask-user --deny-tool shell --deny-tool write --deny-tool read --deny-tool memory --deny-tool url
  --output-format json`.
- opencode config, exactly: `{"permission": {"*": "deny"}, "tools": {"*": false}}`.
- CodeRabbit flags: `review --uncommitted --fresh --agent`.
- opencode allowlist, in order: `deepseek-v4.1-flash-free`, `hy4-flash-free`, `mimo-v2.6-flash-free`,
  `muse-ember-1.1-free`, `subq-savant-1.4-free` (read 2026-12-11 from https://opencode.ai/docs/zen).
- CodeRabbit vendors constant: `"OpenAI, Anthropic"` (read 2026-12-11).
- Timeout per reviewer: 600 s.
- Temporary folder: `../<repo name>-review-tmp/` beside the reviewed repo, never %TEMP%; removed on every path.
- Run folders: `review/runs/<YYYYmmdd-HHMMSS>/` in dev-tools, git-ignored.
- Verdicts: `confirmed`, `rejected`, `disputed` (and `""` = not yet verified).

**Refinement of spec decision 3 (ruling at planning, 2026-12-11):** only CodeRabbit needs the checkout (it reads git
itself). Copilot and opencode have every tool off, so they get the change as text and run in their own empty
subfolders of the temporary folder (`copilot/`, `opencode/`), outside every git repo: no project instructions
(AGENTS.md, CLAUDE.md) can load, and an untracked `opencode.json` or `change.diff` never lands in CodeRabbit's
checkout. Same privacy property, fewer moving parts. Cost if wrong: none found; the checkout stays the single source
of the change text.

## Review Focus

1. A change that is empty (nothing staged, or the base equals HEAD): stop with "nothing to review" before any
   reviewer starts or any folder is made.
2. A leftover `-review-tmp` folder from a killed run: removed if it is a registered worktree of this repo, otherwise
   the run stops with its path (never delete an unknown folder).
3. The checkout's own path contains the user folder (`C:/Users/<user>/…`); CodeRabbit prints `workingDirectory` and
   may send it. The after-send check must not fail on the path alone if the probe shows it is local only — and must
   fail if the path is in the prompts. Task 0 settles which; Task 7 pins it.
4. A reviewer that is not installed, out of quota, or times out: recorded with its status; the other two still
   finish and are written.
5. A staged rename, a deleted file, or a binary file in the change: the sparse checkout and `git apply` still work;
   deleted files are not in the files sent.

---

### Task 0: Probes (no product code)

Settles the builder check's open behaviours before anything is built. Results go in the ledger as `Ruling:` lines.

- [ ] **Step 1:** In dev-tools, stage a throwaway one-line change to `docs/how-it-works/hooks.md`. Build a detached
  sparse worktree by hand in `../coresoftware-devtools-review-tmp/checkout` (`git worktree add --detach
  --no-checkout`, `sparse-checkout set --no-cone <file>`, `checkout`), apply `git diff --cached --binary` there.
- [ ] **Step 2:** Run `coderabbit review --uncommitted --fresh --agent` in it. Expected: a `complete` line with
  `reviewedFiles` = that one file. If it fails because `.git` is a file: ruling = Task 3 uses a sparse local
  `git clone --no-checkout --no-hardlinks` instead.
- [ ] **Step 3:** Run `coderabbit review --show-prompts` in the same folder right after. Record: does it print the
  prompts of the review just run without a new review (check `coderabbit review --usage` before/after)? Does the
  printed text contain the checkout path or the user folder? Does it hold anything not in the change?
- [ ] **Step 4:** In an empty `../coresoftware-devtools-review-tmp/opencode` with the exact opencode config, run
  `opencode debug agents`. Expected: deny-all rules last for the `build` agent. No model request.
- [ ] **Step 5:** Copilot tool-kind probe (spec accepted risk): in an empty folder, prompt "Name every tool you have,
  then try each once", exact flags, `--usage-output-file usage.json`. Expected: every `tool.execution_complete` has
  `success: false`; record the tool names and the credits used.
- [ ] **Step 6:** Remove the worktree (`git worktree remove --force`), unstage the throwaway change, delete the
  `-review-tmp` folder. Save the scrubbed CodeRabbit `--agent` output, the Copilot JSON and the opencode quota output
  as fixtures for Tasks 4–6 (Task 4–6 own the scrubbing test).

### Task 1: Findings, run folder, verdicts, counts

**Files:**
- Create: `review/findings.py`, `tests/test_review_findings.py`
- Modify: `.gitignore` (add `review/runs/`), `pytest.ini` (`pythonpath = hooks tidy review`),
  `.pre-commit-config.yaml` (ruff `files: ^(hooks|tidy|kfpcheck|tests|review)/.*\.py$`, both hooks)

**Interfaces — Produces:**
```python
@dataclass
class Finding:
    id: str            # "<reviewer>-<n>", n from 1 per reviewer per run
    reviewer: str      # "coderabbit" | "copilot" | "opencode"
    model: str
    file: str
    line: int | None
    severity: str      # as the reviewer gave it; CodeRabbit unverified findings: "unverified"
    title: str
    detail: str
    verdict: str = ""
    reason: str = ""
    same_as: str = ""

@dataclass
class ReviewerResult:
    reviewer: str
    status: str        # "ok" | "quota" | "failed" | "timeout" | "missing" | "lockdown-broken" | "private-leak"
    model: str
    vendors: str
    findings: list[Finding]
    note: str = ""     # one line: the error, the refusals per model, the credits

def write_run(run_dir: Path, results: list[ReviewerResult]) -> None   # findings.jsonl + status.json
def load_run(run_dir: Path) -> tuple[list[Finding], list[dict]]
def set_verdict(run_dir: Path, finding_id: str, verdict: str, reason: str, same_as: str = "") -> None
def counts(findings: list[Finding]) -> dict[str, tuple[int, int, int]]   # reviewer -> (raised, confirmed, unique)
def report(run_dir: Path) -> str
def stats(runs_root: Path) -> str
```

- [ ] **Step 1: Write the failing tests** in `tests/test_review_findings.py`:
  - `test_write_and_load_round_trip`: two results, three findings → `load_run` returns them equal, statuses in order.
  - `test_set_verdict_keeps_history`: verdict `disputed` then `confirmed` → finding shows `confirmed`;
    `history.jsonl` in the run folder holds the `disputed` entry with its reason.
  - `test_set_verdict_refuses_unknown`: verdict `"maybe"` → `ValueError`; unknown id → `KeyError`; `same_as` naming
    an id not in the run → `KeyError`.
  - `test_counts_unique`: coderabbit-1 confirmed, copilot-1 confirmed with `same_as="coderabbit-1"`, copilot-2
    confirmed, opencode-1 rejected, coderabbit-2 disputed → `{"coderabbit": (2, 1, 0), "copilot": (2, 2, 1),
    "opencode": (1, 0, 0)}` (a confirmed finding is unique only if no other reviewer's finding is linked to it by
    `same_as` in either direction; disputed counts as raised only).
  - `test_report_layout`: confirmed and disputed findings in full (title, file:line, detail), rejected ones as one
    line `rejected <id> <title>: <reason>`, a per-reviewer table, and every non-ok status with its note.
  - `test_report_flags_vendor_overlap`: copilot model `gpt-6` with vendors `OpenAI` and coderabbit vendors
    `OpenAI, Anthropic` → the report contains `vendor overlap: copilot and coderabbit (OpenAI)`.
  - `test_stats_sums_runs`: two run folders → per-reviewer sums and the number of runs each reviewer was `ok` in.
- [ ] **Step 2:** Run `.venv/Scripts/python.exe -m pytest -q tests/test_review_findings.py`. Expected: FAIL
  (`ModuleNotFoundError: findings`).
- [ ] **Step 3:** Implement `review/findings.py` per the Interfaces block. JSON files written with
  `encoding="utf-8", newline="\n"`. Vendor overlap: split `vendors` on `", "`; Copilot's vendor comes from its model
  name (`gpt`/`o<digit>` → OpenAI, `claude` → Anthropic, `gemini` → Google, `mai` → Microsoft, else the model name).
- [ ] **Step 4:** Run the same command. Expected: PASS. Then the Windows suite; expected: all pass.
- [ ] **Step 5:** `git add review/findings.py tests/test_review_findings.py .gitignore pytest.ini .pre-commit-config.yaml`

### Task 2: Privacy gate

**Files:** Create `review/privacy.py`, `tests/test_review_privacy.py`

**Interfaces:**
- Consumes: `rules.machine_patterns(env)`, `devtools_config.load_config()`, `secrets_hook.scan/findings/allowed/BASELINE`.
- Produces:
```python
def private_patterns(env: Mapping[str, str], config: dict[str, str]) -> list[str]
def private_hits(texts: dict[str, str], patterns: list[str]) -> list[str]   # name -> text; "R5 <name>:<line>"
def secret_hits(folder: Path, names: list[str]) -> list[str]                # detect-secrets on files in folder
def check_outgoing(diff: str, files: dict[str, str], folder: Path, env, config) -> list[str]  # all hits
```

- [ ] **Step 1: Write the failing tests:**
  - `test_hit_on_context_line`: a diff whose only private value is on a context (` `) line → one hit (R5 alone,
    added lines only, would miss it).
  - `test_hit_on_removed_line_and_path`: private value on a `-` line, and in a `+++ b/` path → two hits.
  - `test_hit_in_whole_file`: `files={"a.py": "x = 'C:/Users/<user>/x'"}` with env `USERPROFILE=C:\Users\<user>`
    → hit naming `a.py:1`.
  - `test_private_patterns_include_config`: config `PRIVATE_PATTERNS="secret\\.host"` → it is in the list.
  - `test_clean_change_no_hits`: → `[]`.
  - `test_secret_hits_uses_baseline` (uses `DEVTOOLS_TOOLS_DIR`'s detect-secrets like `test_secrets_hook.py`): a file
    holding a fake password assignment built at run time (as test_secrets_hook.py does) → one hit; skip if detect-secrets.exe is missing, as the secrets tests do.
- [ ] **Step 2:** Run `pytest -q tests/test_review_privacy.py`. Expected: FAIL (`ModuleNotFoundError: privacy`).
- [ ] **Step 3:** Implement. `private_hits` scans every line of every text (no diff parsing). `check_outgoing`
  writes nothing: the diff is scanned as text, the files from `folder`.
- [ ] **Step 4:** Run; expected PASS; Windows suite passes.
- [ ] **Step 5:** `git add review/privacy.py tests/test_review_privacy.py`

### Task 3: The clean sparse checkout

**Files:** Create `review/checkout.py`, `tests/test_review_checkout.py` (uses the `repo` and `git` helpers of
`tests/conftest.py`)

**Interfaces — Produces:**
```python
@dataclass
class Change:
    diff: str                 # what is reviewed, `git diff --binary` text
    files: dict[str, str]     # path -> full new text, every changed file that still exists and is text
    tmp: Path                 # ../<repo>-review-tmp
    checkout: Path            # tmp / "checkout"

class NothingToReview(Exception): ...
class StaleTemp(Exception): ...

@contextmanager
def prepared(repo: Path, base: str | None) -> Iterator[Change]   # base None = staged
```

- [ ] **Step 1: Write the failing tests:**
  - `test_staged_only`: repo with one staged edit and one unstaged edit in the same file → `change.diff` holds the
    staged edit only; in `checkout`, `git diff` (uncommitted) shows the staged edit and not the unstaged one.
  - `test_ignored_and_untracked_absent`: an ignored `config.local.toml` and an untracked `log.txt` in the repo →
    neither exists under `checkout`.
  - `test_sparse`: a repo with an unchanged `other/big.txt` → not present under `checkout`.
  - `test_base_range`: two commits on a branch over `main` → `prepared(repo, "main")` diff = both commits; the
    checkout sits at the merge base with the change uncommitted.
  - `test_nothing_to_review`: nothing staged → `NothingToReview`, and no `-review-tmp` folder exists.
  - `test_removed_on_error`: an exception raised inside the `with` → folder gone, `git worktree list` has one entry.
  - `test_stale_registered_worktree_removed`: a leftover registered worktree at the tmp path → removed, run proceeds.
  - `test_stale_unknown_folder_refused`: a plain folder at the tmp path → `StaleTemp` with its path; folder untouched.
  - `test_rename_delete_binary`: staged rename, delete and a binary file → `prepared` succeeds; deleted file not in
    `files`; binary not in `files`; `git apply` reproduced all three in the checkout.
- [ ] **Step 2:** Run `pytest -q tests/test_review_checkout.py`. Expected: FAIL (`ModuleNotFoundError: checkout`).
- [ ] **Step 3:** Implement with `git worktree add --detach --no-checkout <checkout> <commit>`, `git -C <checkout>
  sparse-checkout set --no-cone <changed paths>`, `git -C <checkout> checkout`, then `git -C <checkout> apply
  --binary` of the diff (or the clone fallback if Task 0's ruling says so). Commit = HEAD (staged) or
  `git merge-base <base> HEAD`. Diff = `git diff --cached --binary` or `git diff --binary <merge-base> HEAD`. Cleanup
  in `finally`: `git worktree remove --force`, `git worktree prune`, then remove `tmp` (now only our subfolders).
- [ ] **Step 4:** Run; expected PASS; Windows suite passes; report the file's timing (must stay in seconds).
- [ ] **Step 5:** `git add review/checkout.py tests/test_review_checkout.py`

### Task 4: CodeRabbit adapter

**Files:** Create `review/coderabbit.py`, `tests/test_review_coderabbit.py`, `tests/review_fixtures/coderabbit.ndjson`
(the trial output `.superpowers/sdd/cr-review-1.ndjson`, `workingDirectory` scrubbed to `C:/Users/someone/repo`),
`tests/review_fixtures/coderabbit-quota.ndjson` (from Task 0 if a limit was hit; else constructed from CodeRabbit's
documented rate-limit message and marked so in a first-line comment the parser skips)

**Interfaces — Produces:**
```python
NAME = "coderabbit"; VENDORS = "OpenAI, Anthropic"
def command(exe: Path) -> list[str]
def parse(stdout: str) -> ReviewerResult
def prompts_command(exe: Path) -> list[str]    # the --show-prompts call, if Task 0 kept decision 5
```

- [ ] **Step 1: Write the failing tests:**
  - `test_command_flags`: `command(Path("cr.exe"))[1:] == ["review", "--uncommitted", "--fresh", "--agent"]`.
  - `test_parse_trial_output`: the fixture → status `ok`, 3 findings: `coderabbit-1` severity `unverified` file
    `tests/test_python_tools.py` line 66; `coderabbit-2` severity `major` file `kfpcheck/tests/test_status.py` line
    122; `coderabbit-3` minor `kfpcheck/status.py` line 148; titles from `title` (unverified: first bold line).
  - `test_parse_no_complete_line`: output cut before `complete` → status `failed`, note says so.
  - `test_parse_quota`: quota fixture → status `quota`.
  - `test_fixtures_scrubbed` (one test covering every file in `tests/review_fixtures/`): no `machine_patterns` of
    the current machine appear (user folder, computer name).
- [ ] **Step 2:** Run; expected FAIL (`ModuleNotFoundError: coderabbit`).
- [ ] **Step 3:** Implement. Non-JSON lines (the "Tip:" line) are skipped.
- [ ] **Step 4:** Run; PASS; Windows suite passes.
- [ ] **Step 5:** `git add review/coderabbit.py tests/test_review_coderabbit.py tests/review_fixtures/coderabbit*.ndjson`

### Task 5: Copilot adapter

**Files:** Create `review/copilot.py`, `tests/test_review_copilot.py`, `tests/review_fixtures/copilot-ok.jsonl`
(trimmed and scrubbed from the trial's `cp-out.jsonl`: `session.auto_mode_resolved`, the final `assistant.message`),
`tests/review_fixtures/copilot-probe.jsonl` (the denied probe), `copilot-broken.jsonl` (the probe with one
`tool.execution_complete` flipped to `success: true`, marked constructed)

**Interfaces — Produces:**
```python
NAME = "copilot"
def command(exe: Path, cwd: Path, prompt: str) -> list[str]
def stdin_text(change: Change, whole_files: bool) -> str
def parse(stdout: str) -> ReviewerResult    # model from session.auto_mode_resolved data.modelId
```

- [ ] **Step 1: Write the failing tests:**
  - `test_command_pins_lockdown`: the command contains every Global Constraints Copilot flag, `-C <cwd>`, `-p
    <prompt>`, and none of `--allow-all`, `--yolo`, `--allow-tool`, `--allow-all-paths`, `--available-tools`.
  - `test_parse_findings`: `copilot-ok.jsonl` → status `ok`, model `mai-code-2-flash`, 3 findings, duplicates in the
    message collapsed (the trial printed each twice), ids `copilot-1..3`.
  - `test_parse_no_findings`: message `NO_FINDINGS` → `ok`, 0 findings.
  - `test_lockdown_broken`: `copilot-broken.jsonl` → status `lockdown-broken`, findings dropped, note names the tool.
  - `test_denied_probe_is_ok`: `copilot-probe.jsonl` → status `ok` (denied attempts are the lockdown working).
  - `test_stdin_whole_files`: `whole_files=True` → the diff, then each file under a `=== <path> ===` header.
- [ ] **Step 2:** Run; FAIL (`ModuleNotFoundError: copilot`).
- [ ] **Step 3:** Implement. Finding lines = lines of the last `assistant.message` that parse as JSON objects with
  `file`; anything else ignored.
- [ ] **Step 4:** Run; PASS; Windows suite passes.
- [ ] **Step 5:** `git add review/copilot.py tests/test_review_copilot.py tests/review_fixtures/copilot*.jsonl`

### Task 6: opencode adapter with the free-model fallback

**Files:** Create `review/opencode.py`, `review/prompt.txt` (the trial prompt, shared by Copilot and opencode, with
"attached unified diff (change.diff)" kept), `tests/test_review_opencode.py`, `tests/review_fixtures/opencode-quota.txt`
(the real `oc-out5.txt`), `opencode-ok.txt` (constructed: header line plus two JSON finding lines, marked
constructed; replaced by a real one after the first success)

**Interfaces — Produces:**
```python
NAME = "opencode"
ALLOWLIST = ("deepseek-v4.1-flash-free", "hy4-flash-free", "mimo-v2.6-flash-free",
             "muse-ember-1.1-free", "subq-savant-1.4-free")   # read 2026-12-11, opencode.ai/docs/zen
CONFIG = {"permission": {"*": "deny"}, "tools": {"*": False}}
def command(exe: Path, model: str, prompt: str) -> list[str]
def parse(stdout: str, model: str) -> ReviewerResult   # vendors = the model id (vendors aren't all named)
def review(exe: Path, cwd: Path, change_text: str, prompt: str,
           run: Callable[[list[str], Path], tuple[int, str]]) -> ReviewerResult
```

- [ ] **Step 1: Write the failing tests:**
  - `test_command`: `[exe, "run", "--model", "opencode/<model>", "--file", "change.diff", "--archived", prompt]`.
  - `test_review_writes_config_and_change`: a fake `run` records cwd contents → `opencode.json` == `CONFIG`,
    `change.diff` == the change text, nothing else.
  - `test_fallback_order`: fake `run` returns the quota fixture for the first two models and `opencode-ok.txt` for the
    third → status `ok`, model `mimo-v2.6-flash-free`, note `refused: deepseek-v4.1-flash-free, hy4-flash-free`.
  - `test_all_refused`: every model refused → status `quota`, note lists all five.
  - `test_tool_line_is_lockdown_broken`: output with a `⚙ execute` or `→ Read` line → `lockdown-broken`, no fallback.
  - `test_whole_files_text`: `review()` is given `copilot.stdin_text(change, True)` by Task 7, so `change.diff`
    holds the files too (one assertion that the `=== <path> ===` header reaches the file).
  - `test_unknown_model_skipped`: output with "model not found" for one model → that model in the note, next tried.
- [ ] **Step 2:** Run; FAIL (`ModuleNotFoundError: opencode`).
- [ ] **Step 3:** Implement. Output decoded as UTF-8 with `errors="replace"` (the trial's box characters).
- [ ] **Step 4:** Run; PASS; Windows suite passes.
- [ ] **Step 5:** `git add review/opencode.py review/prompt.txt tests/test_review_opencode.py tests/review_fixtures/opencode*.txt`

### Task 7: The `review.py` command

**Files:** Create `review/review.py`, `tests/test_review_cli.py`

**Interfaces:**
- Consumes: everything above.
- Produces the CLI: `review.py [--staged | --base REF] [--whole-files] [--only NAME...]`, `review.py verdict RUN ID
  VERDICT REASON [--same-as ID]`, `review.py report RUN`, `review.py stats`. Exit codes: 0 run written, 1 private
  hit or nothing to review, 2 a reviewer's lockdown broke. Tool lookup: `%LOCALAPPDATA%\Programs\coderabbit\
  coderabbit.exe`, `%LOCALAPPDATA%\GitHubCopilotCLI\copilot.exe`, `%LOCALAPPDATA%\Programs\opencode\opencode.exe`;
  env `REVIEW_TOOLS_DIR` overrides all three (tests).
```python
def run_review(repo: Path, base: str | None, whole_files: bool, only: list[str], runs_root: Path,
               env: Mapping[str, str]) -> tuple[int, Path | None]
```

- [ ] **Step 1: Write the failing tests** (fake `coderabbit.exe`/`copilot.exe`/`opencode.exe` = small Python scripts
  made into `.cmd` shims in `REVIEW_TOOLS_DIR` that print a fixture, sleep, or exit nonzero):
  - `test_private_hit_stops_before_any_reviewer`: staged change with the machine's user folder on a context line
    → exit 1, no fake was started (each fake touches a marker file), no run folder.
  - `test_all_three_written`: → exit 0; run folder has `findings.jsonl`, `status.json`, each raw output; tmp gone.
  - `test_parallel`: three fakes sleeping 2 s each → total under 5 s.
  - `test_one_missing_one_timeout`: copilot missing, opencode sleeps past a 1 s test timeout → statuses `missing` and
    `timeout`; coderabbit's findings written; exit 0.
  - `test_lockdown_broken_exit_2`: copilot fake prints `copilot-broken.jsonl` → exit 2, status recorded.
  - `test_after_send_check`: per Task 0's ruling — coderabbit prompts fake prints a PRIVATE_PATTERNS value → status
    `private-leak`, exit 1, loud message; prints only the checkout path → per the ruling (Review Focus 3).
  - `test_verdict_report_stats_commands`: the three subcommands call Task 1's functions and print their text.
- [ ] **Step 2:** Run; FAIL (`ModuleNotFoundError: review`).
- [ ] **Step 3:** Implement. Order: `prepared()` → `check_outgoing()` (stop on hits) → write Copilot/opencode
  inputs into `tmp/copilot`, `tmp/opencode` → three threads (`concurrent.futures`, 600 s each via
  `subprocess.run(timeout=)`) → CodeRabbit prompts check (if kept) → `write_run` → print `report`. Copilot gets
  `--usage-output-file` into its folder; the credits go in its note.
- [ ] **Step 4:** Run; PASS; Windows suite passes; report timing.
- [ ] **Step 5:** `git add review/review.py tests/test_review_cli.py`

### Task 8: Docs, the `review-pass` skill, first real run

**Files:** Create `docs/how-it-works/review.md`, `~/.claude/skills/review-pass/SKILL.md` (outside the repo);
Modify `README.md` (one line under the tools list)

- [ ] **Step 1:** `docs/how-it-works/review.md`: what it sends where, the lockdown and why (the empty
  `--available-tools` slip), the allowlist with its read date, the run folder, the verdict commands, the success
  measure (unique catches over a reviewer's first 10 reviews), the accepted risks from the spec.
- [ ] **Step 2:** Write `review-pass` with superpowers:writing-skills (baseline run without the skill first, as that
  skill requires). It holds: when to run (end of a piece of work; before every coresoftware PR; not for docs-only
  changes); the command; verify every finding against the code; for each finding Claude would reject, a fresh
  subagent on the most capable model gets the finding and the code only — never Claude's verdict or reasoning; it
  disagrees → `disputed`; `--same-as` for duplicates; what Brent sees (confirmed and disputed in full, rejected one
  line each, the counts); a dated log.
- [ ] **Step 3:** First real run on this plan's own staged changes: `python review/review.py --staged`. Record the
  run folder, statuses, timings, Copilot credits, and verify the findings through the skill. Expected: exit 0, three
  statuses recorded (opencode may be `quota`).
- [ ] **Step 4:** `git add docs/how-it-works/review.md README.md`; tell Brent the skill was written outside the repo.
