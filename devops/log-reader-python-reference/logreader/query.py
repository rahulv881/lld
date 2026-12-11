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
    def parse(self, line: str, source: str = "", line_no: int = 0) -> LogRecord | None: ...


class TextParser:
    def parse(self, line: str, source: str = "", line_no: int = 0) -> LogRecord | None:
        return parse_line(line, source, line_no)


class JsonLineParser:
    def parse(self, line: str, source: str = "", line_no: int = 0) -> LogRecord | None:
        try:
            obj = json.loads(line)
        except ValueError:
            return None
        if not isinstance(obj, dict):
            return None
        ts = parse_timestamp(obj.get("ts")) if isinstance(obj.get("ts"), str) else None
        level = LEVEL_ALIASES.get(str(obj.get("level", "")).upper())
        service = obj.get("service")
        if ts is None or level is None or not isinstance(service, str) or not service:
            return None
        rest = {k: str(v) for k, v in obj.items() if k not in ("ts", "level", "service", "msg")}
        return LogRecord(ts, level, service, str(obj.get("msg", "")), rest, (), source, line_no)


class ParserRegistry:
    def __init__(self, default: Parser):
        self.default = default
        self._by_suffix: dict[str, Parser] = {}

    def register(self, suffix: str, parser: Parser) -> "ParserRegistry":
        self._by_suffix[suffix] = parser
        return self

    def for_path(self, path: str | os.PathLike) -> Parser:
        name = os.path.basename(os.fspath(path))
        matches = [s for s in self._by_suffix if name.endswith(s)]
        if not matches:
            return self.default
        return self._by_suffix[max(matches, key=len)]


def default_registry() -> ParserRegistry:
    j = JsonLineParser()
    return ParserRegistry(TextParser()).register(".jsonl", j).register(".jsonl.gz", j)


Predicate = Callable[[LogRecord], bool]


class LogQuery:
    def __init__(self, source: Iterable[LogRecord], preds: tuple[Predicate, ...] = (), limit: int | None = None):
        self._source = source
        self._preds = preds
        self._limit = limit

    def where(self, pred: Predicate) -> "LogQuery":
        return LogQuery(self._source, self._preds + (pred,), self._limit)

    def level_at_least(self, level: Level) -> "LogQuery":
        return self.where(lambda r: r.level >= level)

    def service(self, *names: str) -> "LogQuery":
        allowed = frozenset(names)
        return self.where(lambda r: r.service in allowed)

    def contains(self, text: str) -> "LogQuery":
        needle = text.lower()
        return self.where(lambda r: needle in r.message.lower())

    def between(self, start: datetime, end: datetime) -> "LogQuery":
        return self.where(lambda r: start <= r.ts < end)

    def limit(self, n: int) -> "LogQuery":
        return LogQuery(self._source, self._preds, n)

    def __iter__(self) -> Iterator[LogRecord]:
        it = (r for r in self._source if all(p(r) for p in self._preds))
        return itertools.islice(it, self._limit) if self._limit is not None else it

    def count(self) -> int:
        return sum(1 for _ in self)

    def stats(self) -> LogStats:
        return LogStats().add_all(self)
