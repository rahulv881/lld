# Exercise: git bisect (≈ 35 min)

**Scenario:** `stats-lib` passed its tests at release `v0.1.0`. Thirty commits later,
`mean([2, 4, 6])` returns the wrong answer. Nobody knows which commit broke it.
Find it with `git bisect`, without reading the diffs first.

## Setup (1 min)
```bash
cd ~/Documents/LLD/devops
bash bisect_setup.sh            # creates ~/bisect-lab (30 commits)
cd ~/bisect-lab
python3 test_stats.py           # fails on HEAD
git log --oneline | head        # look, but don't open diffs
```

---

## Part 1 — Manual bisect (10 min)
- [ ] Before you start, say out loud: with 30 commits, about how many test runs will bisect need? Why?
- [ ] `git bisect start`
- [ ] `git bisect bad` (current HEAD is broken)
- [ ] `git bisect good v0.1.0`
- [ ] At each step, run `python3 test_stats.py` and mark `git bisect good` or `git bisect bad`
- [ ] When you land on a commit where the test **can't even run** (ImportError / SyntaxError),
      it is neither good nor bad → `git bisect skip`
- [ ] Note the first bad commit's hash and message, then: `git show <hash>`
- [ ] `git bisect log > my-bisect.log` (save the session), then `git bisect reset`

✅ Check: you landed on the culprit in roughly the number of steps you predicted.

---

## Part 2 — Automated bisect (5 min)
- [ ] Read `~/Documents/LLD/devops/test.sh`. Say what exit codes 0, 1 and 125 mean to bisect.
- [ ] Run it fully automatically:
```bash
git bisect start HEAD v0.1.0
git bisect run ~/Documents/LLD/devops/test.sh
git bisect reset
```
✅ Check: same culprit as Part 1, with zero manual steps.

---

## Part 3 — Replay and variations (10 min)
- [ ] Replay your manual session: `git bisect replay my-bisect.log` — what state are you in afterwards? Then reset.
- [ ] Force the skip case: `git bisect start HEAD v0.1.0`, then `git checkout` the commit
      "WIP: add utils.normalise" and run `test.sh` by hand. What exit code? Why must this be 125, not 1?
      (Hint: what would bisect conclude if you marked it bad?) Reset.
- [ ] Use custom terms for a non-bug hunt (e.g. "when did this get faster?"):
      `git bisect start --term-old=slow --term-new=fast` → mark with `git bisect fast` / `git bisect slow`.
      Just try the commands; reset after.
- [ ] Narrow the search to one file: `git bisect start HEAD v0.1.0 -- stats.py`
      How many steps now? Why fewer?

---

## Part 4 — Interview answers (out loud, ≤ 60 s each)
- [ ] What does `git bisect` do, and what's its complexity?
- [ ] When would you use it in production support? (Example: "a regression showed up between two releases, 200 commits apart")
- [ ] What makes a good `bisect run` script? (Deterministic, fast, exits 125 for untestable commits, doesn't modify tracked files)
- [ ] What goes wrong if the test is flaky?
- [ ] Bisect vs reading `git log -p` — when is each better?

Cleanup when done: `rm -rf ~/bisect-lab`
