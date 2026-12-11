"""Group 5: sliding windows. Run: pytest tests/test_g5_windows.py

Every window is (t - window, t]. An event exactly `window` old is OUT.
"""
from datetime import timedelta

import pytest

from logreader.windows import BurstDetector, SlidingWindowCounter, max_in_window

from conftest import at

MIN = timedelta(seconds=60)


def test_counter_boundary_exactly_one_window_old_is_out():
    c = SlidingWindowCounter(MIN)
    assert c.add(at(0)) == 1
    assert c.add(at(59.999)) == 2
    assert c.add(at(60)) == 2        # at(0) is exactly 60s old -> out
    assert c.count_at(at(119.999)) == 1  # only at(60) left
    assert c.count_at(at(120)) == 0


def test_counter_same_timestamp_many_times():
    c = SlidingWindowCounter(MIN)
    for i in range(1, 6):
        assert c.add(at(10)) == i


def test_counter_rejects_time_going_backwards():
    c = SlidingWindowCounter(MIN)
    c.add(at(10))
    with pytest.raises(ValueError):
        c.add(at(9))
    with pytest.raises(ValueError):
        c.count_at(at(5))


def test_counter_memory_is_bounded_by_window():
    c = SlidingWindowCounter(timedelta(seconds=10))
    for s in range(10_000):
        c.add(at(s))
    assert c.count_at(at(9_999)) == 10


def test_max_in_window():
    ts = [at(s) for s in [0, 10, 20, 61, 62, 63, 64, 200]]
    # window ending at 64 holds 10, 20, 61, 62, 63, 64 (0 is 64s old -> out)
    assert max_in_window(ts, MIN) == (6, at(64))
    assert max_in_window([], MIN) == (0, None)


def test_max_in_window_tie_earliest_end():
    ts = [at(s) for s in [0, 1, 100, 101]]
    assert max_in_window(ts, MIN) == (2, at(1))


def test_max_in_window_boundary():
    ts = [at(0), at(60), at(120)]
    assert max_in_window(ts, MIN) == (1, at(0)), "each pair is exactly 60s apart -> never together"


def test_burst_detector_fires_once_then_rearms():
    d = BurstDetector(threshold=3, window=MIN)
    fired = [d.add(at(s)) for s in [0, 10, 20, 30, 40]]
    assert fired == [False, False, True, False, False]  # stays in alert while count >= 3
    assert d.add(at(200)) is False                       # count 1 -> re-armed
    fired = [d.add(at(s)) for s in [201, 202]]
    assert fired == [False, True]
    assert d.alerts == [at(20), at(202)]


def test_burst_detector_boundary():
    d = BurstDetector(threshold=2, window=MIN)
    assert d.add(at(0)) is False
    assert d.add(at(60)) is False, "at(0) is exactly 60s old, so the window holds only 1 event"
    assert d.add(at(119.5)) is True
