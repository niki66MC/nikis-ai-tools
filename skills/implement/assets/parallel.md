# Parallel tasks

1. **One checkout per task,** from the current commit: `git worktree add .worktrees/<T> -b impl/<slug>-<T> HEAD`. Copy in the plan and spec if they are not committed.
2. **Tests first.** When the task covers an AC, a fresh agent writes its tests in that checkout, from `test-writer.md`.
3. **Then one agent per task writes the code** in the same checkout. Give it the task block, the path of the spec, steps 2 to 5 of "Each task" and the path of `references/wrong-test.md`. It commits on its own branch, leaves progress.md and TASKS.md alone, and returns the branch, the first test it saw fail and how, and any `- T<n>: Ruling: …` lines.
4. **Bring them in, in plan order,** in the main checkout: `git merge --squash <task branch>`, add its rulings to progress.md, then `I done <TASKS.md> T<n> --red "<its line>"`. So there is still one commit per task, and the suite runs on the combined code. Resolve a conflict first, or run that task again on its own.
5. **Clean up:** `git worktree remove .worktrees/<T>` and `git branch -D impl/<slug>-<T>` for each task.
