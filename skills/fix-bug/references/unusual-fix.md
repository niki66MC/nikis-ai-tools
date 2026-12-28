# Fixes that do not fit the usual two commits

## No test can reach the real trigger

Skip the shallow test: a test that cannot fail on this bug gives false confidence. Put the repro (the command, and the script itself when it is short) in commit B's message, and say in the report that no test reaches the trigger. `check_red_green` then takes `--red <the commit before the fix>`, with the repro file kept uncommitted until it has run.

## The cause is inside a dependency

The fix is a version pin or upgrade, or a workaround at the first call site (a legitimate guard), with the upstream issue linked in B's message.

## The operation is destructive

A delete, an overwrite or a payment may keep a guard at the operation itself as well, once whatever produced the bad state is fixed. Say in the report why the guard stays.

## Someone else's uncommitted work blocks the check

`check_red_green` needs a clean tree. Stash the other work around that check only, and restore it before `check_clean`, as `references/environment.md` describes.
