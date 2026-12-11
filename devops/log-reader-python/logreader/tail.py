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
        # TODO Group 6: what state do you need? (file handle, inode, partial-line buffer, ...)

    def poll(self) -> list[str]:
        # TODO Group 6. Hint: os.stat(path).st_ino vs os.fstat(f.fileno()).st_ino tells you about
        # rotation; st_size < f.tell() tells you about truncation.
        raise NotImplementedError("Group 6")

    def close(self) -> None:
        raise NotImplementedError("Group 6")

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
    # TODO Group 6
    raise NotImplementedError("Group 6")
