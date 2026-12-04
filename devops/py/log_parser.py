"""Parse access.log and print:
  1. Top 5 client IPs by request count
  2. Error (5xx) count per minute
  3. Slowest 3 endpoints by average response time

Log line format:
  10.0.1.15 - - [01/Dec/2026:10:00:00 +0530] "PUT /api/login HTTP/1.1" 200 4571 136
  <ip>            <timestamp>                  <method> <path>          <status> <bytes> <ms>

Usage: python3 py/log_parser.py [path/to/access.log]
"""
import re
import sys
from collections import Counter, defaultdict
from typing import Iterator, NamedTuple

LINE_RE = re.compile(
    r'(?P<ip>\S+) \S+ \S+ '
    r'\[(?P<ts>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) [^"]*" '
    r'(?P<status>\d{3}) (?P<bytes>\d+) (?P<ms>\d+)'
)


class Entry(NamedTuple):
    ip: str
    minute: str      # "01/Dec/2026:10:05" — timestamp truncated to the minute
    path: str
    status: int
    ms: int


def read_entries(path: str) -> Iterator[Entry]:
    """Generator: yields one parsed line at a time, so memory stays flat for huge logs."""
    with open(path) as f:
        for lineno, line in enumerate(f, 1):
            m = LINE_RE.match(line)
            if not m:
                print(f"skipping malformed line {lineno}", file=sys.stderr)
                continue
            yield Entry(
                ip=m["ip"],
                minute=m["ts"][:17],          # drop ":SS +0530"
                path=m["path"],
                status=int(m["status"]),
                ms=int(m["ms"]),
            )


def main(path: str) -> None:
    ip_counts = Counter()
    errors_per_minute = Counter()
    latency = defaultdict(lambda: [0, 0])   # path -> [total_ms, count]

    # Single pass over the file: O(n) time, memory O(unique ips + minutes + paths)
    for e in read_entries(path):
        ip_counts[e.ip] += 1
        if e.status >= 500:
            errors_per_minute[e.minute] += 1
        latency[e.path][0] += e.ms
        latency[e.path][1] += 1

    print("Top 5 IPs")
    for ip, n in ip_counts.most_common(5):
        print(f"  {ip:<15} {n}")

    print("\n5xx errors per minute")
    for minute in sorted(errors_per_minute):   # this timestamp format sorts correctly within one day
        print(f"  {minute}  {errors_per_minute[minute]}")

    print("\nSlowest 3 endpoints (avg ms)")
    averages = {p: total / count for p, (total, count) in latency.items()}
    for p, avg in sorted(averages.items(), key=lambda kv: kv[1], reverse=True)[:3]:
        print(f"  {p:<16} {avg:.1f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "access.log")
