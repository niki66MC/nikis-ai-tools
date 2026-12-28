# Regressions and slowdowns

Read this when "it worked before" or "it got slower". When a known-good state exists, let git find the commit instead of reading diffs for something that looks wrong.

## Bisect with the loop

1. Find a good commit (a release tag, last week's main, the commit before a merge) and confirm the loop passes there and fails at HEAD. If it fails at both, it is not a regression from that range.
2. Write the loop as a script that exits 0 when good, 1 when it fails with the symptom, and 125 when the commit cannot be tested (it does not build, a dependency is missing, the test fails for another reason), so bisect skips it instead of blaming it. Install dependencies inside the script when they change across the range.
   ```bash
   #!/usr/bin/env bash
   npm ci --silent >/dev/null 2>&1 || exit 125     # or: pip install -q -e . || exit 125
   out=$(npx vitest run tests/export.test.ts 2>&1) && exit 0   # the loop from step 1
   grep -qF "<symptom text>" <<<"$out" && exit 1 || exit 125
   ```
3. Keep the script outside the repo (or untracked) so checkouts do not change it, then:
   ```bash
   git bisect start <bad> <good>
   git bisect run bash /path/to/loop.sh
   d=$(git rev-parse --git-path fix-bug); mkdir -p "$d" && git bisect log > "$d/bisect.log"
   git bisect reset
   ```
4. The first bad commit is where to look, not yet the cause. Read its diff with the symptom in mind, then continue at step 2 of the skill with that commit as the main suspect. A huge commit can be bisected further by reverting its hunks one at a time.

When commits touch generated files or migrations, the range may contain commits that build but behave differently for unrelated reasons; mark those with `git bisect skip` and say so in the report.

## Slowdowns: measure before fixing

1. **Baseline, paired.** Build a timing loop for the slow path: the same input, warm-up runs discarded, then at least 7 pairs of runs, each a fresh process, alternating good and bad (A B, B A, …) so drift and warm caches hit both sides. Pin the timed runs to a core nothing else uses (`taskset -c 0` on Linux, `start /affinity 1` on Windows) and keep other work on the remaining cores: beside three busy cores a reserved core timed like an idle machine, while a shared core doubled the time. Report both medians and in how many pairs the bad side was slower: 6 or 7 of 7 is a difference (sign test, p ≤ 0.07); fewer is noise. Run the good commit against itself (A/A) first to see the noise; one sample decides nothing (a test run rejected a faster version on one A/A sample).
   - Time the slow call inside each run (`time.perf_counter()` in Python, `performance.now()` in Node) and print it; a short loop starts the runs in pair order. `timeit` and `hyperfine` time one side at a time, so they do not pair.
2. **Bisect** with a script that exits 1 when the median is over a threshold set halfway between the good and the bad medians.
3. **Profile** at the first bad commit to find the hot path: `python -m cProfile -s cumtime script.py`, `py-spy record`, `node --cpu-prof script.js`. Name the function and the line that takes the time. For a database, read the query plan (`EXPLAIN ANALYZE`).
4. **Fix and re-measure** with the same paired loop. The report gives the medians before and after, with the pair count. Commit A asserts a deterministic proxy (query count, call count, allocations, the input size where it turns quadratic); if only wall-clock time shows it, there is no commit A (`unusual-fix.md`, "No test can reach the real trigger") and the medians are the proof.

Logs are usually the wrong tool for performance: they change the timing they measure.
