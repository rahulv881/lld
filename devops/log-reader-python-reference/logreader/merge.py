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
    iters = [iter(s) for s in streams]
    heap: list[tuple[datetime, int, LogRecord]] = []
    for i, it in enumerate(iters):
        first = next(it, None)
        if first is not None:
            heap.append((first.ts, i, first))
    heapq.heapify(heap)
    while heap:
        _, i, rec = heap[0]
        yield rec
        nxt = next(iters[i], None)
        if nxt is None:
            heapq.heappop(heap)
        else:
            # (ts, stream index) is unique among heap entries, so LogRecords are never compared.
            heapq.heapreplace(heap, (nxt.ts, i, nxt))


def merge_files(paths: Iterable[str | os.PathLike], stats: ReadStats | None = None) -> Iterator[LogRecord]:
    stats = stats if stats is not None else ReadStats()
    return merge_sorted(read_records(p, stats) for p in paths)


class BoundedReorderer:
    # Example: max_delay = 2s
    #   push 10:00:05 -> watermark 10:00:03 -> nothing <= 03 buffered -> emit []
    #   push 10:00:03 -> watermark still 10:00:03 -> 03 <= 03 -> emit [03]
    #   push 10:00:02 -> 02 < last emitted 03 -> LATE, dropped
    def __init__(self, max_delay: timedelta):
        self.max_delay = max_delay
        self._heap: list[tuple[datetime, int, LogRecord]] = []
        self._counter = itertools.count()
        self._max_seen: datetime | None = None
        self._last_emitted: datetime | None = None
        self.late_dropped = 0

    def push(self, rec: LogRecord) -> list[LogRecord]:
        if self._last_emitted is not None and rec.ts < self._last_emitted:
            self.late_dropped += 1
            return []
        heapq.heappush(self._heap, (rec.ts, next(self._counter), rec))
        if self._max_seen is None or rec.ts > self._max_seen:
            self._max_seen = rec.ts
        watermark = self._max_seen - self.max_delay
        out: list[LogRecord] = []
        while self._heap and self._heap[0][0] <= watermark:
            out.append(heapq.heappop(self._heap)[2])
        if out:
            self._last_emitted = out[-1].ts
        return out

    def flush(self) -> list[LogRecord]:
        out = [heapq.heappop(self._heap)[2] for _ in range(len(self._heap))]
        if out:
            self._last_emitted = out[-1].ts
        return out


def reorder(records: Iterable[LogRecord], max_delay: timedelta) -> Iterator[LogRecord]:
    r = BoundedReorderer(max_delay)
    for rec in records:
        yield from r.push(rec)
    yield from r.flush()
