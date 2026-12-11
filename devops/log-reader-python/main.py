"""GIVEN. Small CLI that wires the groups together. Works once Groups 1 to 4 pass.

    python main.py "logs/*"                      # summary of every file
    python main.py "logs/*.log*" --merge --level ERROR --limit 10
    python main.py "logs/*" --parallel
    python main.py logs/web-1.log --follow       # Group 6, Ctrl-C to stop
"""
from __future__ import annotations

import argparse

from logreader.aggregate import LogStats
from logreader.merge import merge_sorted
from logreader.models import Level
from logreader.reader import ReadStats, expand_paths, read_records


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("patterns", nargs="+")
    ap.add_argument("--merge", action="store_true", help="print records merged by time")
    ap.add_argument("--level", default="DEBUG")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--parallel", action="store_true")
    ap.add_argument("--follow", action="store_true")
    args = ap.parse_args()

    paths = expand_paths(args.patterns)
    if args.follow:
        from logreader.tail import follow

        for line in follow(paths[0], poll_interval=0.2):
            print(line)
        return

    from logreader.query import LogQuery, default_registry

    reg = default_registry()
    rs = ReadStats()
    streams = [read_records(p, rs, reg.for_path(p).parse) for p in paths]

    if args.merge:
        for rec in LogQuery(merge_sorted(streams)).level_at_least(Level[args.level]).limit(args.limit):
            print(rec.ts.isoformat(), rec.level.name, rec.service, rec.message, f"({rec.source}:{rec.line_no})")
        return

    if args.parallel:
        from logreader.parallel import aggregate_parallel

        # stats_for_file only knows the text format; JSON-lines files are skipped here.
        st = aggregate_parallel([p for p in paths if ".jsonl" not in p.name])
    else:
        st = LogStats()
        for s in streams:
            st.add_all(s)
        print(f"files={rs.files} lines={rs.lines} records={rs.records} malformed={rs.malformed} "
              f"continuation={rs.continuation} samples={rs.malformed_samples}")
    print("total", st.total, "range", st.first_ts, "->", st.last_ts)
    print("by level", {lvl.name: n for lvl, n in sorted(st.by_level.items())})
    print("by service", dict(st.by_service))
    print("top errors")
    for msg, n in st.top_errors(args.top):
        print(f"  {n:5d}  {msg}")
    print("busiest error minute", st.busiest_minute())
    print("payments p50/p95/p99", [st.latency_percentile("payments", p) for p in (50, 95, 99)])


if __name__ == "__main__":
    main()
