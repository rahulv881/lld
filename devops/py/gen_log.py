"""Generate a realistic access.log for practising log parsing.

Line format (same as access.log in this folder):
  <ip> - - [dd/Mon/yyyy:HH:MM:SS +0530] "<METHOD> <path> HTTP/1.1" <status> <bytes> <ms>

Extras that make the parser exercise more realistic:
  * error spikes: a few minutes where 5xx errors jump (an "incident")
  * one noisy client IP that sends far more traffic than the rest
  * an occasional malformed line (truncated write) — your parser should skip it
  * --days > 1 starts at 30 Nov 23:00 and crosses into December, so string-sorting
    "dd/Mon/yyyy" timestamps puts 01/Dec before 30/Nov — parse them with datetime.strptime

Usage:
  python3 py/gen_log.py                       # 20,000 lines -> access.log
  python3 py/gen_log.py -n 200000 -o big.log  # bigger file
  python3 py/gen_log.py --days 2 --seed 7     # crosses midnight, different data
"""
import argparse
import random
from datetime import datetime, timedelta

PATHS = {          # path -> mean response time in ms
    "/api/login": 120,
    "/api/orders": 180,
    "/api/reports": 900,
    "/api/patients": 250,
    "/health": 5,
    "/static/app.js": 30,
}
METHODS = ["GET"] * 6 + ["POST", "PUT", "DELETE"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-n", "--lines", type=int, default=20_000)
    ap.add_argument("-o", "--output", default="access.log")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--days", type=int, default=1, help="spread lines over this many days (starts 30 Nov 23:00 if >1)")
    ap.add_argument("--malformed", type=float, default=0.001, help="fraction of truncated lines")
    args = ap.parse_args()

    rnd = random.Random(args.seed)
    ips = [f"10.0.{rnd.randint(0, 3)}.{rnd.randint(1, 250)}" for _ in range(80)]
    noisy_ip = "10.9.9.9"

    start = datetime(2026, 11, 30, 23, 0) if args.days > 1 else datetime(2026, 12, 1, 10, 0)
    span = timedelta(days=args.days) if args.days > 1 else timedelta(hours=2)
    step = span / args.lines

    # 3 incident windows of 2–4 minutes where 5xx rate jumps to ~40%
    incidents = []
    for _ in range(3):
        t = start + timedelta(seconds=rnd.uniform(0, span.total_seconds() - 300))
        incidents.append((t, t + timedelta(minutes=rnd.randint(2, 4))))

    with open(args.output, "w") as f:
        for i in range(args.lines):
            ts = start + step * i + timedelta(milliseconds=rnd.randint(0, 999))
            in_incident = any(a <= ts < b for a, b in incidents)

            ip = noisy_ip if rnd.random() < 0.08 else rnd.choice(ips)
            path = rnd.choice(list(PATHS))
            if in_incident:
                status = rnd.choices([200, 500, 502, 503, 504], weights=[60, 10, 10, 10, 10])[0]
                ms = int(rnd.expovariate(1 / (PATHS[path] * 4)))
            else:
                status = rnd.choices([200, 201, 301, 304, 400, 404, 500, 503], weights=[78, 4, 2, 4, 3, 6, 2, 1])[0]
                ms = int(rnd.expovariate(1 / PATHS[path]))

            line = (f'{ip} - - [{ts.strftime("%d/%b/%Y:%H:%M:%S")} +0530] '
                    f'"{rnd.choice(METHODS)} {path} HTTP/1.1" {status} {rnd.randint(200, 9000)} {ms}')
            if rnd.random() < args.malformed:
                line = line[: rnd.randint(10, len(line) - 5)]   # simulate a truncated write
            f.write(line + "\n")

    print(f"wrote {args.lines:,} lines to {args.output}")
    for a, b in incidents:
        print(f"  incident: {a:%d/%b %H:%M} – {b:%H:%M}")


if __name__ == "__main__":
    main()
