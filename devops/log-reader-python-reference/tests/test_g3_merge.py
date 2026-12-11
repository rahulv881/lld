"""Group 3: k-way merge and bounded reordering. Run: pytest tests/test_g3_merge.py"""
import heapq
import inspect
from datetime import timedelta

from logreader.merge import BoundedReorderer, merge_files, merge_sorted, reorder

from conftest import line, rec


def secs(records):
    return [round((r.ts - rec(0).ts).total_seconds(), 3) for r in records]


def test_merges_three_sorted_streams():
    a = [rec(1), rec(4), rec(7)]
    b = [rec(2), rec(5)]
    c = [rec(3), rec(6), rec(8), rec(9)]
    assert secs(merge_sorted([a, b, c])) == [1, 2, 3, 4, 5, 6, 7, 8, 9]


def test_empty_streams():
    assert list(merge_sorted([])) == []
    assert secs(merge_sorted([[], [rec(1)], []])) == [1]


def test_ties_lower_stream_first_and_stable_within_stream():
    a = [rec(1, message="a1"), rec(1, message="a2")]
    b = [rec(1, message="b1")]
    c = [rec(0, message="c0"), rec(1, message="c1")]
    assert [r.message for r in merge_sorted([a, b, c])] == ["c0", "a1", "a2", "b1", "c1"]


def test_never_compares_records():
    # equal timestamps must be broken by stream index, not by comparing LogRecord objects
    a = [rec(1, message="x")]
    b = [rec(1, message="y")]
    assert len(list(merge_sorted([a, b]))) == 2


class Counting:
    def __init__(self, items):
        self.items, self.pulled = items, 0

    def __iter__(self):
        for x in self.items:
            self.pulled += 1
            yield x


def test_is_lazy():
    streams = [Counting([rec(i * 3 + k) for i in range(1000)]) for k in range(3)]
    out = merge_sorted(streams)
    assert inspect.isgenerator(out)
    first = [next(out) for _ in range(5)]
    assert secs(first) == [0, 1, 2, 3, 4]
    assert sum(s.pulled for s in streams) <= 5 + 3, "pull at most one record ahead per stream"


def test_does_not_use_heapq_merge_or_sorted(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("write the heap loop yourself")

    monkeypatch.setattr(heapq, "merge", boom)
    monkeypatch.setattr("builtins.sorted", boom)
    assert secs(merge_sorted([[rec(2)], [rec(1)]])) == [1, 2]


def test_merge_files(tmp_path):
    a, b = tmp_path / "a.log", tmp_path / "b.log"
    a.write_text(line(0, message="a0") + line(5, message="a5"))
    b.write_text(line(1, message="b1") + line(5, message="b5") + line(9, message="b9"))
    assert [r.message for r in merge_files([a, b])] == ["a0", "b1", "a5", "b5", "b9"]


def test_merge_sample_logs_is_sorted(logs_dir):
    paths = sorted(logs_dir.glob("*.log*"))
    ts = [r.ts for r in merge_files(paths)]
    assert len(ts) == 1201
    assert all(x <= y for x, y in zip(ts, ts[1:]))


# ---- BoundedReorderer -------------------------------------------------------------------

def test_reorderer_emits_only_up_to_watermark():
    r = BoundedReorderer(timedelta(seconds=2))
    assert r.push(rec(5)) == []           # watermark 3, nothing <= 3 buffered
    assert secs(r.push(rec(3))) == [3]    # 3 <= watermark 3  -> emitted (boundary is inclusive)
    assert r.push(rec(4)) == []           # watermark still 3
    assert secs(r.push(rec(7))) == [4, 5]  # watermark 5
    assert secs(r.flush()) == [7]
    assert r.late_dropped == 0


def test_reorderer_drops_late_but_not_equal():
    r = BoundedReorderer(timedelta(seconds=2))
    r.push(rec(5))
    assert secs(r.push(rec(3))) == [3]
    assert secs(r.push(rec(3, message="same ts"))) == [3]  # equal to last emitted -> not late
    assert r.push(rec(2)) == []                           # earlier than last emitted -> late
    assert r.late_dropped == 1


def test_reorderer_ties_keep_arrival_order():
    out = list(reorder([rec(1, message="a"), rec(1, message="b"), rec(0, message="c")], timedelta(seconds=5)))
    assert [r.message for r in out] == ["c", "a", "b"]


def test_reorder_fixes_bounded_disorder():
    shuffled = [rec(s) for s in [1, 0, 3, 2, 5, 4, 6, 9, 7, 8]]
    assert secs(reorder(shuffled, timedelta(seconds=2))) == list(range(10))
