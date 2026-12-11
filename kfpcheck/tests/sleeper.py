"""A test check: takes the lock, makes RAM folders, runs a 300 s scope. Run as a script (python3 sleeper.py), so
the signal tests can stop it the way a terminal or VS Code would."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kfpcheck import jobs, lifetime  # noqa: E402
from kfpcheck.lock import Lock  # noqa: E402

lock = Lock()


def body() -> int:
    lock.__enter__()
    jobs.shmdir("run/sleeper")
    jobs.shmdir("stage")
    print("ready", flush=True)
    return jobs.scoped("sleeper", 300, ["sleep", "300"])


if __name__ == "__main__":
    sys.exit(lifetime.guarded(body, lock))
