"""How a check ends: whatever stops it (it finishes, fails, Ctrl+C, kill, its terminal or wsl.exe going away), one
`finally` stops its scopes and, if it held the lock, removes its RAM folders and releases the lock.

TERM, INT and HUP become SystemExit(143 / 130 / 129), the exit codes a shell gives, so the cleanup runs as the
exception unwinds. kill -9 cannot be caught: its scopes live on, and the next check sweeps them.
"""

import signal
from pathlib import Path
from typing import Callable

from kfpcheck import config, jobs
from kfpcheck.lock import Lock

EXIT = {signal.SIGTERM: 143, signal.SIGINT: 130, signal.SIGHUP: 129}
RAM_NAMES = ("run", "host", "stage")
RAM_PREFIXES = ("src-", "macros-", "ctmp-", "build-", "conditions-")
_log: Path | None = None  # the check's own log (runs/<ts>/check.log): every line said is kept there too


def _exit_on(signum, _frame):
    for sig in EXIT:  # from the first signal on, a second one must not cut the cleanup short
        signal.signal(sig, signal.SIG_IGN)
    raise SystemExit(EXIT[signum])


def log_to(path: Path | None) -> None:
    """From now on every line said is appended to PATH as well (None: no more)."""
    global _log
    _log = path


def _say(line: str) -> None:
    try:
        print(line, flush=True)
    except OSError:  # the terminal is gone (HUP): the cleanup still runs
        pass
    if _log is not None:
        try:
            with _log.open("a") as f:
                f.write(line + "\n")
        except OSError:  # a full disk or a removed run folder must not stop the check
            pass


def remove_ram_folders() -> None:
    """This check's RAM folders: real folders only, never through a link."""
    if not jobs.shm_ok():
        return
    for entry in config.SHM.iterdir():
        if (
            (entry.name in RAM_NAMES or entry.name.startswith(RAM_PREFIXES))
            and entry.is_dir()
            and not entry.is_symlink()
        ):
            try:
                jobs.remove_tree(entry)
            except OSError:
                pass


def guarded(body: Callable[[], int], lock: Lock | None = None) -> int:
    """Runs BODY as a check. LOCK is the check's lock, taken by BODY; the RAM folders are removed only if it held
    it (a check refused at the lock touches nothing of the check that holds it)."""
    previous = {sig: signal.signal(sig, _exit_on) for sig in EXIT}
    try:
        swept = jobs.sweep_orphans()
        if swept:
            _say(f"preflight: stopped leftover scopes of an ended check: {' '.join(swept)}")
        return body()
    finally:
        for sig in EXIT:  # a second signal must not cut the cleanup short
            signal.signal(sig, signal.SIG_IGN)
        try:
            jobs.stop_scopes()
            if lock is not None and lock.held:
                remove_ram_folders()
                lock.__exit__(None, None, None)
        finally:
            for sig, handler in previous.items():
                signal.signal(sig, handler)
