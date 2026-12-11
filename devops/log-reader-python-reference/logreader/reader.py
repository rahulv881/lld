"""Group 2: read many files, lazily.

Requirements
  * expand_paths: accept files, glob patterns ("logs/*.log*", "logs/**/*.log") and directories
    (a directory means every file directly inside it). Return unique Paths, sorted.
  * open_text / iter_lines: `.gz` files are read transparently. Invalid UTF-8 bytes must not
    crash the reader (replace them). Never load a whole file into memory.
  * read_records: generator of LogRecord for ONE file.
      - a line starting with a space or tab is a continuation (stack trace) of the previous
        record: append it (without the newline) to that record's `extra`.
      - blank lines are ignored (not malformed).
      - anything else that does not parse is malformed: count it, keep going.
      - a continuation line before any record is malformed.
  * read_many: records of all files, file after file (NOT merged by time; that is Group 3).
  * ReadStats is shared across files and updated as you go.
"""
from __future__ import annotations

import glob
import gzip
import os
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Callable, Iterable, Iterator, TextIO

from .models import LogRecord
from .parser import parse_line

ParseFn = Callable[[str, str, int], "LogRecord | None"]


@dataclass
class ReadStats:
    files: int = 0
    lines: int = 0
    records: int = 0
    malformed: int = 0
    continuation: int = 0
    # first few (source, line_no) of malformed lines, for debugging
    malformed_samples: list[tuple[str, int]] = field(default_factory=list)
    MAX_SAMPLES = 5

    def note_malformed(self, source: str, line_no: int) -> None:
        self.malformed += 1
        if len(self.malformed_samples) < self.MAX_SAMPLES:
            self.malformed_samples.append((source, line_no))


def expand_paths(patterns: Iterable[str | os.PathLike]) -> list[Path]:
    out: set[Path] = set()
    for pat in patterns:
        p = Path(pat)
        if p.is_dir():
            out.update(c for c in p.iterdir() if c.is_file())
        elif p.is_file():
            out.add(p)
        else:
            out.update(Path(m) for m in glob.glob(str(pat), recursive=True) if Path(m).is_file())
    return sorted(out)


def open_text(path: str | os.PathLike) -> TextIO:
    if str(path).endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return open(path, "r", encoding="utf-8", errors="replace")


def iter_lines(path: str | os.PathLike) -> Iterator[tuple[int, str]]:
    """Yield (1-based line number, line) lazily."""
    with open_text(path) as f:
        for no, line in enumerate(f, start=1):
            yield no, line


def read_records(
    path: str | os.PathLike,
    stats: ReadStats | None = None,
    parse: ParseFn = parse_line,
) -> Iterator[LogRecord]:
    stats = stats if stats is not None else ReadStats()
    stats.files += 1
    source = str(path)
    pending: LogRecord | None = None
    for no, line in iter_lines(path):
        stats.lines += 1
        rec = parse(line, source, no)
        if rec is not None:
            if pending is not None:
                stats.records += 1
                yield pending
            pending = rec
        elif not line.strip():
            continue
        elif line[0] in " \t" and pending is not None:
            stats.continuation += 1
            pending = replace(pending, extra=pending.extra + (line.rstrip("\r\n"),))
        else:
            stats.note_malformed(source, no)
    if pending is not None:
        stats.records += 1
        yield pending


def read_many(
    paths: Iterable[str | os.PathLike],
    stats: ReadStats | None = None,
    parse: ParseFn = parse_line,
) -> Iterator[LogRecord]:
    stats = stats if stats is not None else ReadStats()
    for p in paths:
        yield from read_records(p, stats, parse)
