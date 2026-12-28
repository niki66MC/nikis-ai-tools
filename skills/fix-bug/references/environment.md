# Environment and uncommitted work

Read this when the bug shows in one environment and not another, or when `git status` shows uncommitted changes.

## Check the environment before tracing code

Each of these is a frequent false lead. Check the ones that could reach the failing behavior:

- the branch and HEAD you think you are on (`git rev-parse --abbrev-ref HEAD`, `git rev-parse HEAD`)
- dependencies installed and current (stale `node_modules`, a venv built for another branch, a lockfile that changed)
- the runtime version that is actually active (`python --version`, `node --version` against `.nvmrc`, `.python-version`, `pyproject.toml`, `package.json` engines)
- environment variables present and non-empty: print names and SET/UNSET, never values
- stale build output (`dist/`, `build/`, `.next/`, `__pycache__`, compiled binaries from another branch)
- local services the code needs (database, cache, queue) running, at the expected version, with the expected data

**Works here, fails there:** list every difference between the two environments (versions, env vars, config files, data, OS, file paths, case sensitivity, line endings, timezone, locale) and change them one at a time until the failure moves.

**Before restarting a running service**, record how it was started (`ps -o command= -p <pid>` on Linux/macOS, `Get-CimInstance Win32_Process -Filter "ProcessId=<pid>" | Select CommandLine` on Windows). A service restarted with a different command or environment is a new bug.

## Uncommitted work is a suspect

When `git status` shows changes you did not make, the most common reason someone is debugging at all is their own in-progress edit. When the changed files could reach the failing behavior, test that first, ideally before you add any repro file:

1. Say that you are going to stash, then: `git stash push -u -m "fix-bug: repro without WIP"`. The `-u` matters: without it, untracked files stay and the tree only looks clean. If you already wrote repro files, keep them out of the stash: append `-- . ':(exclude)<repro path>'`.
2. If git printed `No local changes to save`, nothing was stashed. Do not pop anything, and do not report the tree as restored. If the command failed, the user's work may be in the tree, in a new stash entry, or split between them (a file another program holds open does this): skip the steps below, pop and delete nothing, and show the user the error with `git status --short` and `git stash list`.
3. Otherwise note the id of the entry it created (`git stash list --format='%H %gd %gs'`, the top line) and run the repro.
4. Delete the untracked files the repro made (`git clean -nd` lists what is there, folders such as `__pycache__/` included). Keep your excluded repro files, and leave and mention any file you cannot account for. Then restore that exact entry right away, whatever the result: find the position its id has now in the same list, and `git stash pop --index 'stash@{N}'` (the quotes keep PowerShell from reading `@{`). Never a bare `pop`: something else may have pushed a stash meanwhile. `--index` brings staged work back staged.
5. If the pop reports conflicts, show the user the conflict output and the stash ref, and resolve nothing in their work yourself.

Both results are evidence. If the failure disappears, the user's own edit causes it: report that, with the line responsible, and do not commit their work as part of a fix. If it persists, the uncommitted work is ruled out and you trace committed code.
