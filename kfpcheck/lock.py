"""One check at a time: flock on the old harness's lock file, so the old and the new harness never run together.

The descriptor is non-inheritable (Python's default, kept on purpose): a container or job started under the lock
does not hold it, so a stray child cannot block the next check. Closing the descriptor releases the lock.
"""
import fcntl
import os
from pathlib import Path

from kfpcheck import config


class Busy(Exception):
    pass


class Lock:
    def __init__(self, path: Path | None = None):
        self.path = Path(path) if path is not None else config.OLD_LOCK  # read now, so tests can point it away
        self.fd: int | None = None

    @property
    def held(self) -> bool:
        return self.fd is not None

    def __enter__(self) -> "Lock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(fd)
            raise Busy(f"another check holds {self.path}") from None
        self.fd = fd
        return self

    def __exit__(self, *exc) -> None:
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None
