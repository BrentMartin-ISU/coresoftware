# How a check starts and stops: scopes, signals, the lock

A check runs builds, ROOT jobs and containers that can take many minutes and gigabytes of memory. It can be stopped
in many ways: it finishes, it fails, you press Ctrl+C, you press the trash can on a VS Code task, or something kills
it outright. Whatever happens, it must not leave a container running, a RAM folder filling memory, or a lock that
blocks the next check. This note explains how `kfpcheck/jobs.py`, `kfpcheck/lifetime.py` and `kfpcheck/lock.py`
make sure of that.

## The pieces

```
cli.main(["check", ...])
  └─ lifetime.guarded(body, lock)      signal handlers; sweep orphans; finally: clean up
       └─ body: preflight (lock.Lock: one check at a time), then the stages
            └─ jobs.scoped(name, seconds, argv)   one systemd scope per stage
                 └─ systemd-run --user --scope ... timeout ... apptainer exec ... bash run_job.sh
```

## What a scope is, and why each job gets one

systemd groups processes into units. A *scope* is a unit made around a process you start yourself:
`systemd-run --user --scope --unit=kfpcheck-1234-build-new <command>` runs the command inside a new scope with that
name. Everything the command starts — `timeout`, `apptainer`, the container's `bash`, `root.exe`, the image mount
helper — lands in the same scope, however deep, and whether or not it tries to detach.

That gives three things a plain child process doesn't:

- **One stop for everything.** `systemctl --user stop kfpcheck-1234-build-new.scope` ends every process in the scope
  (TERM, then KILL after `TimeoutStopSec=15`). Killing a process tree by hand misses processes that moved to their
  own group; the container's mount helper does exactly that.
- **Limits that hold.** `-p MemoryMax=3200M -p MemorySwapMax=0` applies to the whole scope. A job that goes past it
  is killed by the kernel (the journal says `oom-kill`), and swapping can't slow the machine down instead.
- **A name you can find later.** `kfpcheck-<pid>-<name>`: the pid is the check that started it. If that check is
  gone, the scope is an orphan, and the next check can tell (see `kill -9` below).

After a scope ends it is stopped and `reset-failed`, so a job killed at its memory cap doesn't stay listed as
"failed".

## Why `start_new_session`

A terminal sends its signals (Ctrl+C is INT; closing it is HUP) to every process in its foreground *process
group*. If a job shared the check's group, Ctrl+C would hit the check and the job at once, and the job could die
half-way through writing before the check decides what to do. `subprocess.Popen(..., start_new_session=True)` puts
each scope's process in its own session and group, so only the check gets the signal, and the check stops its
scopes in order.

## TERM, INT, HUP, and which one VS Code sends

| signal | who sends it | exit code |
|---|---|---|
| INT | Ctrl+C in the terminal | 130 |
| TERM | `kill <pid>`, systemd, shutdown | 143 |
| HUP | the terminal went away — including the `wsl.exe` that started the check | 129 |
| KILL | `kill -9`; cannot be caught | — |

The exit codes are 128 + the signal number, what a shell reports, so the old harness and the new one agree.

When you stop a VS Code task (the trash can, or "Terminate Task"), VS Code kills the Windows process it started. For a
check that is `wsl.exe`. Inside WSL, the check sees its terminal disappear and gets **HUP**.

HUP's default action ends the process at once, without running any `finally`. Checked by removing the HUP handler:
stopping the task killed the check, and its scope (`timeout ... sleep 300`) kept running, re-parented to init,
exactly as after `kill -9`. With the handler, HUP is just another clean exit.
`tests/test_kfpcheck_wsl.py::test_hup_by_killing_wsl_exe` does what VS Code does and checks the result.

## How one `finally` cleans up

`lifetime.guarded` turns each of the three signals into `SystemExit(143 / 130 / 129)`. An exception unwinds the
stack, so every `finally` on the way runs:

1. `jobs.scoped`'s own `finally` stops the scope it was waiting on.
2. `guarded`'s `finally` first ignores further signals (a second Ctrl+C must not cut the cleanup short), then stops
   every `kfpcheck-<this pid>-*` scope, and — only if this check held the lock — removes its RAM folders (`run`,
   `host`, `stage`, `src-*`, `macros-*`, `ctmp-*`, `build-*`) and releases the lock.

"Only if it held the lock" matters: a second check refused at the lock (`FAIL preflight: another check is running`)
shares the RAM area with the one that holds it, and must not delete that check's folders.

The RAM folders are removed as real folders only. A symlink planted in the RAM area is left alone, never followed, so
cleanup can't delete anything outside it.

## Why the lock can't leak to a job

The lock is `flock` on a file. `flock` belongs to the *open file*, not the process: any process holding a copy of
the descriptor holds the lock. In the old harness the descriptor was opened by bash (`exec 9>check.lock`), and every
child started afterwards inherited fd 9 — including the job scopes. If the check died with `kill -9`, an orphan job
still held the lock, and the next check was refused until the job ended.

Python opens files *non-inheritable* by default, so no child gets the descriptor, and `Lock.__exit__` releases by
closing it (not `LOCK_UN`, which would release the lock for every process sharing the file, hiding a leak).
`test_not_inherited_by_children` starts a child with `close_fds=False` on purpose, so the test depends on the lock's
own flag, not on `Popen`'s default.

## What `kill -9` leaves, and how the next check sweeps it

`kill -9` can't be caught, so no `finally` runs: the check's scopes keep running, its RAM folders stay, and the lock
is released (the kernel closes the dead process's files). The next check starts with `jobs.sweep_orphans()`: it lists
the active `kfpcheck-*` scopes, and stops those whose `<pid>` is no longer a running process, printing

```
preflight: stopped leftover scopes of an ended check: kfpcheck-1234-new
```

A scope whose pid is alive is never touched. The leftover RAM folders are removed at the end of the next check that
holds the lock.

## What changed from the old harness

| | old (`Claude outputs/kfp_check`, bash) | new (`kfpcheck/`, Python) |
|---|---|---|
| work folder | `~/kfp_check` | `~/kfpcheck` |
| RAM area | `/run/user/<uid>/kfp_check` | `/run/user/<uid>/kfpcheck` |
| lock | `~/kfp_check/check.lock` (shared with the new harness until the cutover) | `~/kfpcheck/check.lock` |
| scopes | `setsid systemd-run --scope` | `systemd-run --scope`, `start_new_session=True` |
| signals | `trap 'exit 130' INT` etc., cleanup in `trap ... EXIT` | handlers raise `SystemExit`, cleanup in `finally` |
| lock in jobs | inherited (fd 9) | not inherited |
| orphan scopes | stayed until stopped by hand | swept by the next check |
| unsafe output (planted symlink) | exit 3, but `job.log` still copied into the folder | exit 3, nothing written into the folder |

History: the old bash harness (`Claude outputs/kfp_check`) ran beside this one through Part 3, the two sharing its
lock file so they never ran at once. Parity runs (a full check, a changed physics result, a broken build) gave the
same verdicts, and at the 3e cutover the old harness and its work folder were deleted and the lock moved to
`~/kfpcheck/check.lock`.
