---
name: critique
description: "Reviews a finished output (a document, plan, report, design, code, instructions) with critics who did not write it – errors, weaknesses, what to keep, possible additions – then the author fixes what is really wrong, and a check after the fixes makes sure it got better, not worse. One critic by default; two for important work, one of them from the other model family (GPT or Claude) when it is available; more when asked. Use when the user says 'critique', 'second opinion', 'tear this apart', 'review this before I send it', 'ask Codex too', 'until it's really good', 'תעשה ביקורת', 'תן פידבק', 'תבדוק את זה לעומק', 'עד שזה ממש טוב', or when another skill calls for it. Not for a pull request (ship), clicking through an app (verify-app), or choosing among options (architect, design)."
---

# critique

**Output:** the reviewed output with the author's fixes, and a short report. **Done when** every finding has an outcome in `triage.md`, the check after the fixes ran if anything was fixed, and the report is sent.
**Most costly mistake:** feedback that makes the output worse. Critics always find something; an author who applies all of it, every addition, every polish, every opinion, turns good work into longer, flatter work, round after round.

`<skill-dir>` is this skill's folder.

## 1. How many critics

| Signal | Critics |
|---|---|
| a review, with nothing more said | **one**, with `references/look.md` |
| important work, something that goes out to others, or a request for a second opinion or the other model | **two**, both with `references/look.md`, independent of each other: one from your model family and one from the other when it is available (step 3), otherwise two of yours |
| the user asks for a deep review | the two, **plus two lenses** from `references/lenses/`: `run` when there is something to run or use, plus `elegant`; with nothing to run, `elegant` and `holds`. Take `whole` instead of one when the request has many parts to hold the output against, `receiver` when an outsider will read it |
| "until it's really good" | rounds: read `references/rounds.md` |

Size alone does not raise the number. What the user asks for wins.

## 2. Prepare

Fix known errors first. Make a run folder outside the project, in the system's temporary folder: `critique/<yyyymmdd-hhmmss>-<name>/`. Put in it:

- `request.md`: the user's request word for word, then the full paths of the files under review. For code, the changed files and the patch.
- `decisions/`: files that hold what the user decided for this output, such as an agreed plan. Critics read them as part of what was asked. Do not write criteria for the critics: a requirement the user never set turns into findings.
- `before/`: a copy of the files under review.

From here until the triage the output does not change.

## 3. Critics

Start them all at once, each a fresh agent that sees the run folder and the output, never this conversation or what you think of the work. The prompt for each:

`Read <brief>, then <skill-dir>/references/report.md. Run folder: <run> (request.md, decisions/). Try or run things only in <run>/scratch-<name>/. Write your report to <run>/critic-<name>.md.`

When `elegant` runs, add for the general critics: `Skip the web search; the elegant critic does it.`

**The other family.** From Claude Code that is Codex, from Codex it is Claude Code. It is available when its command answers and is signed in. The output then also goes to that company, under the user's own account: for private or sensitive material, ask first. Write one prompt file with the brief, `report.md`, the request, the decisions and the output itself (a path for what is too long), ending with "Give the full report as your final message; change nothing", and run the other tool's line in the background from the folder of the output (in Bash; on Windows, Git Bash):

```
codex exec --sandbox read-only --skip-git-repo-check -o <run>/critic-codex.md - < <run>/prompt.md
claude -p < <run>/prompt.md > <run>/critic-claude.md
```

A critic that does not run is named in the report, and the review goes on with the others. **If you cannot start agents,** follow `look.md` and `report.md` yourself and say in the report that this was a self-review, not an independent one.

## 4. Decide, then fix

Read every report. For each finding look at the output yourself, not at how well the finding is argued, and write one line in `<run>/triage.md` (the same finding from two critics shares a line):

- `<critic>:<n> fixed | <what changed>`: a real **error**, or a **weakness** you can improve within what was asked, whose harm is worth the change.
- `<critic>:<n> rejected | <what you looked at and what it showed>`: not wrong when you look, or real but not worth the change. A finding that came with evidence is rejected with evidence of the same kind, not with an argument. A plausible one without evidence that a quick test can settle gets the test.
- `<critic>:<n> for the user | <question> – recommend: <answer>`: a fix that changes the direction, or a disagreement with something the user chose. Their choices stay until they answer.
- `<critic>:<n> offered | <the addition and what it gains>`: a **possible addition** never goes in by itself.

**Who decides.** When the user asked for the review and did not ask for fixes, show them the triage first, with your recommendations, and fix what they approve. When their request already says to fix, another skill called you, or nobody is there, decide by the same rules and report it.

**How to fix.** Group findings that share a cause and take the first that works: delete or narrow, restructure, edit, and only last add. You may correct and simplify on your own; you add only what the request asked for or the work fails without. Keep what the critics listed under `Keep`. If they say it has to be redone and the goal and the user's decisions stay, redo it once; if the result is not better than `before/`, put the old one back and bring both to the user.

Then rerun the output's own checks, and save the difference from `before/` as `<run>/fix.diff`. Whatever grew should trace to a line in `triage.md`.

## 5. Check after the fixes

Only if something was fixed. Your own tests are not this check: start one fresh agent with `Read <skill-dir>/references/recheck.md. Run folder: <run> (request.md, decisions/, before/, critic-*.md, triage.md, fix.diff). The fixed output: <paths>. Write <run>/recheck.md.`

Weigh its answer as you weighed the critics'. A `revert` you agree with: restore that part from `before/`. A material error you agree with: fix it, and that is the last change. Where you disagree, the user gets both versions and your reason. One check, then the user decides; do not run another review to settle it.

## 6. Report

Short, in the user's language, in this order: what changed and anything still wrong; what waits for their decision, with your recommendation; the possible additions as one offer; what the critics said is good; what you rejected and why, a line each; who reviewed (which models), what did not run, the check's verdict, and the run folder.
