"""GIVEN. Regenerates the sample logs in ./logs (deterministic, seeded).

    python make_sample_logs.py                    # small sample files used by the tests
    python make_sample_logs.py --big 5000000      # also logs/big.log (~500 MB) for perf experiments

Files written
  logs/web-1.log         text, sorted, has stack traces + a few malformed lines
  logs/web-2.log         text, sorted, has a CRLF line, an invalid UTF-8 byte, a +05:30 timestamp
  logs/payments.log.gz   gzip text, sorted, carries latency_ms fields
  logs/auth.jsonl        JSON lines (Group 8)
"""
from __future__ import annotations

import argparse
import gzip
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

START = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
LEVELS = ["DEBUG", "INFO", "INFO", "INFO", "INFO", "WARN", "ERROR"]
ERRORS = [
    "DB timeout after {n}ms query=get_user",
    "Charge failed req={hex} code={n}",
    "Upstream 503 from inventory-svc",
    "NullPointer in CartController line {n}",
]
INFOS = ["GET /api/items/{n} 200", "User u{n} logged in", "Cache miss key=item:{n}", "POST /api/cart 201"]


def fmt_ts(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%S.") + f"{t.microsecond // 1000:03d}Z"


def message(rng: random.Random, level: str) -> str:
    pool = ERRORS if level == "ERROR" else INFOS
    return rng.choice(pool).format(n=rng.randint(1, 999), hex=f"{rng.getrandbits(32):08x}")


def text_lines(rng: random.Random, service: str, n: int, latency: bool = False) -> list[str]:
    t = START
    out = []
    for _ in range(n):
        t += timedelta(milliseconds=rng.randint(50, 3000))
        level = rng.choice(LEVELS)
        msg = message(rng, level)
        if latency:
            msg += f" latency_ms={rng.randint(5, 2000)}"
        out.append(f"{fmt_ts(t)} {level} [{service}] {msg}\n")
        if level == "ERROR" and rng.random() < 0.3:
            out.append("    Traceback (most recent call last):\n")
            out.append('    File "app.py", line 42, in handle\n')
            out.append("    ValueError: bad input\n")
    return out


def write_samples(root: Path) -> None:
    root.mkdir(exist_ok=True)
    rng = random.Random(7)

    web1 = text_lines(rng, "web", 400)
    web1.insert(10, "this line is garbage\n")
    web1.insert(50, "2026-12-01T10:02:00Z NOTICE [web] unknown level\n")
    web1.insert(120, "\n")
    web1.insert(200, "2026-13-45T99:00:00Z ERROR [web] impossible date\n")
    (root / "web-1.log").write_text("".join(web1), encoding="utf-8")

    web2 = text_lines(rng, "web", 400)
    web2[5] = web2[5].rstrip("\n") + "\r\n"
    web2.insert(0, "2026-12-01T15:30:00.000+05:30 INFO [web] boot from India DC\n")  # == 10:00:00Z
    data = "".join(web2).encode("utf-8")
    data = data.replace(b"boot from India DC", b"boot from India DC \xff\xfe", 1)
    (root / "web-2.log").write_bytes(data)

    pay = text_lines(rng, "payments", 400, latency=True)
    with gzip.open(root / "payments.log.gz", "wt", encoding="utf-8") as f:
        f.writelines(pay)

    t = START
    with open(root / "auth.jsonl", "w", encoding="utf-8") as f:
        for i in range(200):
            t += timedelta(milliseconds=rng.randint(100, 5000))
            level = rng.choice(LEVELS)
            obj = {"ts": fmt_ts(t), "level": level, "service": "auth", "msg": message(rng, level), "user": f"u{i}"}
            f.write(json.dumps(obj) + "\n")
        f.write("{not json\n")


def write_big(root: Path, n: int) -> None:
    rng = random.Random(11)
    t = START
    with open(root / "big.log", "w", encoding="utf-8") as f:
        for _ in range(n):
            t += timedelta(milliseconds=rng.randint(1, 50))
            level = rng.choice(LEVELS)
            f.write(f"{fmt_ts(t)} {level} [svc-{rng.randint(1, 20)}] {message(rng, level)} latency_ms={rng.randint(1, 900)}\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--big", type=int, default=0, help="also write logs/big.log with this many lines")
    args = ap.parse_args()
    root = Path(__file__).parent / "logs"
    write_samples(root)
    if args.big:
        write_big(root, args.big)
    print("wrote", sorted(p.name for p in root.iterdir()))
