# Model answers for INTERVIEW_QUESTIONS.md

Code for every group is in `logreader/` in this folder (all 98 tests pass).

## Part A: assumed answers (say them out loud)

| Question | Answer to assume if they say "your call" |
|---|---|
| Size | 100s of files, up to ~50 GB each, total >> RAM (16 GB). So stream everything; memory stays O(k + distinct keys). |
| Format | `ts LEVEL [service] message`, one per line; continuation lines start with whitespace. |
| Sorted? | Each file sorted (or almost sorted, bounded by a few seconds). Across files: not sorted. |
| Timezone | Mixed offsets are possible; normalize to UTC at parse time. Reject naive timestamps. |
| Malformed | Skip and count, keep a few samples for debugging. Never crash a 2-hour batch on line 9 million. |
| Compressed / live | `.gz` must work transparently. Batch first; `tail -f` as an extension. |
| Exact vs approx | Exact unless memory forces otherwise; then say which sketch and what error bound. |
| Libraries | Standard library only (re, gzip, heapq, collections, concurrent.futures). |

## B1. Parsing
- Named groups make the code readable and robust to reordering. Compile once at module level
  (`re` caches too, but explicit is clearer and skips the cache lookup).
- `re.match` anchors at the start only; add `$` or use `fullmatch` for the end.
- Return `None` for malformed lines: it's the cheapest way to signal "skip", and the caller decides
  policy (count, log, raise in strict mode). Exceptions per bad line are slow and noisy.
- Validate the level against a whitelist with aliases (`WARNING`, `CRITICAL`). Convert to aware UTC.
  `fromisoformat` handles `Z` only from Python 3.11 (`replace("Z", "+00:00")` works everywhere).
- Speed tip: `fromisoformat` is roughly 10x faster than `strptime`. For extreme throughput, split on
  spaces with `str.split(" ", 3)` instead of a regex, and cache parsed timestamps by second.

## B2. Reading many files
- `f.read()`/`readlines()` = whole file in RAM. `for line in f` = buffered, one line at a time (8 KB
  chunks under the hood). Compose generators: `expand_paths -> iter_lines -> parse -> consumer`.
- `gzip.open(path, "rt")` makes `.gz` transparent; the same works for `bz2`/`lzma`.
- Bad bytes: `errors="replace"` keeps going and shows U+FFFD; `"ignore"` silently loses data;
  binary mode + decode per line gives the most control.
- Sort the expanded paths so runs are reproducible.

## B3. Stack traces
Keep one `pending` record. A new record flushes the pending one; a whitespace-led line appends to it;
end of file flushes it. An orphan continuation (before any record) is malformed. LogRecord is frozen,
so use `dataclasses.replace`. Memory is O(one entry).

## B4. k-way merge
- Heap of `(ts, stream_index, record)`, one entry per stream. Pop the min, yield it, push the next from
  the same stream (`heapreplace` does both in one sift). O(n log k) time, O(k) memory.
- `(ts, record)` crashes on equal timestamps because Python then compares the records
  (`TypeError: '<' not supported`). The stream index is unique, so it breaks every tie and also makes
  the merge stable.
- Concatenate and sort = O(n log n) time and O(n) memory: impossible at 50 GB.
- Too many files for the fd limit: merge in rounds (merge 500 files into a temp file, then merge
  the temps), like external merge sort. Or raise `ulimit -n`.
- `heapq.merge(*iters, key=...)` exists and is fine in real code; interviewers usually want the loop.

## B5. Almost-sorted input
Buffer in a min-heap. Track `max_ts_seen`; watermark = `max_ts_seen - max_delay`. Emit everything with
`ts <= watermark`. Anything older than the last emitted ts is late: drop and count it, or send it to a
side output. Memory ≈ event rate × max_delay (e.g. 50k/s × 2 s = 100k entries). This is exactly how
Flink/Beam watermarks work; say so in one sentence, but don't reach for Kafka/Flink in an LLD round.

## B6. Top-K errors
- Normalize first: hex ids → `<ID>`, then digits → `<N>` (in that order, or `9f3a2b1c` becomes
  `<N>f<N>a...`). Real systems use template mining (Drain).
- `heapq.nsmallest(k, items, key=lambda kv: (-count, msg))` = O(m log k) and deterministic tie-break.
  `Counter.most_common(k)` uses the same heap trick but breaks ties by insertion order.
- Too many distinct messages: Space-Saving / Misra-Gries keeps k counters with a bounded error.
  Count-Min Sketch plus a size-k heap gives approximate heavy hitters. For an exact answer: hash-partition
  messages into P files on disk (pass 1), then count each partition in memory (pass 2).

## B7. Per minute and percentiles
- Minute bucket = `ts.replace(second=0, microsecond=0)` (on UTC). A Counter keyed by bucket.
- Exact percentiles need all values: O(n) memory. Bounded alternatives: fixed log-scale histogram buckets
  (mergeable, answer within one bucket width), t-digest, HDR histogram.
- Mergeability is the key design property: counters add, min/max combine, histograms add,
  but exact p95s cannot be averaged.
- Nearest-rank: `sorted[ceil(p/100*n) - 1]`. Check: n=10, p=95 → ceil(9.5) = 10 → index 9.

