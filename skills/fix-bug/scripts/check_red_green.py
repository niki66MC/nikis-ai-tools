#!/usr/bin/env python3
"""Prove a bug fix: the repro must fail at the test commit (A) and pass at the fix commit (B).

Usage:
    python check_red_green.py --test "<repro command>" [--red <A>] [--green <B>] [--expect "<symptom text>"] [--timeout 600]

Defaults: --green HEAD, --red the parent of --green.
The working tree must be clean (ignored files such as node_modules or .venv are fine and are reused).
The script checks out A, runs the command, checks out B, runs it again, and returns to where you were.
Run it from the directory the command expects (usually the repo root); the command runs there at both commits.
The command must not modify tracked files (no `npm install` that rewrites a lockfile, no snapshot updates).
The command runs in bash when bash is on PATH (Git Bash on Windows), otherwise in /bin/sh or cmd.exe.
Exit 0 = red at A and green at B. Exit 1 = not proven (the reason is printed). Exit 2 = usage or git problem.
No third-party packages; works on Windows, macOS and Linux.
"""
from __future__ import annotations

import argparse
import os
import shutil
import signal
import subprocess
import sys
import tempfile


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def run(cmd: str, timeout: int) -> tuple[int, str]:
    # A fresh bytecode cache per run: switching commits within a second can otherwise reuse a stale .pyc.
    cache = tempfile.TemporaryDirectory(prefix="pycache-")
    env = dict(os.environ, PYTHONPYCACHEPREFIX=cache.name)
    try:
        bash = shutil.which("bash")
        if bash and "system32" in bash.lower():  # WSL's bash.exe, not Git Bash
            bash = None
        args = [bash, "-c", cmd] if bash else cmd
        r = subprocess.run(args, shell=not bash, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace", env=env)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, f"TIMEOUT after {timeout}s"
    finally:
        cache.cleanup()


def tail(text: str, n: int = 15) -> str:
    return "\n".join(text.rstrip().splitlines()[-n:])


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # the repro's output may hold text a Windows code page lacks
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--test", required=True, help="the repro command, quoted")
    ap.add_argument("--green", default="HEAD", help="fix commit B (default HEAD)")
    ap.add_argument("--red", default=None, help="test commit A (default: parent of B)")
    ap.add_argument("--expect", default=None, help="plain text the red output must contain (the user's symptom)")
    ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()

    try:
        git("rev-parse", "--show-toplevel")
        if git("status", "--porcelain", "--untracked-files=no"):
            print("ERROR: tracked files have uncommitted changes. Commit or stash them first, then rerun.")
            return 2
        green = git("rev-parse", a.green)
        red = git("rev-parse", a.red) if a.red else git("rev-parse", f"{green}^")
        start = git("rev-parse", "--abbrev-ref", "HEAD")
        if start == "HEAD":
            start = git("rev-parse", "HEAD")
    except RuntimeError as e:
        print(f"ERROR: {e}")
        return 2

    print(f"(If this is interrupted, return with: git checkout {start})", flush=True)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(2))  # a killed run still goes back through `finally`
    results = {}
    try:
        for label, sha in (("RED (A)", red), ("GREEN (B)", green)):
            git("checkout", "--quiet", "--detach", sha)
            code, out = run(a.test, a.timeout)
            results[label] = (code, out)
            print(f"--- {label} {sha[:10]}: exit {code}\n{tail(out)}\n")
    except RuntimeError as e:
        print(f"ERROR: {e}")
        return 2
    finally:
        try:
            git("checkout", "--quiet", start)
        except RuntimeError as e:
            print(f"WARNING: could not return to {start}: {e}. Run `git checkout {start}` yourself.")

    red_code, red_out = results["RED (A)"]
    green_code, green_out = results["GREEN (B)"]
    problems = []
    if red_code == 0:
        problems.append("the repro PASSES at A: it does not catch the bug (or A already contains the fix).")
    if red_code == 124:
        problems.append("the repro timed out at A: a hang is not the reported symptom unless the user reported a hang.")
    if a.expect and red_code != 0 and a.expect not in red_out:
        problems.append(f"the red output does not contain the symptom text {a.expect!r}: it fails for another reason "
                        "(or the user's text differs from the red output in quoting or spacing; adjust only that).")
    if green_code != 0:
        problems.append("the repro still FAILS at B: the fix does not work (or B is not the fix commit).")

    if problems:
        print("NOT PROVEN:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("PROVEN: red at A, green at B." + ("" if a.expect else " (No --expect given: the failure reason at A was not checked.)"))
    print("Does not prove: that the fix is at the root (B must change the causal chain's first wrong link), that other behavior is intact "
          "(run the test suite of the package you changed), or that the repro matches the user's surface (compare it with the report).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
