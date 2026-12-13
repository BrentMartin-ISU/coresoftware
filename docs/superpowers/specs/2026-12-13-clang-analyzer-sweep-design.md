# clang-analyzer sweep: design

Short design (small change). Approved approach: 2026-12-13.

## Why

The harness checks changes: clang-tidy on changed lines, kfpcheck comparing base against new, CodeRabbit on one
diff. None of it looks for subtle bugs already in the code, and the checks it runs match patterns on single lines. The
subtle bugs found so far (PID on intermediates, the Xi- ranking loss, the CopyTo leak, the EventEvaluator off-by-one)
came from reading the code by hand. clang-analyzer follows paths through a function and across calls, so it finds
null dereferences, use-after-free, leaks and uninitialised reads that pattern checks miss.

## Goals

- A by-hand sweep of KFParticle_sPHENIX with the `clang-analyzer-*` checks only.
- Each run prints what changed since the accepted baseline: new hits and fixed hits, plus files that failed to
  compile and the run time.
- A run that couldn't check a file says so. It never reports that file as clean.

## Non-goals

- Packages beyond KFP. Covering them means reading each package's flags from its `Makefile.am`, and is a separate
  decision once KFP shows whether the hits are worth the review time.
- Running from a hook or blocking anything. The sweep only reports.
- Fixing the hits. Triaging them is Brent's work, one at a time.

## Anti-goals

- Noise that eats review time: an old hit must not reappear as new because lines moved.
- A slow sweep that nobody runs. KFP should take minutes.

## Approaches

1. **New `tidy/sweep.py` on top of `tidy.py` (picked).** Calls the existing `tidy.py --json` path with
   `-checks=-*,clang-analyzer-*` (clang-tidy appends command-line checks, so the leading `-*` drops the repo's list) and
   diffs the result against a baseline. It reuses the stack setup, `compile_commands.json` and the diagnostic parser,
   so the only new logic is the baseline.
2. **Add the analyzer to the pre-push hook's strict checks.** Rejected: the hook covers changed lines only, which
   is exactly the gap, and the analyzer is too slow for a push.
3. **scan-build / CodeChecker.** Rejected: new tools to install and maintain, and scan-build needs a real build,
   which we don't do locally.

## Design

- `tidy/sweep.py`, run in WSL from the checkout root, like `tidy.py`. Default: every `.cc` of KFParticle_sPHENIX,
  header filter `KFParticle_sPHENIX`.
- Checks: all of `clang-analyzer-*` except `optin.performance.Padding` (dropped 2026-12-13: struct layout, not a
  bug), nothing else. The repo's own checks are already covered by CI and the hook.
- Baseline: a JSON file outside the checkout, `~/kfpcheck/tidy/<checkout folder>/sweep-baseline.json` in WSL, beside
  that checkout's `compile_commands.json`, so accepting in one worktree never changes another's. A hit's key is
  (file, check, message), without line or column, kept as a count per key so two identical hits in one file stay
  two.
- Output: new hits as `path:line:col: warning: message [check]` (VS Code's problem matcher reads this), then fixed
  keys, then one summary line: `sweep: N new, M fixed, K accepted, F files failed to compile, took Ts`.
- The baseline changes only with `--accept`, which stores the current run as the new baseline. Without it, new hits
  keep showing on every run until Brent accepts them or they're fixed. The first run has no baseline, so every hit
  is new.
- A VS Code task "clang-analyzer sweep KFP" in `vscode/tasks.json`, like the existing clang-tidy task.
- Tests: pytest for the baseline diff (keys, counts, moved lines, accept), as the other tidy tests do; one WSL test
  that runs the sweep on one KFP file.

## Left to the builder

- Whether `sweep.py` imports `tidy.run`'s pieces or calls `tidy.py --json` as a subprocess; prefer importing if
  that needs no change to `tidy.py`'s behaviour.
- The exact message normalisation for the key, if analyzer messages embed line numbers ("Assuming ... at line N").
