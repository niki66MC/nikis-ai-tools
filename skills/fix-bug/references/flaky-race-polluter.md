# Flaky tests, races and polluting tests

Read this when the failure is intermittent, timing-dependent, or appears only when other tests run first. A rerun, a retry, a longer timeout, a sleep, a looser assertion or a skip is never the fix: each one hides the cause and lets it come back under load. The fix lives in the code or in the test's isolation.

## Flaky: raise the failure rate first

A 1% flake cannot be debugged; a 50% one can. Before forming hypotheses:

1. Run the failing test alone N times (N ≥ 20) and record `failed/N`. Do the same on the base branch: a failure that also happens there is outside the current change.
   - pytest: `for i in $(seq 20); do pytest -x -q path/test_x.py::test_y >/dev/null 2>&1 || echo FAIL; done | grep -c FAIL`, or `pytest --count=20` with pytest-repeat
   - vitest/jest: the same shell loop around `npx vitest run path/x.test.ts` or `npx jest path/x.test.ts`
2. Raise the rate: run in parallel, add CPU load, shrink timing windows, inject a short sleep inside the suspected window behind a test-only flag.
3. Name what the verdict depends on (timing, file order, shared state, network, clock, randomness, a resource limit). "Flaky" is a symptom, never a cause.
4. Build a **forced probe**: the smallest change that makes the test fail every time for the stated cause (inject the delay, pin the order, freeze the clock, seed the RNG, exhaust the resource). Show it failing before the fix and passing after. No probe, no cause.
5. Report `failed/N` before and after the fix, with the same N.

**Timing assertions** (the test compares elapsed time with a bound): log the measured value on every run and compare distributions on base and branch under the same load. Fix the measurement (assert on the outcome, inject a clock, use a deadline) rather than raising the bound.

## Race: make it deterministic

A race is two actors touching shared state in an order nobody enforces.

1. **Timing probes:** log a monotonic timestamp (`time.perf_counter()`, `performance.now()`) and the actor id at every read and write of the shared state. A race shows as interleaved writes, or a read between another actor's check and its write.
2. **Forced interleaving:** add a pause at the suspected point in one actor (behind a test-only flag or env var) so the other runs inside the window. The bug must now appear every time; if it does not, the window is elsewhere.
3. **Concurrent-writer test:** run N ≥ 8 writers at once under the forced interleaving and assert the invariant (exactly one winner, all N applied, file intact, lock released), not the absence of an error. This becomes the regression test. A test-only hook it needs goes in commit A with the test, a no-op unless its flag is set. If no forced version is possible, give `check_red_green` a loop that fails on any failure (`--test 'for i in $(seq 20); do <cmd> || exit 1; done'`, in single quotes so your own shell does not expand it) and report `failed/N`.
   - Python: `concurrent.futures.ThreadPoolExecutor` or `multiprocessing` with a `Barrier` so all start together
   - TypeScript: `await Promise.allSettled(Array.from({length: N}, (_, i) => writer(i)))`
4. **Fix shape:** an atomic primitive: create with exclusive mode (`open(path, "x")`, `fs.open(path, "wx")`), compare-and-swap, `UPDATE … WHERE value = old`, a lock with an owner, a transaction. A check-then-act with a smaller window is still a race.

## Polluter: passes alone, fails in the suite

An earlier test leaks state the victim depends on.

1. Confirm it: the victim passes alone and fails after the tests that run before it (take the order from the runner's verbose output or CI log).
2. Bisect the earlier tests: halve the list, keep the half that still makes the victim fail, repeat until one test remains. Log the list at each step.
3. Name what leaked: an env var, the working directory, a module-level cache or singleton, a mock or spy left installed, a server or watcher still listening, a file under a shared path, a global timer, a monkeypatch without undo.
4. Fix the polluter where the state is created (teardown, `tmp_path` / `mkdtemp`, a private env, `monkeypatch` / `vi.restoreAllMocks`). A setup step added to the victim hides the leak from this victim only.
5. Report: `POLLUTER: <test> leaked <what> into <victim>; fixed by <change>`, with the bisect log.

## Waiting on a condition instead of a time

A test that sleeps a fixed time and then asserts passes on a fast machine and fails on a loaded one. Wait for the condition itself, with a deadline:

```python
def wait_for(cond, timeout=5.0, step=0.01):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if cond(): return
        time.sleep(step)
    raise TimeoutError("condition not met")
```

```ts
async function waitFor(cond: () => boolean, timeout = 5000, step = 10) {
  const end = Date.now() + timeout;
  while (Date.now() < end) { if (cond()) return; await new Promise(r => setTimeout(r, step)); }
  throw new Error("condition not met");
}
```

A fixed delay stays only when the test is about timing itself (debounce, throttle), with a comment saying why.
