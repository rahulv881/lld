"""Group 7: map-reduce over files and over chunks of one file. Run: pytest tests/test_g7_parallel.py"""
import pickle

import pytest

from logreader.aggregate import LogStats
from logreader.parallel import (
    aggregate_file_parallel,
    aggregate_parallel,
    chunk_offsets,
    read_chunk,
    stats_for_file,
)
from logreader.reader import read_many

from conftest import line


def same(a: LogStats, b: LogStats):
    assert a.total == b.total
    assert a.by_level == b.by_level
    assert a.by_service == b.by_service
    assert a.top_errors(10) == b.top_errors(10)
    assert a.errors_per_minute == b.errors_per_minute
    assert (a.first_ts, a.last_ts) == (b.first_ts, b.last_ts)
    for svc in ("payments", "web"):
        assert a.latency_percentile(svc, 95) == b.latency_percentile(svc, 95)


@pytest.fixture
def text_logs(logs_dir):
    return sorted(logs_dir.glob("*.log*"))


def test_stats_for_file_is_picklable(text_logs):
    pickle.dumps(stats_for_file)
    pickle.dumps(stats_for_file(text_logs[0]))


@pytest.mark.parametrize("use_processes", [False, True])
def test_parallel_equals_sequential(text_logs, use_processes):
    seq = LogStats().add_all(read_many(text_logs))
    par = aggregate_parallel(text_logs, max_workers=3, use_processes=use_processes)
    same(par, seq)


def test_parallel_empty():
    assert aggregate_parallel([], use_processes=False).total == 0


# ---- chunking one big file --------------------------------------------------------------

@pytest.fixture
def big(tmp_path):
    p = tmp_path / "big.log"
    lines = [line(i, "ERROR" if i % 7 == 0 else "INFO", message=f"msg {'x' * (i % 13)}") for i in range(500)]
    p.write_text("".join(lines))
    return p, [ln.rstrip("\n") for ln in lines]


@pytest.mark.parametrize("n", [1, 2, 3, 7, 50])
def test_chunks_cover_file_on_line_boundaries(big, n):
    p, lines = big
    chunks = chunk_offsets(p, n)
    assert 1 <= len(chunks) <= n
    assert chunks[0][0] == 0 and chunks[-1][1] == p.stat().st_size
    for (s1, e1), (s2, e2) in zip(chunks, chunks[1:]):
        assert e1 == s2, "no gaps, no overlap"
    data = p.read_bytes()
    for s, _ in chunks[1:]:
        assert data[s - 1:s] == b"\n", "each chunk must start right after a newline"
    got = [ln for s, e in chunks for ln in read_chunk(p, s, e)]
    assert got == lines


def test_boundary_landing_exactly_on_line_start(tmp_path):
    p = tmp_path / "even.log"
    p.write_bytes(b"aaa\nbbb\n")  # size 8, n=2 -> target 4, which is already a line start
    assert chunk_offsets(p, 2) == [(0, 4), (4, 8)]
    assert list(read_chunk(p, 4, 8)) == ["bbb"]


def test_one_huge_line_swallows_chunks(tmp_path):
    p = tmp_path / "huge.log"
    p.write_bytes(b"x" * 1000 + b"\nshort\n")
    chunks = chunk_offsets(p, 4)
    assert chunks == [(0, 1001), (1001, 1007)]


def test_empty_file(tmp_path):
    p = tmp_path / "empty.log"
    p.write_bytes(b"")
    assert chunk_offsets(p, 4) == []


def test_no_trailing_newline(tmp_path):
    p = tmp_path / "a.log"
    p.write_bytes(b"one\ntwo\nthree")
    assert [ln for s, e in chunk_offsets(p, 3) for ln in read_chunk(p, s, e)] == ["one", "two", "three"]


@pytest.mark.parametrize("use_processes", [False, True])
def test_aggregate_file_parallel(big, use_processes):
    p, _ = big
    same(aggregate_file_parallel(p, 4, max_workers=2, use_processes=use_processes), stats_for_file(p))
