# Explore: exploratory QA

Find bugs nobody listed, and report each so that `fix-bug` can reproduce it from the steps alone. You drive the app through `verify-<app>`.

## 1. Charters

Write the charters into the Charters section of `bugs.md` before probing: one line per behaviour worth attacking. Take them from what the user named; else, on a feature branch, from what the diff against the base branch touched and what sits next to it; else from the feature map, core flows first. Before the first round of a find-fix-recheck loop, propose its bar to the user, who approves or changes it while round 1 runs (writing one is hard for them): the severity that blocks (for example, no medium or worse) and how many rounds, fitted to the goal – higher when they want the best possible, as in a competition; unattended, take your proposal and log it. The loop ends when the bar holds, the rounds run out, or a round finds about as much as the one before. A run after fixes charters only the fixed bugs and what sits next to them: the first broad sweep already covered the rest, and repeat full sweeps found mostly minor issues at about 11 times the cost per issue. Slow gates (a full Check, speed, accessibility, a screenshot gallery) run once, on the head that is ready to ship, not after every fix. Budget: about 30 probes or 20 minutes unless the user gave one; what the budget did not reach goes under "Not probed".

## 2. Probe

Each probe is one action with an expectation written before it runs. Start each charter with the happy path, so you know a failure is the input's fault and not the setup's. Then the cases this app's inputs invite – pick by the input, not the whole list:

| Input or flow | Probes |
|---|---|
| Text | empty, whitespace only, very long, unicode / RTL / emoji, quotes and `<b>html</b>` (rendered or escaped?), leading/trailing spaces |
| Numbers | 0, negative, huge, non-numeric, decimal comma |
| Files | missing, empty, header only, wrong encoding / BOM, a value of the wrong type in one row |
| Each documented rule | break only that rule, keep everything else valid: is it rejected, with the right message or status, and nothing stored? |
| CLI | exit code, stdout vs stderr, a traceback where a message belongs, unknown flag |
| State | do it twice (double submit), undo, reload, restart, back button, two tabs |
| Web | console errors after each action, broken links, the page at 375 px wide |
| Access | missing / wrong identity, someone else's record, when the app has users |

A surprise is a lead: follow it with the next probe instead of moving down the table.

## 3. Confirm before reporting

- **Replay** the exact steps from the baseline state at least twice; a bug that does not replay goes under "Seen once" with what you saw, not in the list.
- **Minimise** to the shortest steps that still fail.
- **One bug per cause:** the same crash from two inputs is one entry with both inputs.
- **Expected comes from somewhere:** the README, the UI's own text, the app's behaviour elsewhere, or a reasonable user. A behaviour you merely dislike is not a bug; put it under "Questions" for the user.

## 4. Severity

- **critical** – data lost or exposed, a security hole (executed user HTML counts), the core flow unusable.
- **high** – a main feature fails or crashes on input a normal user gives. A crash or traceback on such input is at least high.
- **medium** – wrong result or ugly failure on unusual input, with a workaround.
- **low** – cosmetic, wording.

## 5. Hand over

Write `bugs.md` from `assets/bugs.md`, highest severity first. A bug in a feature the map does not cover is also a gap in the map: say so in the reply.
