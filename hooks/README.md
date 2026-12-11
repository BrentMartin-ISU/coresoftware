# git hooks

These run CI's cheap checks before a commit or push. Switch them on for a clone with
`git config core.hooksPath <this folder>` and off again with `git config --unset core.hooksPath`. The setting is in the
clone's own config, so it also covers the clone's worktrees. Each hook can be skipped once with `--no-verify`, and none
of them changes a file.

| Hook | Refuses | Only warns |
|---|---|---|
| `pre-commit` | a staged text file without a final newline; CR characters in the staged content; the project rules below | clang-format (the repo's `.clang-format`) would change a *changed* line |
| `commit-msg` | a PR or issue reference: `#<number>`, `owner/repo#<number>`, `GH-<number>`, or a `github.com/.../pull/<n>` or `/issues/<n>` link. Once pushed, GitHub adds a permanent "mentioned" entry to that PR | — |
| `pre-push` | a compile error, or a clang-tidy warning on a line the branch changed against upstream/master | the count of older warnings in those files; hits of the stricter checks on changed lines |

Project rules (`pre-commit`, added lines only, so existing code never blocks a commit):
- R1: KFParticle_sPHENIX returns only `Fun4AllReturnCodes::EVENT_OK` or `DONOTREGISTERSUBSYSTEM`, as agreed with the
  KFP maintainer on 2026-12-07.
- R2: no `DONOTREGISTERSUBSYSTEM` inside KFParticle's `InitRun`. Fun4AllServer honours it only from `Init`, and exits
  on any other code from `InitRun`.
- R3: no `exit`/`abort` (or `gSystem->Exit`) in KFParticle_sPHENIX. A failing KFP must not end a production job.
- R5: in every file, this machine's user folder and computer name, and `PRIVATE_PATTERNS` from `config.local` (BNL
  login or tunnel hosts and the like). The names are read at run time, so the committed hook contains none of them.
- Line comments are ignored by R1-R3. Each rule names the file and line.
- Tests: `bash hooks/tests/test_rules.sh` runs the hooks in a throwaway repository (21 cases, under a minute).
- Both hooks print to stderr: VS Code shows only stderr when a commit fails.

`pre-push`:
- It uses `../tidy/run_tidy.sh` (CI flags, header filter = the package folder of each changed `.cc`).
- It checks the working tree, so it runs only when the pushed commit is HEAD and the changed files have no uncommitted edits. Otherwise it says why and lets the push go.
- It expects the upstream remote to be called `upstream`.
- It runs the sPHENIX stack's clang-tidy (LLVM 20, as the CI job) inside WSL, on the release headers from CVMFS, so
  WSL with CVMFS is needed (the kfp_check setup). About 20 s per changed `.cc`, up to 2 minutes for files that pull
  in ACTS.
- Only changed lines can refuse a push.
- Stricter checks, report only: `../tidy/strict-checks.txt` lists checks beyond the repo's `.clang-tidy`. They run in
  the same clang-tidy pass, and their hits on changed lines print under "stricter checks (report only)". They never
  refuse a push. A warning counts as a CI warning if any of its names is enabled by the repo's `.clang-tidy`. Delete or
  empty the list to switch the stricter checks off. Only exact check names are used: wildcards and `-name` lines are
  ignored, because they would change which checks can refuse.
- A successful push from VS Code shows none of this output, so the stricter hits of the last push are also written to
  `../tidy/logs/strict-last-push.log` (emptied at the start of each push).
- The repo's `.clang-tidy` enables 28 `hicpp-*` checks. LLVM 20 has them, so they run and can refuse, as in CI.
  Two of the stricter checks are their aliases (`hicpp-member-init`, `hicpp-special-member-functions`), so their
  hits count as CI warnings. A tag on such hits appears only with a clang-tidy without hicpp (LLVM 23 removed them).
- Everything it prints goes to stderr, because VS Code shows only stderr when a push fails.

clang-format (Windows) is found through `LLVM_BIN` in `../config.local`; without it, `pre-commit` skips the format warning.
clang-tidy comes from the sPHENIX stack in WSL (`SPHENIX_RELEASE`, `WSL_DISTRO` in `../config.local`).
