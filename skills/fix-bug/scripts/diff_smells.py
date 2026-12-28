#!/usr/bin/env python3
"""Flag the tricks that turn a test green without fixing anything, and report the diff size.

Usage:
    python diff_smells.py [<start>..HEAD]     (default: HEAD~1..HEAD; give the commit you started from,
                                              so the regression test in commit A is included)
    git diff | python diff_smells.py -        (a diff on stdin)

Checks added test lines (skipped tests, waits, retries, weaker assertions, removed assertions) and any
added line that silences a checker (type: ignore, noqa, ts-ignore, eslint-disable). Whether the fix is
at the root is not a pattern: it is whether the fix changes the causal chain's first wrong link.
Exit 0 = nothing flagged, 1 = flags or unscanned test files printed, 2 = git problem.
Patterns exist for Python and TypeScript/JavaScript tests; test files in other languages are listed as
not scanned. No third-party packages.
"""
from __future__ import annotations

import re
import subprocess
import sys

TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|spec)/|(^|/)test_[^/]*\.py$|_(test|spec)\.\w+$|Tests?\.\w+$|\.(test|spec)\.\w+$")
CODE_PATH = re.compile(r"\.(py|[cm]?[jt]sx?)$")
NOT_CODE = re.compile(r"\.(md|txt|rst|json|ya?ml|toml|ini|cfg|csv|tsv|lock|snap|svg|png|jpe?g|gif|ico|pdf)$|(^|/)\.gitignore$", re.I)

# (regex on an added line, label, why it is a symptom fix)
SOURCE_PATTERNS = [
    (r"#\s*type:\s*ignore|#\s*noqa|@ts-ignore|@ts-expect-error|\bas any\b|eslint-disable", "suppressed check",
     "silences the tool that saw the problem"),
]
TEST_PATTERNS = [
    (r"\.(skip|todo)\s*\(|\b(xit|xtest|xdescribe)\s*\(|@pytest\.mark\.(skip|xfail)|@unittest\.(skip|expectedFailure)",
     "skipped test", "a skipped test cannot catch the bug again"),
    (r"\b(time\.sleep|asyncio\.sleep)\s*\(|\bsetTimeout\s*\(|\bsleep\s*\(", "wait in test",
     "wait for the condition with a deadline instead (references/flaky-race-polluter.md)"),
    (r"\b(retry|retries|flaky|rerun)\b", "test retry", "a retried test hides the flake instead of its cause"),
    (r"toBeTruthy\(\)|toBeDefined\(\)|toBeCloseTo\(|pytest\.approx\(|assertAlmostEqual|toMatchObject\(", "weaker assertion",
     "check it still pins the exact symptom"),
]
ASSERT = re.compile(r"\bassert\b|\bexpect\s*\(|\bassert\w*\s*\(|self\.assert")


def read_diff(argv: list[str]) -> str:
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    if argv and argv[0] == "-":
        return sys.stdin.read()
    rng = argv[0] if argv else "HEAD~1..HEAD"
    r = subprocess.run(["git", "diff", "--no-color", "-U0", rng], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(f"ERROR: git diff {rng} failed: {r.stderr.strip()}")
        sys.exit(2)
    return r.stdout


def main() -> int:
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")  # the diff may hold text a Windows code page lacks
    sys.stdout.reconfigure(encoding="utf-8")
    diff = read_diff(sys.argv[1:])
    flags, stats = [], {"src_add": 0, "src_del": 0, "test_add": 0, "test_del": 0}
    files: set[str] = set()
    unscanned: set[str] = set()
    path, is_test, line_no, old_path = None, False, 0, None
    removed_asserts: list[str] = []
    added_asserts = 0

    for raw in diff.splitlines():
        if raw.startswith("--- "):
            p = raw[4:].strip()
            old_path = None if p == "/dev/null" else re.sub(r"^a/", "", p)
            continue
        if raw.startswith("+++ "):
            p = raw[4:].strip()
            path = old_path if p == "/dev/null" else re.sub(r"^b/", "", p)
            is_test = bool(path and TEST_PATH.search(path))
            if path:
                files.add(path)
            continue
        if raw.startswith("diff ") or raw.startswith("index "):
            continue
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", raw)
        if m:
            line_no = int(m.group(1))
            continue
        if not path or not CODE_PATH.search(path):
            if path and is_test and raw[:1] in "+-" and not NOT_CODE.search(path):
                unscanned.add(path)
            if raw.startswith("+"):
                line_no += 1
            continue
        kind = "test" if is_test else "src"
        if raw.startswith("+"):
            text = raw[1:]
            stats[f"{kind}_add"] += 1
            if is_test and ASSERT.search(text):
                added_asserts += 1
            for rx, label, why in (TEST_PATTERNS + SOURCE_PATTERNS if is_test else SOURCE_PATTERNS):
                if re.search(rx, text):
                    flags.append((path, line_no, label, why, text.strip()))
                    break
            line_no += 1
        elif raw.startswith("-"):
            stats[f"{kind}_del"] += 1
            if is_test and ASSERT.search(raw[1:]):
                removed_asserts.append(f"{path}: {raw[1:].strip()}")

    if len(removed_asserts) > added_asserts:
        for r in removed_asserts:
            flags.append((r.split(":")[0], 0, "removed assertion", "the test now checks less than before", r.split(": ", 1)[1]))

    print(f"Diff size: {len(files)} files; source +{stats['src_add']} -{stats['src_del']}; "
          f"tests +{stats['test_add']} -{stats['test_del']}")
    if unscanned:
        print("Test files not scanned (no patterns for this language; read these hunks yourself): "
              + ", ".join(sorted(unscanned)))
    if not flags:
        if unscanned:
            return 1
        print("No test-side tricks found.")
        print("Does not prove the fix is at the root: that is whether B changes the chain's first wrong link, "
              "and whether the nearby input now passes.")
        return 0
    print(f"{len(flags)} flag(s). For each: undo it, or say in the report why it is needed.")
    for path, ln, label, why, text in flags:
        loc = f"{path}:{ln}" if ln else path
        print(f"  - {loc}  [{label}] {why}\n      {text[:140]}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
