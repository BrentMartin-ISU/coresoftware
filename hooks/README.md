# git hooks

These run CI's cheap checks before a commit or push. Switch them on for a clone with
`git config core.hooksPath <this folder>` and off again with `git config --unset core.hooksPath`. The setting is in the
clone's own config, so it also covers the clone's worktrees. Each hook can be skipped once with `--no-verify`, and none
of them changes a file.

| Hook | Refuses | Only warns |
|---|---|---|
| `pre-commit` | a staged text file without a final newline; CR characters in the staged content | clang-format (the repo's `.clang-format`) would change a *changed* line |
| `commit-msg` | `#<number>` in the message: once pushed, GitHub adds a permanent "mentioned" entry to that PR | — |
| `pre-push` | a compile error, or a clang-tidy warning on a line the branch changed against upstream/master | the count of older warnings in those files |

`pre-push`:
- It uses `../tidy/run_tidy.sh` (CI flags, header filter = the package folder of each changed `.cc`).
- It checks the working tree, so it runs only when the pushed commit is HEAD and the changed files have no uncommitted edits. Otherwise it says why and lets the push go.
- It expects the upstream remote to be called `upstream`.
- It takes about 1–2 minutes per changed `.cc`.
- Only changed lines can refuse a push.

clang-format and clang-tidy are found through `LLVM_BIN` in `../config.local`. Without it, `pre-commit` skips the format warning.