## B8. Sliding window alert
- Window `(t-60s, t]`: an event exactly 60 s old is out. Check: events at 10:00:00 and 10:01:00;
  at 10:01:00, cutoff = 10:00:00, and `10:00:00 <= cutoff` is true, so evict → count 1. Either convention
  is fine; picking one, stating it, and testing the boundary is what scores.
- Deque of timestamps: append right, pop left while `q[0] <= t - window`. Amortized O(1); memory O(events
  in a window). For huge rates use per-second buckets (a ring of 60 counters): O(60) memory.
- Hysteresis: fire on the transition below → at/above the threshold; re-arm when the count drops below.
- Tumbling windows = fixed buckets (per-minute counter); sliding = per-event.

## B9. Busiest 5-minute window
Two pointers over sorted timestamps: advance the right pointer, move the left while it's out of the
window, track the max. O(n) time, O(window) memory with a deque. If the window must start at any
second (not only at events), the answer is the same, because an optimal window can always be slid to
end on an event.

## B10. tail -f
- Read in binary; keep a byte buffer; emit only up to the last `\n`; decode each complete line
  (avoids splitting a UTF-8 character).
- Rotation (`mv app.log app.log.1; create app.log`): `os.stat(path).st_ino != os.fstat(fd).st_ino`.
  Drain the old handle first (it still points at the renamed file), then open the new one from 0.
- `copytruncate`: the inode stays the same but size < offset → seek to 0.
- Polling with a short sleep is simple and portable; inotify (Linux) / kqueue (macOS) or the
  `watchdog` library avoid the latency/CPU trade-off.
- Testability: separate `poll()` (pure step, no sleep) from the `follow()` loop. Inject `stop`.

## B11. Many files, many cores
- The GIL lets only one thread run Python bytecode at a time. File reads and `zlib` decompression
  release it, but regex matching and dict updates don't. Parsing is CPU-bound, so use
  `ProcessPoolExecutor`. Threads help only when I/O dominates (network FS, S3).
- Map: one task per file returns a small `LogStats`; reduce: `merge`. Only results cross process
  boundaries, never records (pickling records would kill performance).
- The worker function must be a top-level function (lambdas and closures can't be pickled).
- Measure first: `time cat` vs `time zcat` vs parse-only gives the bottleneck. Use `cProfile` and `py-spy`.
- Load balance: sort files by size, biggest first, or use `chunksize=1`.

## B12. One huge file
- Chunk boundaries: for i in 1..n-1, `seek(size*i//n - 1)`, `readline()`, `tell()`. Seeking to
  target-1 handles the case where the target is already a line start. Each worker reads lines that
  start in `[start, end)`. Text-mode `tell()` is an opaque cookie: use binary.
- gzip is a single stream: no random access (except BGZF/multi-member or a prebuilt index like `zran`).
  Options: one process per .gz file, or a decompress → split pipeline.
- Stack traces across boundaries: let each worker skip leading continuation lines and read past `end`
  until the current entry finishes.
- `mmap` avoids copies and lets you `find(b"\n", pos)`; the OS page cache does the rest.

## B13. Extensibility
- Strategy: `Parser` protocol with `TextParser` and `JsonLineParser`. Registry maps a filename suffix
  to a parser, longest suffix first (`.jsonl.gz` before `.gz`). Adding a format = new class +
  one `register` call. Open/closed.
- Query API: an immutable fluent Builder (`LogQuery(src).level_at_least(WARN).service("db").between(a, b)`)
  that stores predicates and runs lazily on iteration. `between` is half-open `[start, end)`, so
  adjacent ranges don't double count.
- Pipeline: Iterator pattern throughout. Alerts are Observers on the stream. LogStats is a mergeable
  monoid (identity = empty stats, merge = associative), and that's what makes map-reduce correct.

## Part C answers (short)
1. A list comprehension materializes everything; a generator expression/function is lazy, O(1).
2. `yield from` delegates to a sub-iterator. An abandoned generator's `with` block closes when the
   generator is garbage-collected or `.close()`d (GeneratorExit). Use `contextlib.closing` or exhaust
   it to make cleanup deterministic.
3. Counter: counts per level. defaultdict(list): latencies per service. deque: sliding window.
   heapq.merge: k-way merge. groupby: group consecutive records by minute (input must be sorted).
   islice: first N matches.
4. Keep a min-heap of size k; push, and pop when size > k. The root is the k-th largest.
5. replace = keep going with U+FFFD; ignore = drop bytes silently; binary = full control.
6. `match` anchors at start, `fullmatch` at both ends, `search` anywhere. Nested quantifiers like
   `(a+)+$` or `(.*)*x` backtrack exponentially on a long non-matching line.
7. Comparing naive and aware raises TypeError; mixing them silently is worse. `fromisoformat` is in C
   and much faster than `strptime`.
8. Processes for CPU parsing; threads for blocking I/O; asyncio only helps with many network streams
   (local file I/O isn't truly async).
9. `cProfile`/`snakeviz` for hot spots, `tracemalloc` for memory, `py-spy` on a running process.
10. `zgrep -c " ERROR " logs/*.gz` or
    `sum(" ERROR " in l for p in glob("logs/*.gz") for l in gzip.open(p, "rt"))`.
