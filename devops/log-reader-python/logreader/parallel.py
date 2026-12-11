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
    # TODO Group 7
    raise NotImplementedError("Group 7")


def aggregate_parallel(
    paths: Iterable[str | os.PathLike], max_workers: int | None = None, use_processes: bool = True
) -> LogStats:
    # TODO Group 7. Before coding: which executor would you pick for gzip files on a 16-core box,
    # and why? Write the answer here.
    raise NotImplementedError("Group 7")


def chunk_offsets(path: str | os.PathLike, n_chunks: int) -> list[tuple[int, int]]:
    # TODO Group 7. Open in BINARY mode (text-mode tell/seek positions are not byte offsets).
    # Edge case to check by hand: file b"aaa\nbbb\n", n=2 -> target 4 is already a line start.
    raise NotImplementedError("Group 7")


def read_chunk(path: str | os.PathLike, start: int, end: int) -> Iterator[str]:
    # TODO Group 7
    raise NotImplementedError("Group 7")


def stats_for_chunk(path: str | os.PathLike, start: int, end: int) -> LogStats:
    # TODO Group 7
    raise NotImplementedError("Group 7")


def aggregate_file_parallel(
    path: str | os.PathLike, n_chunks: int, max_workers: int | None = None, use_processes: bool = True
) -> LogStats:
    # TODO Group 7. Careful: lambdas cannot be pickled for ProcessPoolExecutor.
    raise NotImplementedError("Group 7")
