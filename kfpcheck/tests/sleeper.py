"""A test check: takes the lock, makes RAM folders, runs a 300 s scope. Run as a script (python3 sleeper.py), so
the signal tests can stop it the way a terminal or VS Code would. With a folder argument, its work folder, RAM area
and lock are in that folder; without one (the Windows HUP test), the real ones."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kfpcheck import jobs, lifetime  # noqa: E402
from kfpcheck.lock import Lock  # noqa: E402

from kfpcheck import config  # noqa: E402

if len(sys.argv) > 1:
    base = Path(sys.argv[1])
    config.WORK, config.SHM, config.OLD_LOCK = base / "work", base / "shm", base / "check.lock"
lock = Lock()


def body() -> int:
    lock.__enter__()
    jobs.shmdir("run/sleeper")
    jobs.shmdir("stage")
    print("ready", flush=True)
    return jobs.scoped("sleeper", 300, ["sleep", "300"])


if __name__ == "__main__":
    sys.exit(lifetime.guarded(body, lock))
