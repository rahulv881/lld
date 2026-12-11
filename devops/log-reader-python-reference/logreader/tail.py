"""Group 6: `tail -f`, made testable.

Follower(path, from_start=False)
  poll() -> list[str]   new COMPLETE lines (without "\n") appended since the last poll.
    * First poll opens the file. from_start=False -> start at the current end (like tail -f -n0).
    * A partial line (no "\n" yet) is buffered and returned only once its "\n" arrives.
    * Read in binary and decode each complete line as UTF-8 (errors="replace"), so a multi-byte
      character split across two writes is not corrupted.
    * Truncation (file size < our position, e.g. `> app.log`): restart from offset 0,
      drop the partial buffer.
    * Rotation (path now points at a different inode, e.g. app.log -> app.log.1 and a new
      app.log is created): first drain what is left in the OLD file, then switch to the new
      file and read it from the start.
    * If the path does not exist (between rotate and create), return [] and keep waiting.
  close()

follow(path, poll_interval, stop, from_start=False) -> Iterator[str]
  Loop: yield lines from poll(); sleep poll_interval when there was nothing; exit when stop()
  returns True. Always close the file (try/finally).
"""
from __future__ import annotations

import os
import time
from typing import BinaryIO, Callable, Iterator


class Follower:
    def __init__(self, path: str | os.PathLike, from_start: bool = False):
        self.path = os.fspath(path)
        self.from_start = from_start
        self._f: BinaryIO | None = None
        self._ino: int | None = None
        self._buf = b""

    def _open(self, from_start: bool) -> None:
        self._f = open(self.path, "rb")
        self._ino = os.fstat(self._f.fileno()).st_ino
        if not from_start:
            self._f.seek(0, os.SEEK_END)
        self._buf = b""

    def _read_available(self) -> list[str]:
        assert self._f is not None
        data = self._f.read()
        if not data:
            return []
        self._buf += data
        *complete, self._buf = self._buf.split(b"\n")
        return [c.rstrip(b"\r").decode("utf-8", errors="replace") for c in complete]

    def poll(self) -> list[str]:
        try:
            st = os.stat(self.path)
        except FileNotFoundError:
            return []
        if self._f is None:
            self._open(self.from_start)
            return self._read_available()
        out: list[str] = []
        if st.st_ino != self._ino:
            out.extend(self._read_available())  # drain the rotated-away file
            self._f.close()
            self._open(from_start=True)
        elif st.st_size < self._f.tell():
            self._f.seek(0)
            self._buf = b""
        out.extend(self._read_available())
        return out

    def close(self) -> None:
        if self._f is not None:
            self._f.close()
            self._f = None

    def __enter__(self) -> "Follower":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


def follow(
    path: str | os.PathLike,
    poll_interval: float = 0.5,
    stop: Callable[[], bool] = lambda: False,
    from_start: bool = False,
) -> Iterator[str]:
    f = Follower(path, from_start)
    try:
        while not stop():
            lines = f.poll()
            if lines:
                yield from lines
            else:
                time.sleep(poll_interval)
    finally:
        f.close()
