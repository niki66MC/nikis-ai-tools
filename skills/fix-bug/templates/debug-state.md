<!-- State file for a fix-bug hunt: $(git rev-parse --git-path fix-bug)/<slug>.md, inside .git so it is never tracked.
Rewrite the header and "Now" at every step; Symptoms are written once; "Ruled out" and "Evidence" are only appended.
On resume: read this file first, check HEAD, continue from Next. -->

# <slug>
Request: "<the user's words, verbatim>"
Status: loop / cause / fix / prove / done / blocked | HEAD: <sha> | Branch: <name> | Updated: <time from `date`>

## Symptoms
Expected: <...>
Actual: <...>
Error: <exact text, redacted>
Repro: `<the loop command>` (<red/green, failure rate if flaky>)

## Now
Hypothesis: <what is being tested>
Probe: <how>
If true: <what you expect to see>
Next: <the exact next action, written for a reader who remembers nothing>

## Ruled out
- <hypothesis> | <evidence that killed it> | <time>

## Evidence
- <time> | <what was checked> | <what was found> | <what it means>

## Result
Cause: <chain with file:line, when known>
Commits: A <sha> (test), B <sha> (fix)
