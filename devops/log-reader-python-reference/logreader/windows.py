"""Group 5: time windows.

ALL windows here are half-open on the left:  (t - window, t]
An event exactly `window` old is OUT.
  window = 60s, events at 10:00:00 and 10:01:00
  -> count at 10:01:00 is 1   (10:00:00 is exactly 60s old, so it left the window)
  -> count at 10:00:59 is 1
Before writing any `<` or `<=`, plug in these two timestamps and check.

SlidingWindowCounter(window)
  add(ts) -> int     record an event, return events in (ts - window, ts]
  count_at(now)      events in (now - window, now]; also evicts old ones
  Timestamps passed to add/count_at must be non-decreasing; raise ValueError otherwise.
  Memory: O(events inside one window).

max_in_window(timestamps, window) -> (count, end_ts)
  timestamps sorted. Largest number of events in any (t - window, t] where t is one of the
  event timestamps. end_ts = that t; earliest t wins ties. (0, None) for no events.
  O(n), two pointers or a deque.

BurstDetector(threshold, window)
  add(ts) -> bool    True exactly when this event makes the count in (ts - window, ts]
                     reach >= threshold while NOT already alerting. While alerting, return False.
                     Alerting stops (re-arms) on the first add() where the count is < threshold.
  alerts             list of ts at which an alert fired.
"""
from __future__ import annotations

from collections import deque
from datetime import datetime, timedelta
from typing import Iterable


class SlidingWindowCounter:
    def __init__(self, window: timedelta):
        self.window = window
        self._q: deque[datetime] = deque()
        self._last: datetime | None = None

    def _check_order(self, ts: datetime) -> None:
        if self._last is not None and ts < self._last:
            raise ValueError(f"timestamp went backwards: {ts} < {self._last}")
        self._last = ts

    def _evict(self, now: datetime) -> None:
        # keep (now - window, now]; an event at exactly now - window is out
        cutoff = now - self.window
        while self._q and self._q[0] <= cutoff:
            self._q.popleft()

    def add(self, ts: datetime) -> int:
        self._check_order(ts)
        self._q.append(ts)
        self._evict(ts)
        return len(self._q)

    def count_at(self, now: datetime) -> int:
        self._check_order(now)
        self._evict(now)
        return len(self._q)


def max_in_window(timestamps: Iterable[datetime], window: timedelta) -> tuple[int, datetime | None]:
    q: deque[datetime] = deque()
    best, best_end = 0, None
    for t in timestamps:
        q.append(t)
        while q[0] <= t - window:
            q.popleft()
        if len(q) > best:
            best, best_end = len(q), t
    return best, best_end


class BurstDetector:
    def __init__(self, threshold: int, window: timedelta):
        self.threshold = threshold
        self._counter = SlidingWindowCounter(window)
        self._alerting = False
        self.alerts: list[datetime] = []

    def add(self, ts: datetime) -> bool:
        n = self._counter.add(ts)
        if n < self.threshold:
            self._alerting = False
            return False
        if self._alerting:
            return False
        self._alerting = True
        self.alerts.append(ts)
        return True
