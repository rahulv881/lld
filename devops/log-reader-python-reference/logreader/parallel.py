"""Group 7: many files / huge files, in parallel.

stats_for_file(path) -> LogStats
  Read one file (any format read_records supports) and aggregate it. Must be a TOP-LEVEL function
  so ProcessPoolExecutor can pickle it.

aggregate_parallel(paths, max_workers=None, use_processes=True) -> LogStats
  Map: one task per file. Reduce: LogStats.merge. Result must equal a sequential run.
  use_processes=True  -> ProcessPoolExecutor (CPU-bound parsing, sidesteps the GIL)
  use_processes=False -> ThreadPoolExecutor
  Empty paths -> empty LogStats.

chunk_offsets(path, n_chunks) -> list[(start, end)]
  Split ONE plain (not gz) file into at most n_chunks byte ranges [start, end) that:
    * cover the whole file, no gaps, no overlap, in order
    * every boundary is at the start of a line (right after a "\n"), so no line is split
    * skip empty ranges (a single huge line can swallow several chunks)
  Approach: aim at size*i/n, seek there, read to the end of that line, use that position.

read_chunk(path, start, end) -> Iterator[str]
  The lines (decoded, without "\n") that START inside [start, end).

stats_for_chunk(path, start, end) / aggregate_file_parallel(path, n_chunks, ...)
  Same map-reduce, but over chunks of one big file. (Stack-trace continuation lines that land at the
  start of a chunk are ignored here; a known trade-off to discuss.)
"""
from __future__ import annotations

import os
from concurrent.futures import Executor, ProcessPoolExecutor, ThreadPoolExecutor
from functools import reduce
from typing import Iterable, Iterator

from .aggregate import LogStats
from .parser import parse_line
from .reader import read_records


def stats_for_file(path: str | os.PathLike) -> LogStats:
    return LogStats().add_all(read_records(path))


def _executor(max_workers: int | None, use_processes: bool) -> Executor:
    return (ProcessPoolExecutor if use_processes else ThreadPoolExecutor)(max_workers=max_workers)


def aggregate_parallel(
    paths: Iterable[str | os.PathLike], max_workers: int | None = None, use_processes: bool = True
) -> LogStats:
    paths = [os.fspath(p) for p in paths]
    if not paths:
        return LogStats()
    with _executor(max_workers, use_processes) as ex:
        return reduce(LogStats.merge, ex.map(stats_for_file, paths), LogStats())


def chunk_offsets(path: str | os.PathLike, n_chunks: int) -> list[tuple[int, int]]:
    size = os.path.getsize(path)
    if size == 0:
        return []
    bounds = [0]
    with open(path, "rb") as f:
        for i in range(1, n_chunks):
            target = size * i // n_chunks
            if target <= bounds[-1]:
                continue
            f.seek(target - 1)  # if byte target-1 is "\n", target is already a line start
            f.readline()
            pos = f.tell()
            if bounds[-1] < pos < size:
                bounds.append(pos)
    bounds.append(size)
    return list(zip(bounds, bounds[1:]))


def read_chunk(path: str | os.PathLike, start: int, end: int) -> Iterator[str]:
    with open(path, "rb") as f:
        f.seek(start)
        while f.tell() < end:
            line = f.readline()
            if not line:
                break
            yield line.rstrip(b"\r\n").decode("utf-8", errors="replace")


def stats_for_chunk(path: str | os.PathLike, start: int, end: int) -> LogStats:
    st = LogStats()
    for line in read_chunk(path, start, end):
        rec = parse_line(line, os.fspath(path))
        if rec is not None:
            st.add(rec)
    return st


def _stats_for_chunk_args(args: tuple[str, int, int]) -> LogStats:
    return stats_for_chunk(*args)


def aggregate_file_parallel(
    path: str | os.PathLike, n_chunks: int, max_workers: int | None = None, use_processes: bool = True
) -> LogStats:
    jobs = [(os.fspath(path), s, e) for s, e in chunk_offsets(path, n_chunks)]
    with _executor(max_workers, use_processes) as ex:
        return reduce(LogStats.merge, ex.map(_stats_for_chunk_args, jobs), LogStats())
