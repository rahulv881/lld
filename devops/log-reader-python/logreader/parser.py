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

# TODO Group 1: write the regex. Use named groups. Hint: re.compile(r"^(?P<ts>...)...$")
LINE_RE = re.compile(r"")
KV_RE = None


def parse_timestamp(text: str) -> datetime | None:
    """ISO-8601 text -> aware UTC datetime, or None if invalid / has no timezone."""
    # TODO Group 1. Hint: datetime.fromisoformat, then .astimezone(timezone.utc)
    TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})")
    if not TS_RE.fullmatch(text):
        return None
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:   # shape OK but impossible values, e.g. month 13
        return None
    return dt.astimezone(timezone.utc)


def parse_line(line: str, source: str = "", line_no: int = 0) -> LogRecord | None:
    # TODO Group 1
    datetime, level, service, message = line.split(sep = " ", maxsplit=3)
    return LogRecord(ts=datetime,level=level, service=service, message=message)

