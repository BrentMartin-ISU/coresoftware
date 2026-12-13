# coresoftware dev-tools

Local developer tools for working on [sPHENIX coresoftware](https://github.com/sPHENIX-Collaboration/coresoftware). This branch is an **orphan**: it shares no history with coresoftware, so it can never end up in a pull request to it.

It holds tools only: no data, no outputs, no results.

| Folder | What |
|---|---|
| `hooks/` | git hooks that run CI's cheap checks before a commit or push, through [pre-commit](https://pre-commit.com) (`.pre-commit-config.yaml`; see `hooks/README.md` and `docs/how-it-works/hooks.md`) |
| `review/` | outside AI reviewers (today CodeRabbit) on one change, private content kept back; Claude verifies the findings (see `docs/how-it-works/review.md`) |
| `tests/` | pytest tests for the hooks: `.venv/Scripts/python -m pytest -q` |
| `tidy/` | clang-tidy as CI runs it: `compile_commands.json` with the CI job's flags and the stack's `run-clang-tidy` (LLVM 20), in WSL on the release headers from CVMFS; no sPHENIX build. Used by the push hook and the VS Code task. Also `sweep.py`: the clang-analyzer checks over KFP by hand, against an accepted baseline (see `docs/how-it-works/tidy.md`) |
| `vscode/` | `tasks.json`, a template for `coresoftware/.vscode/`: the KFP check, clang-tidy into the Problems panel, the tests |

## Setup

```bash
# a checkout of this branch beside your coresoftware clone, as a worktree of it
git -C coresoftware worktree add ../coresoftware-devtools dev-tools
cd coresoftware-devtools
cp config.example.toml config.local.toml   # then fill in this machine's settings (ignored by git)
py -3.12 -m venv .venv
.venv/Scripts/python -m pip install --require-hashes -r requirements-hooks.txt
```

Then install the hooks into the clone. The steps, and how to roll back, are in `docs/how-it-works/hooks.md`.

clang-tidy by hand, from the checkout root (or the VS Code task "clang-tidy KFP"):

```bash
wsl.exe -- python3 ../coresoftware-devtools/tidy/tidy.py offline/packages/KFParticle_sPHENIX/KFParticle_util.cc
```

The clang-analyzer sweep of KFP by hand, from the checkout root (`--accept` keeps this run's hits as the baseline):

```bash
wsl.exe -- python3 ../coresoftware-devtools/tidy/sweep.py
```

Verdicts on its hits and the write-up (`docs/sweep/write-up.md`), from the checkout root:

```bash
wsl.exe -- python3 ../coresoftware-devtools/tidy/audit.py --stub offline/packages/KFParticle_sPHENIX
wsl.exe -- python3 ../coresoftware-devtools/tidy/writeup.py
```
