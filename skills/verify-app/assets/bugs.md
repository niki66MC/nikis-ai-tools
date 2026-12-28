<!-- Explore-mode bug list. Fixed: the H2 headings, `## B<n> [severity] …` per bug, and the field labels. Highest severity first. Delete this comment. -->
# bugs: <app> @ <git short sha> – <date>

## Charters
- <behaviour> – <what it promises> – <risk> – <entry point>

Not probed: <what and why>

## B1 [critical|high|medium|low] <what breaks, in the user's words>
Steps (from the baseline; full commands, crafted inputs in a fresh temp dir, so they run when pasted):
1. `<exact command or action>`
Expected: <what the README, the UI or common sense promises>
Actual: <what happened – exit code, message, screen>
Replayed: <n> times from the baseline, same result[ – for <which inputs>, when the entry lists several]
Evidence: <path>
→ fix-bug

## Seen once
- <what happened, steps tried, why it did not replay> | none

## Questions
- <behaviour that may be intended – what you saw, what you would expect> | none
