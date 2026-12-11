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
    """GIVEN."""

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
    # TODO Group 2
    raise NotImplementedError("Group 2")


def open_text(path: str | os.PathLike) -> TextIO:
    # TODO Group 2
    raise NotImplementedError("Group 2")


def iter_lines(path: str | os.PathLike) -> Iterator[tuple[int, str]]:
    """Yield (1-based line number, line) lazily. Must be a generator."""
    # TODO Group 2
    raise NotImplementedError("Group 2")


def read_records(
    path: str | os.PathLike,
    stats: ReadStats | None = None,
    parse: ParseFn = parse_line,
) -> Iterator[LogRecord]:
    # TODO Group 2. Hint: keep a `pending` record; you only know it is complete when you see the
    # NEXT record (or the end of the file). LogRecord is frozen: use dataclasses.replace.
    # Count stats.files once per call, stats.lines per line, stats.records per yielded record.
    raise NotImplementedError("Group 2")


def read_many(
    paths: Iterable[str | os.PathLike],
    stats: ReadStats | None = None,
    parse: ParseFn = parse_line,
) -> Iterator[LogRecord]:
    # TODO Group 2
    raise NotImplementedError("Group 2")
