# Log reader in Python (hands-on, D.E. Shaw style)

The interview prompt usually starts small and keeps adding constraints:

> "You have a directory of log files. Parse them and tell me the top 10 errors."
> "Now the files are 50 GB each." "Now merge them by time." "Now errors per minute."
> "Now the file is still being written." "Now make it fast on 16 cores." "Now add a JSON format."

This folder walks that whole ladder. You write the code; the tests tell you when a step is done.

## Setup

```bash
cd lld/log-reader-python
python3 -m pip install pytest        # Python 3.10+ (3.11+ recommended)
python3 -m pytest tests/test_g1_parse.py    # one group
python3 -m pytest                           # everything (98 tests, all failing at the start)
python3 -m pytest -x -k "boundary"          # stop at first failure, only tests with 'boundary' in the name
```

## How to work

1. Go group by group, 1 to 8. Each file you change has a docstring with the exact rules and `TODO`s.
2. Groups build on each other (Group 3 reads files with your Group 2 code), so go in order.
3. GIVEN, do not change: `logreader/models.py`, `ReadStats`, `tests/`, `logs/`, `make_sample_logs.py`, `main.py`.
4. **Before coding each group, say the requirements and the complexity out loud** (time and memory),
   the way you would in the interview. Then code.
5. After each group passes, ping me in the thread for a review and the follow-up questions for that group.
6. Do not open `../log-reader-python-reference/` until you are done. `INTERVIEW_QUESTIONS.md` has the
   question ladder with hints only.
7. Once Groups 1 to 4 pass: `python3 main.py "logs/*"` and `python3 main.py "logs/*" --merge --level ERROR`.

| Group | What you build | File | Interview topic |
|---|---|---|---|
| 1 | Parse one line with a regex; malformed lines return None | `parser.py` | regex, named groups, timezones, never crash |
| 2 | Glob, gzip, streaming generators, stack-trace lines, bad UTF-8 | `reader.py` | memory O(1) per file, generators, encodings |
| 3 | k-way merge of sorted files with a heap; reorder almost-sorted input | `merge.py` | `heapq`, O(n log k), watermarks |
| 4 | One-pass stats: counts, top-K, per-minute, p95, mergeable | `aggregate.py` | `Counter`, `heapq.nsmallest`, map-reduce friendly state |
| 5 | Sliding window counter, max-in-window, burst alert | `windows.py` | `deque`, two pointers, **boundary conditions** |
| 6 | `tail -f`: partial lines, truncation, rotation | `tail.py` | file offsets, inodes, testable design |
| 7 | Parallel over files and over byte-chunks of one huge file | `parallel.py` | GIL, threads vs processes, pickling, line-aligned splits |
| 8 | Pluggable parsers + fluent, lazy query builder | `query.py` | Strategy, Registry, Builder, open/closed |

## Rule for Groups 3 and 5 (your known weak spot)

Before writing any `<`, `<=`, `>` or `>=` on timestamps, write one concrete example in a comment
with real times and check your line of code against it. Example for a 60 s window:

```
# queue = [10:00:00], add(10:01:00) -> cutoff = 10:00:00 -> 10:00:00 <= cutoff -> evict -> count 1
```

## Log format

```
2026-12-01T10:00:00.123Z ERROR [payments] Charge failed req=9f3a2b1c latency_ms=812
    Traceback (most recent call last):          <- continuation line, belongs to the record above
2026-12-01T15:30:00+05:30 WARNING [auth-api] Token near expiry user=u42
```

`logs/` has: `web-1.log` (stack traces, 3 malformed lines, a blank line), `web-2.log` (CRLF, an invalid
UTF-8 byte, a `+05:30` timestamp), `payments.log.gz` (gzip, `latency_ms`), `auth.jsonl` (Group 8).
`python3 make_sample_logs.py --big 5000000` writes `logs/big.log` (~500 MB) if you want to time things.

## Learnings
_Filled in at the end._
