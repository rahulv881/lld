"""Group 1: parse a single log line.

Line format (one entry per line):

    <ISO-8601 timestamp> <LEVEL> [<service>] <message>

    2026-12-01T10:00:00.123Z ERROR [payments] Charge failed req=9f3a2b1c latency_ms=812
    2026-12-01T15:30:00+05:30 WARNING [auth-api] Token near expiry user=u42

Rules
  * timestamp: ISO-8601 with `Z` or a `+HH:MM` / `-HH:MM` offset. Convert to UTC.
  * level: any key of LEVEL_ALIASES (WARNING -> WARN, CRITICAL -> FATAL). Unknown -> malformed.
  * service: anything inside the first [...]; may contain dashes / dots.
  * message: the rest of the line (may be empty, may contain [ ] or =).
  * fields: every `key=value` token in the message (value = up to the next whitespace).
  * strip a trailing "\n" or "\r\n".
  * malformed line -> return None. Never raise.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone

from .models import LEVEL_ALIASES, LogRecord

LINE_RE = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))"
    r"\s+(?P<level>[A-Za-z]+)"
    r"\s+\[(?P<service>[^\]]+)\]"
    r"(?:\s(?P<msg>.*))?$"
)
KV_RE = re.compile(r"(\w+)=(\S+)")


def parse_timestamp(text: str) -> datetime | None:
    try:
        ts = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if ts.tzinfo is None:
        return None
    return ts.astimezone(timezone.utc)


def parse_line(line: str, source: str = "", line_no: int = 0) -> LogRecord | None:
    line = line.rstrip("\r\n")
    m = LINE_RE.match(line)
    if m is None:
        return None
    level = LEVEL_ALIASES.get(m["level"].upper())
    if level is None:
        return None
    ts = parse_timestamp(m["ts"])
    if ts is None:
        return None
    msg = m["msg"] or ""
    return LogRecord(
        ts=ts,
        level=level,
        service=m["service"],
        message=msg,
        fields=dict(KV_RE.findall(msg)),
        source=source,
        line_no=line_no,
    )
