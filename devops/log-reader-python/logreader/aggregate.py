"""Group 4: single-pass aggregation.

LogStats is fed one record at a time with add(). It must never store the records themselves.

  total, by_level (Counter[Level]), by_service (Counter[str])
  first_ts / last_ts         earliest and latest ts seen (input may be unsorted)
  top_errors(k)              k most frequent NORMALIZED messages among level >= ERROR.
                             Sort by count desc, then message asc. Returns [(message, count)].
  errors_per_minute          Counter keyed by the ts truncated to the minute (level >= ERROR)
  busiest_minute()           (minute, count) with most errors; earliest minute wins ties; None if no errors
  latency_percentile(service, p)
                             p-th percentile of fields["latency_ms"] (int) for that service,
                             nearest-rank method: sort values, take index ceil(p/100 * n) - 1.
                             None if the service has no latency values. Ignore non-integer values.
  merge(other)               return a NEW LogStats equal to feeding both inputs into one object
                             (needed for map-reduce in Group 7). Do not mutate self or other.

normalize_message(msg) groups similar errors together:
  1. hex ids of 8+ chars (e.g. 9f3a2b1c, deadbeef01)          -> <ID>
  2. then any remaining run of digits                          -> <N>
  "Charge failed req=9f3a2b1c amount=120" -> "Charge failed req=<ID> amount=<N>"
"""

from __future__ import annotations

import heapq
import math
import re
from collections import Counter, defaultdict
from datetime import datetime
from typing import Iterable

from .models import Level, LogRecord


def normalize_message(msg: str) -> str:
    # TODO Group 4. Order matters: why must the hex-id rule run before the digits rule?
    raise NotImplementedError("Group 4")


def minute_of(ts: datetime) -> datetime:
    # TODO Group 4
    raise NotImplementedError("Group 4")


class LogStats:
    def __init__(self) -> None:
        # TODO Group 4: the tests read these attribute names directly.
        self.total = 0
        self.by_level: Counter[Level] = Counter()
        self.by_service: Counter[str] = Counter()
        self.error_messages: Counter[str] = Counter()
        self.errors_per_minute: Counter[datetime] = Counter()
        self.latencies: defaultdict[str, list[int]] = defaultdict(list)
        self.first_ts: datetime | None = None
        self.last_ts: datetime | None = None

    def add(self, rec: LogRecord) -> None:
        raise NotImplementedError("Group 4")

    def add_all(self, records: Iterable[LogRecord]) -> "LogStats":
        """Feed every record, return self (so you can write LogStats().add_all(...))."""
        raise NotImplementedError("Group 4")

    def top_errors(self, k: int) -> list[tuple[str, int]]:
        # TODO Group 4. Say the complexity out loud: sorting all m messages vs a heap of size k.
        raise NotImplementedError("Group 4")

    def busiest_minute(self) -> tuple[datetime, int] | None:
        raise NotImplementedError("Group 4")

    def latency_percentile(self, service: str, p: float) -> int | None:
        # TODO Group 4. Check by hand: 10 values, p=95 -> ceil(9.5) - 1 = index 9.
        raise NotImplementedError("Group 4")

    def merge(self, other: "LogStats") -> "LogStats":
        raise NotImplementedError("Group 4")
