# git hooks

These run CI's cheap checks before a commit or push. They run through [pre-commit](https://pre-commit.com),
configured in `../.pre-commit-config.yaml`. Install, skip, add a rule and roll back: see
`../docs/how-it-works/hooks.md`. Skip one hook once with `SKIP=<id> git commit ...`, or all with `--no-verify`. No hook
edits a file. While the commit hooks run, pre-commit puts unstaged changes aside (a stash in its own cache) and puts them
back afterwards, so the hooks see exactly what will be committed.

| Moment | Hook id | Refuses | Only warns |
|---|---|---|---|
| commit | `line-endings`, `final-newline` | CRLF in a staged text file (rewritten to LF: add it again); a staged text file without a final newline | — |
| commit | `project-rules` (`rules.py`) | the project rules below | — |
| commit | `clang-format-warn` (`clang_format_warn.py`) | — | clang-format (the repo's `.clang-format`) would change a *changed* line |
| message | `no-pr-refs` | a PR or issue reference: `#<number>`, `owner/repo#<number>`, `GH-<number>`, or a `github.com/.../pull/<n>` or `/issues/<n>` link. Once pushed, GitHub adds a permanent "mentioned" entry to that PR | — |
| push | `tidy-changed` (`pre_push.py`) | a compile error, or a clang-tidy warning on a line the branch changed against upstream/master | the count of older warnings in those files; hits of the stricter checks on changed lines |

Project rules (`project-rules`, added lines only, so existing code never blocks a commit):
- R1: KFParticle_sPHENIX returns only `Fun4AllReturnCodes::EVENT_OK` or `DONOTREGISTERSUBSYSTEM`, as agreed with the
  KFP maintainer on 2026-12-07.
- R2: no `DONOTREGISTERSUBSYSTEM` inside KFParticle's `InitRun`. Fun4AllServer honours it only from `Init`, and exits
  on any other code from `InitRun`.
- R3: no `exit`/`abort` (or `gSystem->Exit`) in KFParticle_sPHENIX. A failing KFP must not end a production job.
- R5: in every file, this machine's user folder and computer name, and `PRIVATE_PATTERNS` from `config.local.toml`
  (BNL login or tunnel hosts and the like). The names are read at run time, so the committed hook contains none of them.
- Line comments are ignored by R1-R3. Each rule names the file and line.
- Tests: `.venv/Scripts/python -m pytest -q` in `..` (the end-to-end ones commit into a throwaway repository).
- The hooks print to stderr: VS Code shows only stderr when a commit fails.

`tidy-changed` (`pre_push.py`): clang-tidy with the CI job's flags, in WSL, on the lines the pushed branch changed;
how it works, the stricter report-only checks and the rollback are in `../docs/how-it-works/tidy.md`.

clang-format (Windows) is `clang-format` 20.1.8 from PyPI, installed into `../.venv` by `requirements-hooks.txt`
(`DEVTOOLS_CLANG_FORMAT_DIR` points elsewhere). clang-tidy comes from the sPHENIX stack in WSL (`SPHENIX_RELEASE`,
`WSL_DISTRO` in `../config.local.toml`).
