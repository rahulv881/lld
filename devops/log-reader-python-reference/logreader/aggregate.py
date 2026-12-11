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

HEX_ID_RE = re.compile(r"\b[0-9a-fA-F]{8,}\b")
DIGITS_RE = re.compile(r"\d+")


def normalize_message(msg: str) -> str:
    return DIGITS_RE.sub("<N>", HEX_ID_RE.sub("<ID>", msg))


def minute_of(ts: datetime) -> datetime:
    return ts.replace(second=0, microsecond=0)


class LogStats:
    def __init__(self) -> None:
        self.total = 0
        self.by_level: Counter[Level] = Counter()
        self.by_service: Counter[str] = Counter()
        self.error_messages: Counter[str] = Counter()
        self.errors_per_minute: Counter[datetime] = Counter()
        self.latencies: defaultdict[str, list[int]] = defaultdict(list)
        self.first_ts: datetime | None = None
        self.last_ts: datetime | None = None

    def add(self, rec: LogRecord) -> None:
        self.total += 1
        self.by_level[rec.level] += 1
        self.by_service[rec.service] += 1
        if self.first_ts is None or rec.ts < self.first_ts:
            self.first_ts = rec.ts
        if self.last_ts is None or rec.ts > self.last_ts:
            self.last_ts = rec.ts
        if rec.level >= Level.ERROR:
            self.error_messages[normalize_message(rec.message)] += 1
            self.errors_per_minute[minute_of(rec.ts)] += 1
        lat = rec.fields.get("latency_ms")
        if lat is not None and lat.isdigit():
            self.latencies[rec.service].append(int(lat))

    def add_all(self, records: Iterable[LogRecord]) -> "LogStats":
        for r in records:
            self.add(r)
        return self

    def top_errors(self, k: int) -> list[tuple[str, int]]:
        # O(m log k) instead of sorting all m distinct messages
        return heapq.nsmallest(k, self.error_messages.items(), key=lambda kv: (-kv[1], kv[0]))

    def busiest_minute(self) -> tuple[datetime, int] | None:
        if not self.errors_per_minute:
            return None
        return min(self.errors_per_minute.items(), key=lambda kv: (-kv[1], kv[0]))

    def latency_percentile(self, service: str, p: float) -> int | None:
        vals = self.latencies.get(service)
        if not vals:
            return None
        s = sorted(vals)
        idx = max(0, math.ceil(p / 100 * len(s)) - 1)
        return s[idx]

    def merge(self, other: "LogStats") -> "LogStats":
        out = LogStats()
        out.total = self.total + other.total
        out.by_level = self.by_level + other.by_level
        out.by_service = self.by_service + other.by_service
        out.error_messages = self.error_messages + other.error_messages
        out.errors_per_minute = self.errors_per_minute + other.errors_per_minute
        for src in (self, other):
            for svc, vals in src.latencies.items():
                out.latencies[svc].extend(vals)
        firsts = [t for t in (self.first_ts, other.first_ts) if t is not None]
        lasts = [t for t in (self.last_ts, other.last_ts) if t is not None]
        out.first_ts = min(firsts) if firsts else None
        out.last_ts = max(lasts) if lasts else None
        return out
