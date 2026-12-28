#!/usr/bin/env python3
"""Check every path:line reference and commit hash in an explanation against the repository.

Usage: python check_refs.py <answer.md> [--root <repo>]

A reference is a token like `src/a.py:12`, `src/a.py:12-30`, `Makefile:4` or `bin/run:5`.
Each file must exist under --root (repo-relative; absolute paths are rejected) and every
line must be within the file. In a git repo, each 7-40 character hex token with a digit
and a letter must be a commit there. Exit 0 when all pass, 1 otherwise.
Passing does NOT prove the cited line says what the explanation claims.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

# A path with an extension, or with a "/", or a well-known extensionless file; optional leading "/".
PATH = r"/?(?:[\w.-]+/)*(?:[\w.-]+\.[A-Za-z0-9]+|(?:Makefile|Dockerfile|Procfile|Gemfile|Rakefile|Justfile|LICENSE)\b)|/?(?:[\w.-]+/)+[\w.-]+"
REF = re.compile(rf"(?<![\w/.-])({PATH}):(\d+)(?:[-–](\d+))?", re.ASCII)
HASH = re.compile(r"(?<![\w/.:-])(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?![\w-]|\.\w)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("answer")
    ap.add_argument("--root", default=".")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    text = Path(args.answer).read_text(encoding="utf-8")
    text = re.sub(r"([^\x00-\x7f])-", r"\1 ", text)  # Hebrew prefix + hyphen, e.g. "ב-src/a.py:3"
    refs = sorted({(m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))) for m in REF.finditer(text)})

    bad = []
    for path, start, end in refs:
        span = f"{path}:{start}{'-' + str(end) if end != start else ''}"
        if path.startswith("/"):
            bad.append(f"{span}: absolute path – cite it relative to the repo root")
            continue
        f = (root / path)
        if not f.is_file():
            hits = [str(p.relative_to(root)) for p in root.rglob(Path(path).name) if p.is_file()][:3]
            hint = f" – did you mean {', '.join(hits)}?" if hits else ""
            bad.append(f"{span}: file not found under {root}{hint}")
            continue
        n = sum(1 for _ in f.open(encoding="utf-8", errors="replace"))
        if start < 1 or end > n or start > end:
            bad.append(f"{span}: out of range (file has {n} lines)")

    hashes = sorted(set(HASH.findall(text)))
    is_git = subprocess.run(["git", "-C", str(root), "rev-parse"], capture_output=True).returncode == 0
    if is_git:
        for h in hashes:
            if subprocess.run(["git", "-C", str(root), "cat-file", "-e", f"{h}^{{commit}}"], capture_output=True).returncode:
                bad.append(f"{h}: no such commit in {root}")

    if not refs:
        print("No path:line references found. An explanation of code should cite where each claim was read.")
        return 1
    for b in bad:
        print("FAIL", b)
    checked = len(refs) + (len(hashes) if is_git else 0)
    print(f"{checked - len(bad)}/{checked} references resolve ({len(refs)} path:line, {len(hashes) if is_git else 'no git, 0'} commits).")
    print("Not proven: that each line says what the explanation claims – reopen each cited range.")
    if bad:
        print("A rejected token that is not a reference (host:port, a version, a hex id that is not a commit) can stay as it is.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
