# How the git hooks work

A git hook is a program git runs at a fixed moment: before it records a commit, after you write the message, and
before it pushes. If the program exits non-zero, git stops. We no longer write those programs by hand. The
[pre-commit](https://pre-commit.com) framework writes a small launcher into `.git/hooks/`, and the launcher reads
`.pre-commit-config.yaml` in this repo to learn what to run.

## What runs when

| Moment | Hook id | What it does | Refuses? |
|---|---|---|---|
| `git commit`, before the message | `line-endings` | rewrites CRLF to LF in staged text files (add them again) | yes |
| | `final-newline` | finds staged text files that don't end with a newline | yes |
| | `project-rules` | R1–R3 (KFParticle) and R5 (private names) on **added** lines | yes |
| | `clang-format-warn` | shows what clang-format would change on the changed lines; silent while finishing a merge (upstream's format is not ours to fix) | no, warns only |
| | `secrets` | detect-secrets on every staged file (coresoftware and dev-tools): keys, tokens, passwords, random-looking strings; silent while finishing a merge | yes |
| | `ruff-check` | ruff on staged dev-tools Python (`hooks/`, `tidy/`, `kfpcheck/`, `review/`, `tests/`): unused names, likely bugs, import order | yes |
| | `ruff-format` | ruff's formatter on the same files; it rewrites them, so add them again and commit | yes, after fixing |
| after the message is written | `no-pr-refs` | finds `#123`, `owner/repo#123`, `GH-123`, pull/issue links | yes |
| `git push` | `tidy-changed` | clang-tidy (CI flags, in WSL) on the lines the branch changed; see `tidy.md` | yes |
| | `pip-audit` | known vulnerabilities in dev-tools' pinned dependencies (`requirements-*.txt`); only when the push changes dev-tools files | yes; warns only when offline |

The push check is described in its own note, `tidy.md`.

## Where each rule lives

- `final-newline`, `no-pr-refs`: in `.pre-commit-config.yaml` itself, as regular expressions; `line-endings`:
  `hooks/line_endings.py`
  (`language: pygrep`, pre-commit's built-in grep). There is no script behind them.
- R1, R2, R3, R5: `hooks/rules.py`. It reads `git diff --cached` and checks only the `+` lines, so existing code never
  blocks a commit. Line comments are ignored by R1–R3.
- R5's private names come from `config.local.toml` (`PRIVATE_PATTERNS`, ignored by git) plus this machine's user and
  computer name, read at run time. The committed files contain none of them.
- clang-format: `hooks/clang_format_warn.py`, which calls `git-clang-format --staged` from `.venv`. The version is
  pinned (20.1.8, the same LLVM as the sPHENIX stack) in `requirements-hooks.txt`.
- The secrets hook is `hooks/secrets_hook.py`. It runs detect-secrets from `.venv`. Known false positives (download
  checksums, a compiler flag, four lines in upstream coresoftware) are in `.secrets.baseline`, matched by the
  secret's hash. After checking a new false positive, add it with
  `python ../coresoftware-devtools/hooks/secrets_hook.py allow FILE` and commit the baseline in dev-tools.
- ruff: `hooks/ruff_hook.py`, which runs ruff from `.venv` with `ruff.toml` (line length 120; rules F, B, I and
  RUF059). The ruff hooks match only dev-tools' folders, so coresoftware's own Python is never touched.
- pip-audit: `hooks/pip_audit_check.py`, which runs pip-audit from `.venv` on both requirements files. It needs the
  network (the vulnerability database is online); without an answer it warns and lets the push go.
- Tests: `tests/` (pytest). `tests/test_precommit_e2e.py` makes a throwaway repository, installs the hooks and
  commits into it, so it tests the hooks the way git runs them.

## Why the paths are relative

Each hook's `entry` is `python ../coresoftware-devtools/hooks/...`. Git runs hooks from the top of the worktree being
committed, and every worktree (`coresoftware`, `coresoftware-devtools`, `coresoftware-eventeval`) sits beside
`coresoftware-devtools`. So the same path works from all three and from any machine with the same layout, and no user
name ends up in a committed file.

pre-commit also stored the config path relative in the launcher (`--config=..\coresoftware-devtools\...`). Same rule:
the worktrees must stay siblings of `coresoftware-devtools`. A worktree made somewhere else gets "config not found".

## Skipping

- One hook, once: `SKIP=clang-format-warn git commit ...` (comma-separated ids for several).
- Everything, once: `git commit --no-verify` (also `git push --no-verify`).
- In VS Code: the commit button's menu has "Commit (No Verify)".

## Adding a rule

- A plain "this text must never appear" rule: add a `pygrep` hook to `.pre-commit-config.yaml`. Copy `final-newline`.
- A rule that needs the diff, such as "only on added lines" or "only in this package": add a function to
  `hooks/rules.py` next to `kfp_rule_hits`, and call it from `main`.
- Either way, add a test first: a case in `tests/test_rules.py`, or one in `tests/test_precommit_e2e.py` if it is a
  `pygrep` hook. Watch it fail, then add the rule.
- Run the tests with `.venv/Scripts/python -m pytest -q` (about 80 s; the end-to-end ones are most of it).
- A new hook runs only before the commit unless it says `stages:` (the config's `default_stages`). Without that line,
  pre-commit runs every hook at every stage, so each ran twice per commit.

## Line endings

The clone has `core.autocrlf=false`, so files on disk are byte-for-byte what is in git: LF. This matters because
The hooks read the file on disk, not git's copy. Before the switch, files on disk were CRLF and every commit would
have been stopped.

When a Windows tool writes CRLF (Python's `write_text` does), `line-endings` rewrites the file to LF and stops the
commit: add the file again and commit. A file that already has CR in the last commit (an upstream coresoftware file)
is not rewritten, as that would change every line: the hook names it and stops, for a hand decision.

## Installing on a fresh clone

Run in `coresoftware-devtools`:

```
py -3.12 -m venv .venv
.venv/Scripts/python -m pip install --require-hashes -r requirements-hooks.txt
copy config.example.toml config.local.toml      # then fill it in
```

Then, in `coresoftware`:

```
git config --unset core.hooksPath               # pre-commit refuses to install while it is set
../coresoftware-devtools/.venv/Scripts/pre-commit install -c ../coresoftware-devtools/.pre-commit-config.yaml -t pre-commit -t commit-msg -t pre-push
```

Then add this as the second line of `coresoftware/.git/hooks/pre-push`, and again after every reinstall, which rewrites
the file:

```
exec 1>&2  # VS Code shows only stderr when a push fails
```

Without it, a refused push shows only "failed to push some refs" in VS Code, because pre-commit prints the reason to
stdout.

## pyright (Claude's Python checker, not a hook)

pyright is pinned in `requirements-hooks.txt` with its `nodejs` extra, so Node comes from a hash-pinned wheel and
nothing is downloaded when it runs. It checks types: a value that may be `None` used without a check, a wrong
argument type, a name a module doesn't have. Two ways it runs, both report only:

- Claude's language server: the Claude Code plugin `pyright-lsp` starts `pyright-langserver` from PATH, and Claude
  sees its errors after each edit of a `.py` file. PATH reaches the venv through one hard link,
  `%USERPROFILE%\.local\bin\pyright-langserver.exe` → `.venv\Scripts\pyright-langserver.exe` (a symbolic link needs
  admin rights). The launcher holds only the venv's python path, so it survives pip upgrades; recreate it if the
  venv moves: `New-Item -ItemType HardLink -Path <link> -Target <venv exe>`.
- By hand: `.venv/Scripts/pyright` (all of dev-tools, about 10 s).

`pyrightconfig.json`: the import paths mirror `pytest.ini`'s `pythonpath`; everything is checked as Linux, because
kfpcheck runs in WSL (os.getuid, fcntl) and the Windows-only lock in `review/checkout.py` is behind `os.name`.
Per-folder platforms (`executionEnvironments`) were tried and ignored by pyright 1.1.414.

Removing it: `claude plugin uninstall pyright-lsp`, delete the hard link, and drop the two lines from the pins.

## Rollback to the old bash hooks

In `coresoftware`, in Git Bash:

```
../coresoftware-devtools/.venv/Scripts/pre-commit uninstall -t pre-commit -t commit-msg
git -C ../coresoftware-devtools checkout d5bc03bf5 -- hooks/pre-commit hooks/commit-msg hooks/tests/test_rules.sh
git config core.hooksPath C:/Users/<you>/coresoftware-devtools/hooks
```

`d5bc03bf5` is the last dev-tools commit with the old commit scripts. This rolls back the commit hooks only; the push
hook has its own rollback in `tidy.md`.
