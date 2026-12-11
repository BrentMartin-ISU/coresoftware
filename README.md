# coresoftware dev-tools

Local developer tools for working on [sPHENIX coresoftware](https://github.com/sPHENIX-Collaboration/coresoftware). This branch is an **orphan**: it shares no history with coresoftware, so it can never end up in a pull request to it.

It holds tools only: no data, no outputs, no results.

| Folder | What |
|---|---|
| `hooks/` | git hooks that run CI's cheap checks before a commit or push, through [pre-commit](https://pre-commit.com) (`.pre-commit-config.yaml`; see `hooks/README.md` and `docs/how-it-works/hooks.md`) |
| `tests/` | pytest tests for the hooks: `.venv/Scripts/python -m pytest -q` |
| `tidy/` | `run_tidy.sh`: the sPHENIX stack's clang-tidy (LLVM 20) with the repo's `.clang-tidy` and the CI job's flags, run in WSL on the release headers from CVMFS: no sPHENIX build and no local header copies. Test: `bash tidy/tests/test_run_tidy.sh` |

## Setup

```bash
# a checkout of this branch beside your coresoftware clone, as a worktree of it
git -C coresoftware worktree add ../coresoftware-devtools dev-tools
cd coresoftware-devtools
cp config.example config.local      # then fill in this machine's paths (ignored by git; used by tidy/ and pre-push)
cp config.example.toml config.local.toml   # the same, for the Python hooks
py -3.12 -m venv .venv
.venv/Scripts/python -m pip install --require-hashes -r requirements-hooks.txt
```

Then install the hooks into the clone. The steps, and how to roll back, are in `docs/how-it-works/hooks.md`.

`run_tidy.sh` runs on the coresoftware checkout in `$CORESOFTWARE`, or the git top level of the current folder:

```bash
cd coresoftware && bash ../coresoftware-devtools/tidy/run_tidy.sh offline/packages/KFParticle_sPHENIX/KFParticle_util.cc
```
