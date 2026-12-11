"""Group 8: extensibility. New formats and new filters without editing existing code.

Parser (Strategy). Anything with .parse(line, source, line_no) -> LogRecord | None
  TextParser       wraps parse_line from Group 1
  JsonLineParser   one JSON object per line:
                     {"ts": "...", "level": "ERROR", "service": "x", "msg": "...", ...other keys}
                   other keys go into `fields` as strings. Missing/invalid ts, level, service,
                   or invalid JSON -> None (never raise). "msg" may be missing -> "".

ParserRegistry
  register(suffix, parser)   e.g. ".jsonl"
  for_path(path)             parser for the longest registered suffix that the file NAME ends with
                             ("app.jsonl.gz" matches ".jsonl.gz" before ".gz"); else the default.
  default_registry()         ".jsonl" and ".jsonl.gz" -> JsonLineParser, default TextParser

LogQuery (fluent builder over any iterable of records; lazy, nothing runs until you iterate)
  .level_at_least(level)  .service(*names)  .contains(text)   (case-insensitive, message only)
  .between(start, end)    start <= ts < end   (half-open!)
  .where(predicate)       custom filter
  .limit(n)
  iter(q) / q.count() / q.stats() (LogStats of the matching records)
  Each method returns a NEW LogQuery; the original is unchanged.
"""

from __future__ import annotations

import itertools
import json
import os
from datetime import datetime
from typing import Callable, Iterable, Iterator, Protocol

from .aggregate import LogStats
from .models import LEVEL_ALIASES, Level, LogRecord
from .parser import parse_line, parse_timestamp


class Parser(Protocol):
    """GIVEN."""

    def parse(self, line: str, source: str = "", line_no: int = 0) -> LogRecord | None: ...


class TextParser:
    def parse(self, line: str, source: str = "", line_no: int = 0) -> LogRecord | None:
        # TODO Group 8
        raise NotImplementedError("Group 8")


class JsonLineParser:
    def parse(self, line: str, source: str = "", line_no: int = 0) -> LogRecord | None:
        # TODO Group 8
        raise NotImplementedError("Group 8")


class ParserRegistry:
    def __init__(self, default: Parser):
        self.default = default
        # TODO Group 8

    def register(self, suffix: str, parser: Parser) -> "ParserRegistry":
        """Return self so calls can be chained."""
        raise NotImplementedError("Group 8")

    def for_path(self, path: str | os.PathLike) -> Parser:
        raise NotImplementedError("Group 8")


def default_registry() -> ParserRegistry:
    # TODO Group 8
    raise NotImplementedError("Group 8")


Predicate = Callable[[LogRecord], bool]


class LogQuery:
    def __init__(self, source: Iterable[LogRecord]):
        # TODO Group 8. You will probably want more constructor parameters.
        self._source = source

    def where(self, pred: Predicate) -> "LogQuery":
        raise NotImplementedError("Group 8")

    def level_at_least(self, level: Level) -> "LogQuery":
        raise NotImplementedError("Group 8")

    def service(self, *names: str) -> "LogQuery":
        raise NotImplementedError("Group 8")

    def contains(self, text: str) -> "LogQuery":
        raise NotImplementedError("Group 8")

    def between(self, start: datetime, end: datetime) -> "LogQuery":
        raise NotImplementedError("Group 8")

    def limit(self, n: int) -> "LogQuery":
        raise NotImplementedError("Group 8")

    def __iter__(self) -> Iterator[LogRecord]:
        raise NotImplementedError("Group 8")

    def count(self) -> int:
        raise NotImplementedError("Group 8")

    def stats(self) -> LogStats:
        raise NotImplementedError("Group 8")
