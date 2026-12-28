---
name: implement
description: "Carries an agreed plan, usually TASKS.md from architect, to working code, task by task, on its own branch: each task test-first, closed only when a script has run its done check and the whole suite, one commit per task, and a progress.md that lets any later session continue without redoing work. Use whenever there is a plan to execute – 'implement the plan', 'build it from TASKS.md', 'continue where we stopped', 'תממש את TASKS.md', 'תבצע את התוכנית', 'תמשיך לממש מאיפה שעצרנו' – or architect hands one over. Not for designing how to build it (architect), a bug outside the plan (fix-bug), or opening the PR (ship)."
---

# implement

**Output:** a branch with one `T<n>: <title>` commit per task, each with its tests, and `progress.md` next to TASKS.md. **Done when** `impl.py status` exits 0 (every task done, the suite green at HEAD) and the report is sent.
**Most costly mistake:** trusting memory over disk. A session that lost its place redoes finished tasks, and a task called done without a command run is the bug someone finds later. Ask `impl.py`, which reads progress.md and git and records a task only after running its checks itself.

`I` stands for `python3 <skill-dir>/scripts/impl.py` (`python` on Windows). Commands run from the repo root; the script's messages say what to fix.

## 1. Start or resume

- **progress.md exists next to the plan** (look in the other worktrees too): `I next <TASKS.md>` prints what is done, the next task and any uncommitted files. Those are an interrupted task; read them before writing more.
- **The plan** is TASKS.md in architect's format: `## T<n>: <title>` with the lines `Depends on:`, `Covers:`, `Files:`, `Interfaces:` and `Done when:`, the last with its check command in backticks. Turn any other plan into that format once, in `docs/plan/<slug>/TASKS.md`, and go on. Read the spec or design it names: the spec has the last word. No plan yet, or an open design question → `architect` first.
- **A branch of its own.** Work on a branch made for this plan. If the user's checkout holds other work, use a worktree: `git worktree add .worktrees/<slug> -b impl/<slug> HEAD`, with `.worktrees/` in `.git/info/exclude`, and copy an uncommitted plan into it. The script refuses the default branch.
- `I start <TASKS.md> --suite "<full test command>"` checks the plan, runs the suite once and writes progress.md. If the suite is already red, start again with a command that leaves those failures out and note them in progress.md. No tests yet: leave `--suite` out and pass it at the first `done`.

## 2. Each task

`I next` prints it. Then:

1. **Tests from someone who does not write the code,** when the task covers an acceptance criterion (an `AC` id) and you can start agents: a fresh agent writes them first, from `assets/test-writer.md` filled in. They fail until your code works.
2. **One behaviour at a time.** For each behaviour the tests do not cover yet, write a test through the interface its caller uses, with an expected value from the spec or worked out by hand, never copied from what the code printed. See it fail for the expected reason, then write the least code that makes it pass. Use a real throwaway database, files and modules; stand in only for what is outside the machine, or a failure you cannot cause. Name the AC id in its test: `done` looks for it.
3. **Good code here** is the smallest change that does the task, in the repo's own style, that stops with a clear message when something is wrong instead of hiding it.
4. **Library calls come from the installed version, not memory.** Before using an API the repo does not already use, read it in the installed package or that version's docs.
5. **When the plan is wrong,** make the smallest change that still meets the spec, write `- T<n>: Ruling: <what you did> – <why> – <cost if wrong>` under Rulings in progress.md, and go on. Something broken outside the task goes under "Found, not in the plan", not into the diff.
6. **Close it:** `I done <TASKS.md> T<n> --red "<first test> – <how it failed>"` (nothing to test: `--red "none – <why>"`). It runs the task's checks and the suite, and only when all pass does it write the progress line and commit. Add `--trailer "<line>"` for lines your commits must end with. On a failure nothing is recorded: find the cause.

- A red test that you think is itself wrong: read `references/wrong-test.md` before you touch it.
- A task too big for one sitting: split it in TASKS.md, the parts taking the next free numbers, with a ruling.
- `I next` prints `Parallel:` when three or more ready tasks share no file. With agents available, `assets/parallel.md` says how to run them side by side; one at a time is also fine.

Stop for the user only before something irreversible or visible to others (a push to a shared branch, a deployment, deleting data), or when the plan is so broken that every way on is a guess.

## 3. Finish

1. Read the whole diff from the Base in progress.md once and simplify what can go; commit that on its own. Then run `I status <TASKS.md>` on the final clean commit. It must exit 0, and every "not implemented" it lists needs a reason.
2. Try the result as its user would, with the project's `verify-<app>` skill when it has one.
3. The code review belongs to `ship`, on the PR. If there will be no PR, have one fresh agent review the diff against the spec now, and fix what is really wrong, test first.
4. **Report** in the user's language, short: the branch, the tasks done, the last suite result, every ruling with its cost if wrong, what you found outside the plan, and what was not checked. Next step: `ship`, with the paths of the spec and TASKS.md and the rulings for its reviewer.
