## Memory
This repo carries its own memory. It is the context to rely on: you may have no chat history, skills or personal setup.

**Start.** Read the State file. Read the areas your task touches, and Decisions before you choose something that may already be decided (table below). Work in flight has a task record in `memory/tasks/` on its branch; when you continue one, compare your checkout with the branch and commit it names.

**While you work.** For work that outlives one sitting, or that others could collide with, keep one task record on your branch. First look whether one is already open for the same files (`git fetch`, then `memory/tasks/` on the other branches) and continue it. Otherwise copy `memory/tool/task.template.md` to `memory/tasks/<yyyymmdd>-<slug>.md`. Rewrite it when a step is done, a decision is made, something blocks you or you stop, so that another agent could continue from it alone: where the task stands, not how the conversation went. What another session needs (a plan, notes, a script) goes on the branch too, not only on one computer; the record names a secret or a file too large for git by where it is kept, with `stays local: <why>` on that line. When you stop, commit, and push your branch if the user's rules allow it.

**What is true.** A claim that something works says `verified: <command and result, at which commit>` or `not verified: <what would check it>`. The owner's latest decision sets the direction; the code and tests say what is implemented. Where they differ, write the gap down.

**Finishing.** Give each fact that outlives the task one home. A decision the owner made goes to the Decisions file when it is project-wide and to the area's file when it is about one area, as one line: `- <date> | <decision> | why: <reason> | by: <who> | source: <commit, PR or document>`; a line that replaces an older one deletes it and ends `| replaces: <what it replaced>`. How an area works now goes to its file. Change the State file only if the stage, what works or what is next changed. Then delete the task record in the same change; if the task goes on after it, give the record the header line `Stays open: <why>` instead. Before you open or update a pull request, run `python memory/tool/memory.py check --base origin/<default branch>` (`python3` where that is the name) and act on what it prints.

**Never in this repo:** secrets (write where one is kept), personal data, raw chat logs.

| What | Read when | File |
|---|---|---|
| State | always, first | `memory/STATE.md` |
| Decisions | before choosing something project-wide | `memory/decisions.md` |
