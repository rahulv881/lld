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
        # TODO Group 5

    def add(self, ts: datetime) -> int:
        # TODO Group 5. Before you write the eviction comparison, fill this in:
        #   window 60s, queue [10:00:00], add(10:01:00): cutoff = ____, evict 10:00:00? ____
        raise NotImplementedError("Group 5")

    def count_at(self, now: datetime) -> int:
        raise NotImplementedError("Group 5")


def max_in_window(timestamps: Iterable[datetime], window: timedelta) -> tuple[int, datetime | None]:
    # TODO Group 5
    raise NotImplementedError("Group 5")


class BurstDetector:
    def __init__(self, threshold: int, window: timedelta):
        self.threshold = threshold
        self.alerts: list[datetime] = []
        # TODO Group 5. Reuse SlidingWindowCounter.

    def add(self, ts: datetime) -> bool:
        raise NotImplementedError("Group 5")
