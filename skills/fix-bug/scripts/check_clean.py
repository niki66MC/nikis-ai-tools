#!/usr/bin/env python3
"""Check that a fix-bug run left the repo clean.

Usage:
    python check_clean.py

Checks the whole repository, from wherever it is run.
Fails on: a debug tag (`[DEBUG-` + letters or digits + `]`) left in tracked or new files; a `fix-bug:` stash entry still in `git stash list` (the user's work not restored).
Lists (without failing) untracked files: delete the ones you created; leave the ones that were there
before you started, they are the user's.
Exit 0 = clean, 1 = something to clean up (printed), 2 = not a git repo.
"""
from __future__ import annotations

import subprocess
import sys

CACHES = ("__pycache__/", ".pytest_cache/", "node_modules/", ".mypy_cache/", ".ruff_cache/", ".vitest/")


ROOT = None


def git(*args: str) -> tuple[int, str]:
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    return r.returncode, r.stdout.strip()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # a flagged line may hold text a Windows code page lacks
    global ROOT
    code, top = git("rev-parse", "--show-toplevel")
    if code != 0:
        print("ERROR: not inside a git repository.")
        return 2
    ROOT = top

    problems = []
    _, out = git("grep", "-n", "--untracked", "-I", "-E", r"\[DEBUG-[A-Za-z0-9]+\]", "--", ".")
    if out:
        problems.append("debug instrumentation left (remove these lines):\n    " + "\n    ".join(out.splitlines()[:30]))

    _, stashes = git("stash", "list")
    left = [s for s in stashes.splitlines() if "fix-bug:" in s]
    if left:
        problems.append("the user's stashed work was not restored (references/environment.md, step 4):\n    " + "\n    ".join(left))

    _, untracked = git("ls-files", "--others", "--exclude-standard")
    stray = [f for f in untracked.splitlines()
             if f and not any(f"/{c}" in f"/{f}" for c in CACHES)]
    if stray:
        print("Untracked files (delete the ones you created; leave the user's):\n    " + "\n    ".join(stray[:30]))

    if problems:
        print("NOT CLEAN:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("CLEAN. Does not prove: that untagged debug prints were removed (search your diff for print/console.log you added).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
