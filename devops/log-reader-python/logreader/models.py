"""GIVEN. Core value types. You do not need to change this file."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import IntEnum


class Level(IntEnum):
    """Ordered so you can write `rec.level >= Level.WARN`."""

    DEBUG = 10
    INFO = 20
    WARN = 30
    ERROR = 40
    FATAL = 50


# Some services write WARNING / CRITICAL instead of WARN / FATAL.
LEVEL_ALIASES: dict[str, Level] = {
    "DEBUG": Level.DEBUG,
    "INFO": Level.INFO,
    "WARN": Level.WARN,
    "WARNING": Level.WARN,
    "ERROR": Level.ERROR,
    "FATAL": Level.FATAL,
    "CRITICAL": Level.FATAL,
}


@dataclass(frozen=True)
class LogRecord:
    """One parsed log entry.

    ts       timezone-aware datetime, always in UTC
    fields   key=value pairs found in the message, e.g. {"req": "9f3a2b1c", "latency_ms": "120"}
    extra    continuation lines (stack trace) that belong to this entry
    source   file the record came from
    line_no  1-based line number of the first line of the record in `source`
    """

    ts: datetime
    level: Level
    service: str
    message: str
    fields: dict[str, str] = field(default_factory=dict, compare=False, hash=False)
    extra: tuple[str, ...] = ()
    source: str = ""
    line_no: int = 0
