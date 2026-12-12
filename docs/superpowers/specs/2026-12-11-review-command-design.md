# review: three outside AI reviewers on one change — design

> **Update 2026-12-11 (after the first real run):** Copilot CLI and opencode were removed, at Brent's request:
> Copilot could not receive the change while locked down, and opencode's free quota was spent and misreported as `ok`.
> CodeRabbit is the only reviewer for now; a free, tool-less API reviewer is being looked into (no paid APIs). What is
> current lives in `docs/how-it-works/review.md`; this document is the design as approved.

2026-12-11. Approach A, picked by Brent after brainstorming; design exam held the same day
(note: `Claude outputs/docs/learn/2026-12-11-design-review-command.md`).

## Intent

A second (and third, and fourth) opinion from model families other than Claude's, before code is committed or a
coresoftware PR is opened, so no draft PR is needed to get one. Brent's words: a confidence buyer — even a reviewer
that rarely catches anything is insurance against the problem nobody expected. Claude runs it at the end of a piece of
work and before every coresoftware PR, verifies every finding, and Brent sees only what survives plus a one-line reason
for each rejection.

**Success, checkable:** per reviewer, the number of confirmed findings that neither other reviewer raised ("unique
catches"). After a reviewer's first 10 reviews, one with zero unique catches is up for removal; the decision is Brent's.

## Goals

- One command reviews one change with CodeRabbit, Copilot and opencode in parallel, each on a different vendor.
- Every reviewer sees exactly the same change.
- Nothing private leaves the machine: no ignored files, no unstaged edits, no PRIVATE_PATTERNS.
- One findings file per run, in one shape, kept with the raw output; verdicts recorded on it; counts per reviewer.
- A reviewer that is out of quota, refused, or fails is recorded as such; the others' results still count.

## Non-goals

- Not a git hook (CodeRabbit ~3.5 min and 3 reviews/hour, Copilot credits per run).
- No automatic fixing, no posting anywhere (no PR comments).
- Not a replacement for the Opus final review of a plan; it runs beside it.

## Anti-goals (a failure even if it works)

- An outside reviewer gets a tool that can read or run anything (the Copilot empty `--available-tools` slip).
- A private value or file reaches a reviewer.
- Brent spends his review time on false alarms: unverified findings never reach him.

## Approaches

- **A. `review/` package in dev-tools (picked).** Adapters with tested lockdown flags and parsers; findings file;
  verdict and stats commands. Costs one more piece to keep up. Picked because the lockdown is a security rule and only
  code with a test holds it (an empty `--available-tools` silently left Copilot's read tools on).
- B. Written steps Claude follows by hand. No upkeep, but the lockdown lives in prose and the counts by hand.
- C. A pre-push hook. Too slow and paid per push.

## Decisions

1. **Where:** `review/` in dev-tools, run with Windows Python from `.venv` (the three CLIs are Windows programs), like
   `hooks/`. Run as `python ../coresoftware-devtools/review/review.py` from the repo being reviewed.
2. **Which change:** `--staged` (default: the index against HEAD) or `--base <ref>` (the branch against e.g.
   `upstream/master`, for pre-PR). Unstaged edits are never reviewed.
3. **Same change for all, nothing private present (exam Q2/Q4):** the command builds a clean temporary checkout —
   a detached `git worktree` at HEAD (or at the base for `--base`), sparse: only the changed files' paths are checked
   out (my call: coresoftware is large, and a reviewer can't see what isn't there) — and applies the change there
   uncommitted. All three reviewers review that checkout. The checkout is removed when the run ends, on every path.
   Location: a sibling folder of the repo, `../<repo>-review-tmp`, not %TEMP% (my call).
4. **Private check before sending:** every byte any reviewer can receive is scanned — the whole diff (added,
   removed and context lines, file paths) and the full text of every file in the sparse checkout — with the R5
   patterns from `hooks/rules.py` (machine names and PRIVATE_PATTERNS from config.local.toml) and with detect-secrets
   (the `secrets` hook's scanner and its `.secrets.baseline`). A hit stops the run before any reviewer starts (my
   call, builder check: R5 alone sees only added lines, but an old private value on an unchanged line would be sent).
5. **DROPPED after the probe (2026-12-11): ~~Private check after CodeRabbit~~** `--show-prompts` keeps no prompts for an `--agent --fresh` review in a detached checkout. Was: `coderabbit review --show-prompts` prints what was sent; the same R5 patterns
   are searched in it. A hit is reported loudly (it cannot be unsent) and the run is marked failed.
6. **CodeRabbit:** `coderabbit review --uncommitted --fresh --agent` in the checkout (`--fresh`: no reuse of its
   local checkpoint, which would review only what changed since its last review). Free tier: 3 reviews per hour.
7. **Copilot:** `copilot -C <empty folder> -p <prompt> --model auto --available-tools=get_context_remaining --no-custom-instructions --disable-builtin-mcps
   --disallow-temp-dir --no-ask-user --deny-tool shell --deny-tool write --deny-tool read --deny-tool memory
   --deny-tool url --output-format json`, the change on stdin. The resolved model is read from
   `session.auto_mode_resolved` and recorded. Any tool call other than `get_context_remaining` marks the run failed
   (the lockdown broke). Probes 2026-12-11: deny rules alone leak (file_search, grep_search via a `task` subagent,
   GitHub code search, sql ran); the one-tool allowlist (written with `=`) plus the deny rules: zero tool calls.
8. **opencode:** `opencode run --model opencode/<m> --file <change> --archived <prompt>` in the checkout, with an
   `opencode.json` there that denies every permission (`"*": "deny"`) and disables every tool (`"tools": {"*":
   false}`), so the answer comes in one request. On "Free usage limit reached" it moves to the next model of an
   allowlist (see below); every refusal is logged per model. If, over the first week, every model is refused at the
   same moment, the fallback list is removed (exam: per-model limit unverified).
9. **Whole files (Brent's Q2 idea):** Copilot and opencode get the full text of each changed file along with the
   diff, behind a switch, default off until one comparison (same change, with and without) shows it finds more.
10. **Parallel:** the three run at once; the run takes as long as the slowest. Each has a timeout (my call: 10 min).
11. **Vendors:** each run records each reviewer's model. CodeRabbit doesn't report one, so its vendors are a
    constant with a read date (OpenAI and Anthropic, from its docs, my call); Copilot's comes from
    `session.auto_mode_resolved`; opencode's from the allowlist. If two reviewers resolve to the same vendor (e.g. Copilot
    `auto` picks an OpenAI model while CodeRabbit uses OpenAI), the report flags the overlap; the run still counts.
12. **Findings file:** `review/runs/<timestamp>/` in dev-tools (git-ignored): `findings.jsonl` (one finding per line:
    id, reviewer, model, file, line, severity, title, detail, verdict, reason, same_as) and each reviewer's raw output.
13. **Verification (exam Q3):** Claude checks every finding against the code. A finding Claude would reject goes to a
    fresh subagent on the most capable model with the finding and the code only — not Claude's verdict or reasoning.
    If the subagent disagrees, the finding goes to Brent as disputed. Verdicts are recorded with
    `review.py verdict <run> <id> confirmed|rejected|disputed "<reason>" [--same-as <id>]`. Claude marks two
    reviewers' findings as the same bug with `--same-as` while verifying (my call: no automatic matching; one bug on
    different lines, or two bugs on one line, defeat file+line). Brent's decision on a disputed finding is recorded
    by running `verdict` again; the earlier verdict stays in the raw log (my call).
14. **Report:** `review.py report <run>`: confirmed and disputed findings in full, rejected ones one line each, and per
    reviewer raised / confirmed / unique. Unique = confirmed and no other reviewer's finding is `same_as` it. A
    disputed finding counts as raised, not confirmed, until Brent decides (my call). `review.py stats`: the same counts over all runs (the success measure).

## Allowlist of opencode free models

From <https://opencode.ai/docs/zen> (read 2026-12-11, "Free models" and "Privacy" sections). Only models whose
data is not used for training are allowed; zero retention first (my call on the order):

| Order | Model id | Policy on the page |
| --- | --- | --- |
| 1 | `deepseek-v4.1-flash-free` | "Its provider follows a zero-retention policy and does not use your data for model training." |
| 2 | `hy4-flash-free` | Same sentence. |
| 3 | `mimo-v2.6-flash-free` | No exception listed, so the page's general rule applies: zero retention, no training. |
| 4 | `muse-ember-1.1-free` | "Not used for model training. Data is retained for 30 days." "Its own daily request limit." |
| 5 | `subq-savant-1.4-free` | "Not used for model training, but requests are retained and may be reviewed by the provider to detect misuse." Own daily limit. |

Excluded: Big Pickle, Tidepool Alpha, Seaglass Alpha, Iceman, Flint 1.1 (free-period data used to improve the
model), both Nemotron 3.5 (NVIDIA: "do not submit personal or confidential data", use logged), Jev 1.13 (provider
not named). The list lives in one place in the code with the read date; free models come and go ("for a limited
time"), so a model id the gateway doesn't know is recorded and skipped, not fatal. Mixed with Copilot/CodeRabbit
vendors, these are DeepSeek, Xiaomi (MiMo) and others not otherwise used: no overlap.

## Constraints

- Hash-pinned Python dependencies only (requirements-hooks.txt); prefer none beyond the standard library.
- Tests never call a reviewer: adapters are tested on saved real outputs; the lockdown flags are pinned by a test.
- Fast tests in seconds; ruff check and format clean; no real run data committed (saved outputs come from dev-tools'
  own code changes, scrubbed of machine names).

15. **Claude's side lives in a skill (Brent, 2026-12-11):** `~/.claude/skills/review-pass/SKILL.md` — when to run
    (end of work, before every coresoftware PR), verifying each finding, the blind subagent's exact prompt (finding
    and code, no verdict), `--same-as` marking, what Brent is shown. Skills are meant to evolve: the skill keeps a
    dated log like design-exam's. Out of the git repo, like the other skills.

## First task: probes (builder check)

Before the adapters are built, one probe task checks, on a throwaway change in dev-tools:

- `coderabbit review --uncommitted --fresh --agent` works in a detached sparse `git worktree` (`.git` is a file). If
  not: a sparse `git clone --no-checkout` of the local repo instead (same privacy property).
- whether `--show-prompts` reads the prompts of the review just run (no second review against the 3/hour quota). If
  it needs a second review, decision 5 is dropped and recorded as an accepted risk.
- whether `--show-prompts` shows everything sent, as far as the CLI can tell (compare it with the checkout's files).
- `opencode debug agents` run in the checkout: the deny-all rules come last even with a user-level config present.
  This costs no request.

## Left to the builder

The prompt text for Copilot and opencode (one JSON line per finding, or NO_FINDINGS; the trial prompt worked); how the
three outputs are parsed into the one shape; CLI argument parsing; the report's layout.

## Accepted risks

- Unverified: Copilot's cost per review on a real diff (0.1 credit was a tiny prompt). Check: `--usage-output-file` on
  the first real run, recorded in the run folder.
- Settled by the probe: deny rules don't cover every Copilot tool; the allowlist does (see decision 7).
- No after-send check (decision 5 dropped): privacy rests on the sparse checkout and the before-send scan. CodeRabbit's
  local output shows its working directory (which holds the user folder); whether it is sent is unknown.
- Partly verified: opencode's free limit is per model. The docs give Muse Ember and SubQ Savant "its own daily
  request limit"; the others aren't stated. Check: refusals per model, first week.
- Free model policies can change without notice; the allowlist is only as good as its read date.
- The verification subagent is also Claude: it removes anchoring on Claude's verdict, not blind spots shared by Claude
  models.
