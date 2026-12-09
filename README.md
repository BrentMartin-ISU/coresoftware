# coresoftware dev-tools

Local developer tools for working on [sPHENIX coresoftware](https://github.com/sPHENIX-Collaboration/coresoftware). This branch is an **orphan**: it shares no history with coresoftware, so it can never end up in a pull request to it.

It holds tools only: no data, no outputs, no results.

| Folder | What |
|---|---|
| `hooks/` | git hooks that run CI's cheap checks before a commit or push (see `hooks/README.md`) |
| `tidy/` | `run_tidy.sh`: clang-tidy with the repo's `.clang-tidy` and the CI job's flags, without a full sPHENIX build (`stubs/` stand in for ACTS/Eigen headers) |

## Setup

```bash
# a checkout of this branch beside your coresoftware clone, as a worktree of it
git -C coresoftware worktree add ../coresoftware-devtools dev-tools
cd coresoftware-devtools
cp config.example config.local      # then fill in this machine's paths (config.local is ignored by git)
git -C ../coresoftware config core.hooksPath "$(pwd)/hooks"
```

`run_tidy.sh` runs on the coresoftware checkout in `$CORESOFTWARE`, or the git top level of the current folder:

```bash
cd coresoftware && bash ../coresoftware-devtools/tidy/run_tidy.sh offline/packages/KFParticle_sPHENIX/KFParticle_util.cc
```
