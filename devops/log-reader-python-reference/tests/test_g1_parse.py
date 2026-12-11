"""Group 1: parse_line. Run: pytest tests/test_g1_parse.py"""
from datetime import datetime, timezone

import pytest

from logreader.models import Level
from logreader.parser import parse_line


def test_parses_all_parts():
    r = parse_line("2026-12-01T10:00:00.123Z ERROR [payments] Charge failed req=9f3a2b1c latency_ms=812\n", "a.log", 7)
    assert r is not None
    assert r.ts == datetime(2026, 12, 1, 10, 0, 0, 123000, tzinfo=timezone.utc)
    assert r.level is Level.ERROR
    assert r.service == "payments"
    assert r.message == "Charge failed req=9f3a2b1c latency_ms=812"
    assert r.fields == {"req": "9f3a2b1c", "latency_ms": "812"}
    assert (r.source, r.line_no) == ("a.log", 7)
    assert r.extra == ()


@pytest.mark.parametrize("text,level", [
    ("DEBUG", Level.DEBUG), ("INFO", Level.INFO), ("WARN", Level.WARN), ("WARNING", Level.WARN),
    ("ERROR", Level.ERROR), ("FATAL", Level.FATAL), ("CRITICAL", Level.FATAL),
])
def test_levels_and_aliases(text, level):
    r = parse_line(f"2026-12-01T10:00:00Z {text} [svc] x")
    assert r is not None and r.level is level


def test_timestamp_without_millis():
    r = parse_line("2026-12-01T10:00:00Z INFO [svc] x")
    assert r.ts == datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)


def test_offset_is_converted_to_utc():
    r = parse_line("2026-12-01T15:30:00+05:30 INFO [svc] x")
    assert r.ts == datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
    assert r.ts.utcoffset().total_seconds() == 0


def test_service_with_dashes_and_dots():
    assert parse_line("2026-12-01T10:00:00Z INFO [auth-api.v2] x").service == "auth-api.v2"


def test_message_may_contain_brackets_and_equals():
    r = parse_line("2026-12-01T10:00:00Z INFO [svc] got [3] items for a=b=c")
    assert r.service == "svc"
    assert r.message == "got [3] items for a=b=c"
    assert r.fields == {"a": "b=c"}


def test_empty_message():
    r = parse_line("2026-12-01T10:00:00Z INFO [svc]")
    assert r is not None and r.message == "" and r.fields == {}


def test_crlf_is_stripped():
    assert parse_line("2026-12-01T10:00:00Z INFO [svc] hello\r\n").message == "hello"


@pytest.mark.parametrize("bad", [
    "",
    "\n",
    "garbage",
    "2026-12-01T10:00:00Z NOTICE [svc] unknown level",
    "2026-13-45T99:00:00Z ERROR [svc] impossible date",
    "2026-12-01T10:00:00 INFO [svc] no timezone",
    "2026-12-01T10:00:00Z INFO svc missing brackets",
    "    at com.foo.Bar(Bar.java:10)",
    "INFO [svc] 2026-12-01T10:00:00Z wrong order",
])
def test_malformed_returns_none_and_never_raises(bad):
    assert parse_line(bad) is None
