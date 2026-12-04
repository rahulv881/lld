#!/usr/bin/env bash
# Helper for `git bisect run` — copy into the lab repo or call by absolute path.
# Exit codes: 0 = good, 1 = bad, 125 = can't test this commit (skip)
python3 -c "import utils" 2>/dev/null || exit 125
python3 test_stats.py >/dev/null 2>&1
