# A hunt that one trace did not finish

Read this when tracing backward did not reach the cause, when a second fix failed, or when you continue an earlier hunt or this one may outlive the session.

## Before testing more ideas

1. List what your picture depends on (this function returns X, config loads before Y, the caller never passes null) and mark each belief verified or assumed; many wrong hypotheses are right ones tested against a wrong assumption. Code that you or the user changed recently is the first suspect. When it fails only after a restart, suspect persisted state first: config files, caches, lock files.
2. Write 3–5 ranked hypotheses before testing any; testing the first idea alone anchors on it. Each names where (file:line), the observation behind it, and a prediction about something you have not looked at yet ("if X, input Z fails too"). A prediction that restates the hypothesis tests nothing.
3. Test first the one that cuts the most remaining space, on real values, one variable per probe. Tagged logs belong at the boundaries that separate the hypotheses.
4. When evidence refutes a hypothesis, revert every change it motivated before the next probe, and record it under **Ruled out** with the evidence.

## State file

When the first hypothesis fails, or the hunt may outlive the session, copy `templates/debug-state.md` to `$(git rev-parse --git-path fix-bug)/<slug>.md` (inside `.git`, so never tracked). On resume, read it first, check that `git rev-parse HEAD` matches it, and continue from **Next**. If HEAD moved, make it fail again first and treat **Ruled out** as unverified.

## Fixes that keep failing

After a second failed fix, find the row that fits; after a third, stop and work out why before trying a fourth.

| Pattern | It means | Next |
|---|---|---|
| Hypotheses point to different subsystems | A design problem, not a local bug | Report to the user with the evidence |
| The evidence contradicts itself | Your model of the code is wrong | Re-read the path; re-check the assumptions |
| The fix works but its prediction was wrong | A symptom fix; the cause is still active | Back to step 2 of the skill |
| The fix "didn't work" | Maybe the edited code is not what ran | Confirm the build, process or cache that runs |

When a review or a failed attempt sends you back, change as little as possible and run `diff_smells` again; the fix should not grow unless a finding needs it.
