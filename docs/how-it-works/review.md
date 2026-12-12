# How the review command works

`review/review.py` sends one change to outside AI reviewers, on models from other companies than Claude's, and
collects what they find in one file. Today that is CodeRabbit alone: Copilot CLI and opencode were tried and removed on
2026-12-11 (below), and a free API reviewer is being looked into. Claude runs it at the end of a piece of work and before every
coresoftware PR, checks every finding against the code, and shows Brent only what holds up. It replaces a draft PR as
the way to get a second opinion. The steps Claude follows around it live in the `review-pass` skill
(`~/.claude/skills/review-pass/`, outside this repo). The design is in
`docs/superpowers/specs/2026-12-11-review-command-design.md`.

```bash
# from the repo being reviewed
python ../coresoftware-devtools/review/review.py                  # the staged change
python ../coresoftware-devtools/review/review.py --base upstream/master   # the branch, before a PR
python ../coresoftware-devtools/review/review.py verdict RUN coderabbit-4 rejected "the newline is kept (conftest.py:26)"
python ../coresoftware-devtools/review/review.py report RUN
python ../coresoftware-devtools/review/review.py stats
```

## What happens in a run

1. **A clean checkout.** `checkout.py` makes `../<repo>-review-tmp/checkout`: a detached git worktree at HEAD (or at
   the merge base for `--base`), sparse, so only the changed files are there, with the change applied and staged.
   Unstaged edits, ignored files (`config.local.toml`), untracked files (logs) and unchanged files are not in its
   folder. It is still a linked worktree, so git run inside it reaches the whole history (see Known gaps).
   Every changed file is scanned in step 2, binary or not UTF-8 included, since CodeRabbit can read all of them.
   The diff ignores your git settings (no text converters, colour or custom prefixes). The folder is removed when the run ends, also after an error. The change and its file
   list come from one snapshot of the index (`git write-tree`), paths are read with `-z` (non-ASCII names stay
   unquoted), and symlinks are never read. One run per repo at a time: a second one stops with "another review is
   running" (an OS lock in the repo's git folder, freed if the process dies). A leftover folder from a killed run is
   cleared only if it holds exactly what this tool writes there.
2. **The private gate.** `privacy.py` scans every byte that would leave — every line of the diff, including removed
   and context lines and paths, and every whole file — with the R5 patterns (this machine's user folder and computer
   name, PRIVATE_PATTERNS from `config.local.toml`) and with detect-secrets. One hit stops the run; nothing is sent.
3. **The reviewers at once**, 600 s each. Today: CodeRabbit CLI, on OpenAI and Anthropic models (fixed, read
   2026-12-11), run in the checkout; it reads git itself (`review --uncommitted --fresh --agent`). It is a hosted
   service with no local tools.

4. **The run folder** `review/runs/<time>/` (git-ignored): `findings.jsonl`, `status.json`, each reviewer's raw output,
   and `history.jsonl` once verdicts are set. The report is printed.

A reviewer that is not installed, out of quota, times out or fails gets that status; the others still count. Exit
codes: 0 the run was written, 1 nothing was sent.

A reviewer that answers through `prompt.txt` (one JSON line per finding, or `NO_FINDINGS`) is read by
`findings.parse_answer`: a nonzero exit, a refusal or an empty answer is `failed`, never a clean `ok`, and a finding
with missing or mistyped fields is dropped and counted.

## What CodeRabbit can see

`--show-prompts` was meant to show afterwards what had been sent; it keeps nothing for an `--agent --fresh` review in a
detached checkout. So the privacy rests on what the checkout holds and on the gate before sending. Its local output
shows the checkout's path (with the user folder); whether that path is sent is unknown.

## Removed: Copilot CLI and opencode (2026-12-11)

Both are agents built to work through a repo with tools, and both had to be fenced in first: Copilot leaked through
deny rules until an allowlist (`--available-tools=get_context_remaining`) held, and opencode needed every permission
denied and every tool off. Then the first real run showed what was left:

- **Copilot** never saw the change. With `-p` it ignores piped input, the change (113 KB) is over Windows' ~32 KB
  command line, and `--attachment` takes only images and "native documents" (`.diff` and `.txt` refused). The one
  remaining way in is its file-reading tool, which is what had leaked.
- **opencode** hit its free quota and reported `ok`: the `Error:` line came wrapped in colour codes. Its free tier
  allows about one request before "Free usage limit reached".

Both were uninstalled. The lesson kept: a reviewer should be a plain text-in, text-out call with no tools to lock down.

## Verdicts and the counts

Every finding starts unverified. Claude checks it against the code and sets `confirmed`, `rejected` or `disputed`
(a fresh subagent, given only the finding and the code, disagreed with a rejection). `--same-as` links two reviewers'
findings about the same bug. Per reviewer the report counts raised / confirmed / unique, where unique means confirmed
and no other reviewer's finding is linked to it. `stats` adds them up over every run: after a reviewer's first 10
reviews, one with no unique catch is up for removal (Brent decides).

## Costs and limits

CodeRabbit's free tier allows 3 reviews per rolling hour (`coderabbit review --usage`). Reviewers stay free: no paid
API.

## Known gaps

- Whether CodeRabbit sends its working directory's path is unknown (no after-send check is possible).
- The checkout is a linked worktree: git run inside it can read every commit, every local branch (unpushed ones too),
  commit messages and the remote's address. CodeRabbit runs git there; in the 2026-12-11 probe and first run it
  reviewed only the change, and nothing stops it reading more. Accepted by Brent 2026-12-12 as a minor risk (a
  well-established service that behaved). The fix, if wanted: build the checkout as a fresh `git init` repo holding
  only the base versions of the changed files, then apply the change; nothing else is there to read.
- Sparse-checkout in a worktree turns on `extensions.worktreeConfig` in the repo's shared config (left in place).
- Free model policies can change without notice.
- CodeRabbit runs inside the checkout: if a change adds a symlink, it could open the linked file (not yet refused).
- The verification subagent is also Claude: it removes anchoring on Claude's verdict, not blind spots Claude models
  share.
