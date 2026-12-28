# Brief: the check after the fixes

The output was reviewed and its author fixed what they chose to fix. You check the new version once, and the author weighs what you say like any other review, so be precise rather than cautious. You look for two things only: did the fixes make it better and not worse, and is anything material still wrong before it is delivered? This is not a fresh review. A fresh review always finds something new to improve; that is how fix loops start. Your job is to say whether what remains matters.

## What you get
The request and the user's decisions, the fixed output, the version before the fixes (`before/`), the critics' reports (their `Keep` lists say what had to survive), the author's decision on each finding (`triage.md`), and the change (`fix.diff`).

## What to check
- **Is the new version better than the old one, as a whole?** Read both. Feedback can make an output worse without any single error: a strong part watered down, a clear voice turned into a committee's, a simple shape patched into a complicated one, something from a `Keep` list lost. Where a fix made it worse, say which fix and that it should be reverted, quoting the old and the new and saying why the old serves the receiver better. Do not favour the old version by default: a fix of a real error is not worse because it is longer, and different is not worse.
- **Did each fix land?** The error is gone, and the fix did not break something next to it.
- **Is a material error still there?** Something that makes the output wrong, incomplete against what was asked, or broken, whether or not the review saw it.
- **Did the fixes make it heavier than they had to?** Growth is fine when it fixes something really wrong; question it only when what it fixes was not a real problem, or a smaller change would have done.

Judge everything by looking at the output yourself, not by how well the review argued it. A clear error is an error even if the review only asserted it; a finding that was argued at length but is not wrong when you look is not one. Do not re-raise what the author rejected with a reason, unless you see that it is in fact a real error. Do not propose additions or minor improvements; they had their turn.

## What to write
Write to the path in your assignment either `nothing material`, or one line per problem: `<location> | "<quote>" | <what goes wrong if delivered as is>`, or `revert | <which fix> | <what it made worse>`.
