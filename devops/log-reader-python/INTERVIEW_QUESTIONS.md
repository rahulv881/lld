# Interview question ladder: reading logs from many files (Python)

How to use: answer each question out loud (or in writing) before looking at the hint.
Model answers are in `../log-reader-python-reference/ANSWERS.md`. Don't open it until you've tried.
Each question is tagged with the group that practises it.

## Part A: clarifying questions to ask first (2 minutes, every time)

The interviewer expects you to ask these before writing code. For each one, also say the answer
you'll assume if they say "your call".

1. How big? Number of files, size per file, total. Does it fit in RAM?
2. What's the line format? Is it fixed? Can one entry span several lines (stack traces)?
3. Is each file sorted by time? Across files? Is it strictly sorted or only almost sorted?
4. What timezone are the timestamps in? Are offsets mixed?
5. What should happen with malformed lines: skip, count, or fail?
6. Are any files compressed? Can files still be growing or rotating while we read them?
7. Is the output an exact answer or an approximation? Is this a one-off batch or a continuous stream?
8. Python version? Can I use the standard library only, or third-party libraries too?

Hint: you've skipped these in past sessions. Write the assumed answers down; don't leave them blank.

## Part B: the core ladder

**B1 (G1).** Write a function that parses one line into a record.
- Follow-ups: Why named groups? What does `re.match` anchor vs `re.search`? Why compile once?
  What do you return for a bad line: `None`, raise, or a sentinel? Why?
- Hint: `datetime.fromisoformat` accepts `Z` only from 3.11.

**B2 (G2).** Read every `*.log` and `*.log.gz` under a directory and count lines per level.
- Follow-ups: What does `f.read()` vs `f.readlines()` vs `for line in f` do to memory?
  Is `for line in f` buffered? How do you handle a 50 GB file? What happens on an invalid byte?
- Hint: a generator pipeline. Memory is O(one line), not O(file).

**B3 (G2).** Some entries have a multi-line stack trace. Keep them attached to their entry.
- Hint: you only know an entry is finished when you see the next one, so keep one `pending` record.

**B4 (G3).** Each file is sorted by time. Print all entries from all files in global time order.
- Follow-ups: Complexity? Why not concatenate and sort? What's in the heap tuple and why?
  What breaks if two timestamps are equal and you push `(ts, record)`? How many file handles
  are open at once? What if k = 10,000 files and the OS limit is 1,024?
- Hint: O(n log k) time, O(k) memory. Tie-break on the stream index.

**B5 (G3).** The files are only *almost* sorted: an entry can be up to 2 s late. Output in order.
- Follow-ups: What is a watermark? What do you do with an entry later than the bound? What's the
  memory, in terms of rate × delay?
- Hint: a min-heap buffer, emitting everything at or before `max_ts_seen - delay`.

**B6 (G4).** Top 10 most frequent error messages.
- Follow-ups: "Charge failed req=1234" and "req=5678" are the same error. How do you group them?
  `Counter.most_common` vs `heapq.nlargest` vs a full sort: complexity? How do you break ties?
  The number of distinct messages doesn't fit in memory: now what?
- Hint: the last follow-up is about approximate counting (Count-Min Sketch, Misra-Gries / Space-Saving),
  or a two-pass hash-partition onto disk.

**B7 (G4).** Error count per minute, and the busiest minute. p50/p95/p99 latency per service.
- Follow-ups: Exact percentiles need every value. What can you do in bounded memory?
  How do you combine per-file results?
- Hint: fixed histogram buckets, t-digest, or HDR histogram. Counts merge by addition; percentiles do not.

**B8 (G5).** Raise an alert when there are ≥ N errors in any 60 s window.
- Follow-ups: Is the window `[t-60, t]` or `(t-60, t]`? Prove your choice with two concrete
  timestamps exactly 60 s apart. Memory? Sliding vs tumbling windows?
  How do you avoid firing on every event while the burst lasts?
- Hint: a deque of timestamps; evict from the left. Plug in real times before writing `<=`.

**B9 (G5).** Find the 5-minute window with the most errors in a day of logs.
- Hint: two pointers over sorted timestamps, O(n).

**B10 (G6).** Implement `tail -f` for a file another process is writing.
- Follow-ups: How do you handle a half-written line? How do you detect `logrotate` (rename + create)
  vs `copytruncate`? Why read bytes and not text? Why is polling OK here and what's the alternative
  (inotify / kqueue / `watchdog`)? How would you unit test this without `sleep`?
- Hint: compare the inode of the path with the inode of your open handle; compare size with your offset.

**B11 (G7).** 200 files, 16 cores. Make it fast.
- Follow-ups: Threads or processes? Why? (What is the GIL, and when is it released: file I/O, `zlib`?)
  What must be picklable? How do you combine results? What's the bottleneck: disk, decompression,
  or regex? How would you measure it?
- Hint: map-reduce with a mergeable `LogStats`. Processes for CPU-bound parsing.

**B12 (G7).** One single 100 GB file. Use all cores.
- Follow-ups: How do you split it without cutting a line in half? Why can't you do this for `.gz`?
  What about a stack trace that crosses a chunk boundary? What about `mmap`?
- Hint: seek to `size*i/n`, skip to the next newline. gzip isn't seekable (unless it's BGZF / multi-member).

**B13 (G8).** Some services now log JSON lines. Add support without touching the existing parser.
- Follow-ups: Which design pattern? How does a file pick its parser? Where does open/closed show up?
  Sketch a query API that lets a user filter by level, service, time range and text.
- Hint: Strategy + Registry; Builder for the query; keep everything lazy.

## Part C: rapid-fire Python questions

1. Difference between a generator function, a generator expression, and a list comprehension? When does
   each use memory?
2. What does `yield from` do? What happens to an open file if a consumer stops iterating halfway
   through a generator that has `with open(...)` inside? (When does it get closed?)
3. `collections.Counter`, `defaultdict`, `deque(maxlen=...)`, `heapq.merge`, `itertools.groupby`,
   `itertools.islice`: one use each in a log problem.
4. `heapq` is a min-heap. How do you get top-K largest in O(n log k)?
5. `open(..., encoding="utf-8", errors="replace")` vs `errors="ignore"` vs binary mode.
6. `re.compile` caching, `re.match` vs `re.fullmatch` vs `re.search`, and catastrophic backtracking.
   Name a regex that could blow up on a long line.
7. Naive vs aware datetimes. Why should you never compare them? `fromisoformat` vs `strptime`
   (speed and features)?
8. `ThreadPoolExecutor` vs `ProcessPoolExecutor` vs `asyncio` for reading many files.
9. How would you profile this? (`cProfile`, `time.perf_counter`, `tracemalloc`, `py-spy`)
10. A tidy one-liner to count ERROR lines across `*.log.gz` files (shell and Python).

## Part D: design wrap-up (5 minutes)

Draw the pipeline: `Source -> Reader(parser) -> [merge / reorder] -> Filters -> Sinks/Aggregators`.
Name the pattern for each box (Iterator, Strategy, Chain/Pipeline, Observer for alerts, Builder for the
query). Say where state lives and what merges.
