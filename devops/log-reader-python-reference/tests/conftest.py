from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from logreader.models import Level, LogRecord

LOGS = Path(__file__).resolve().parent.parent / "logs"
T0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)


def at(seconds: float) -> datetime:
    """T0 + seconds. at(60) == 2026-12-01 10:01:00Z"""
    return T0 + timedelta(seconds=seconds)


def rec(seconds: float, level: Level = Level.INFO, service: str = "web", message: str = "m", **fields: str) -> LogRecord:
    return LogRecord(at(seconds), level, service, message, dict(fields))


def line(seconds: float, level: str = "INFO", service: str = "web", message: str = "m") -> str:
    ts = at(seconds).strftime("%Y-%m-%dT%H:%M:%S.") + f"{at(seconds).microsecond // 1000:03d}Z"
    return f"{ts} {level} [{service}] {message}\n"


@pytest.fixture
def logs_dir() -> Path:
    return LOGS
