#!/usr/bin/env bash
# Creates a git repo with 30 commits. One of them silently breaks stats.mean().
# One other commit is "broken" (syntax error in an unrelated module) so you can practise `git bisect skip`.
# Usage: bash bisect_setup.sh [target_dir]   (default: ~/bisect-lab)
set -euo pipefail
DIR="${1:-$HOME/bisect-lab}"
if [ -e "$DIR" ]; then echo "$DIR already exists — remove it or pass another path"; exit 1; fi
mkdir -p "$DIR" && cd "$DIR"
git init -q -b main
git config user.name "Lab Bot"; git config user.email "lab@example.com"

c() { git add -A; GIT_AUTHOR_DATE="2026-11-$(printf %02d "$1")T10:00:00" GIT_COMMITTER_DATE="2026-11-$(printf %02d "$1")T10:00:00" git commit -q -m "$2"; }

cat > stats.py <<'PY'
def mean(xs):
    total = 0
    for x in xs:
        total += x
    return total / len(xs)
PY
cat > utils.py <<'PY'
def clamp(v, lo, hi):
    return max(lo, min(v, hi))
PY
cat > test_stats.py <<'PY'
import utils  # noqa: F401  (module must import cleanly)
from stats import mean

assert mean([2, 4, 6]) == 4, f"mean([2,4,6]) = {mean([2,4,6])}"
assert mean([10]) == 10, f"mean([10]) = {mean([10])}"
print("OK")
PY
echo "# stats-lib" > README.md
c 1 "Initial commit: mean() + tests"

msgs=(
 "Add CHANGELOG" "Add median()" "Docs: usage example" "Add mode()" "Add variance()"
 "Refactor: rename internal var" "Add stdev()" "Docs: install section" "Add percentile()"
 "Add clamp tests" "CI: add lint config" "Add range_of()" "Docs: badge" "Add zscore()"
)
for i in "${!msgs[@]}"; do
  n=$((i + 2))
  echo "- ${msgs[$i]}" >> CHANGELOG.md
  echo "def f$n(): return $n" >> extras.py
  c "$n" "${msgs[$i]}"
done

# commit 16: broken build (syntax error in utils.py) — untestable
echo "def broken(:" >> utils.py
c 16 "WIP: add utils.normalise"
# commit 17: fix the syntax error
sed -i.bak '$d' utils.py && rm -f utils.py.bak
echo "def normalise(xs): return [x / max(xs) for x in xs]" >> utils.py
c 17 "Fix utils.normalise"

# commit 18: THE BUG — hidden in a 'performance' refactor
cat > stats.py <<'PY'
def mean(xs):
    # perf: use built-in sum
    n = len(xs)
    return sum(xs) / (n + 1 if n > 1 else n)
PY
echo "def f18(): return 18" >> extras.py
c 18 "Perf: faster mean() using sum()"

msgs2=(
 "Add harmonic_mean()" "Docs: FAQ" "Add geometric_mean()" "Bump version 0.2.0"
 "Add skew()" "Docs: contributing" "Add kurtosis()" "CI: cache deps"
 "Add iqr()" "Docs: changelog tidy" "Add moving_avg()" "Release 0.3.0"
)
for i in "${!msgs2[@]}"; do
  n=$((i + 19))
  echo "- ${msgs2[$i]}" >> CHANGELOG.md
  echo "def f$n(): return $n" >> extras.py
  c "$n" "${msgs2[$i]}"
done

git tag v0.1.0 "$(git rev-list --max-parents=0 HEAD)"
echo "Created $DIR with $(git rev-list --count HEAD) commits. Tests on HEAD:"
python3 test_stats.py || true
