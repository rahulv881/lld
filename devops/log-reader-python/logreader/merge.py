"""Group 3: merge time-sorted files into one time-sorted stream.

merge_sorted(streams)
  * each input stream is already sorted by ts.
  * output is sorted by ts. Ties: the record from the EARLIER stream (lower index) comes first;
    within one stream the original order is kept (stable).
  * lazy: never pull more than one record ahead from each stream. Memory O(k), time O(n log k).
  * Do NOT use heapq.merge or sorted() over everything; write the heap loop yourself.

BoundedReorderer(max_delay)
  Real files are only *almost* sorted: a record can be written up to `max_delay` after a later one.
  push(rec) returns the records that are now safe to emit, in ts order.
    * watermark = (largest ts seen so far) - max_delay
    * emit every buffered record with ts <= watermark
  flush() returns everything still buffered, in order.
  A record with ts < (ts of the last record already emitted) is LATE: drop it and count it in
  `late_dropped`. A record equal to the last emitted ts is NOT late.
  Ties keep arrival order.
  Write a concrete example in a comment before coding the comparison!
"""

from __future__ import annotations

import heapq
import itertools
import os
from datetime import datetime, timedelta
from typing import Iterable, Iterator

from .models import LogRecord
from .reader import ReadStats, read_records


def merge_sorted(streams: Iterable[Iterable[LogRecord]]) -> Iterator[LogRecord]:
    # TODO Group 3. Question to answer before coding: what goes in each heap entry, and why can
    # a plain (ts, record) tuple crash?
    raise NotImplementedError("Group 3")


def merge_files(paths: Iterable[str | os.PathLike], stats: ReadStats | None = None) -> Iterator[LogRecord]:
    # TODO Group 3 (one line once merge_sorted works)
    raise NotImplementedError("Group 3")


class BoundedReorderer:
    # TODO Group 3. Write your concrete example here first, e.g.
    #   max_delay = 2s, push 10:00:05 -> watermark = ?, emit = ?
    #   push 10:00:03 -> ?
    #   push 10:00:02 -> ?
    def __init__(self, max_delay: timedelta):
        self.max_delay = max_delay
        self.late_dropped = 0

    def push(self, rec: LogRecord) -> list[LogRecord]:
        raise NotImplementedError("Group 3")

    def flush(self) -> list[LogRecord]:
        raise NotImplementedError("Group 3")


def reorder(records: Iterable[LogRecord], max_delay: timedelta) -> Iterator[LogRecord]:
    """GIVEN once BoundedReorderer works."""
    r = BoundedReorderer(max_delay)
    for rec in records:
        yield from r.push(rec)
    yield from r.flush()
