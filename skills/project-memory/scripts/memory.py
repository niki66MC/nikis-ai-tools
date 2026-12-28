#!/usr/bin/env python3
"""Project memory in git: check that a repo's memory will load, and warn where it was left behind.

A repo carries this file as memory/tool/memory.py, with task.template.md beside it; the project-memory skill
keeps the source and refreshes the copy. Standard library and git only. Run it anywhere inside the repo:

  python memory/tool/memory.py check [--base <ref>]

ERROR lines are what would make an agent silently miss the memory: they exit 1. WARN lines are reminders
(exit 0): a rule that blocks gets satisfied with empty updates, which is worse than no rule. Without --base, a last
TIDY line says when enough records were left behind to have the memory tidied.
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

AGENTS_MAX_BYTES = 20 * 1024        # Codex cuts the whole instruction chain at 32 KiB; the global file keeps the rest
STATUSES = ("working", "blocked", "paused", "done")
TASKS_DIR = "memory/tasks"
AREAS_DIR = "memory/areas"
NOT_MEMORY = ("memory/reference/", "memory/tool/", TASKS_DIR + "/")  # frozen copies, the tool, work in flight
NEUTRAL = {"AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md"}  # instructions: neither code nor memory for --base
IMPORTS = {"CLAUDE.md": r"(\./)?AGENTS\.md", ".claude/CLAUDE.md": r"\.\./AGENTS\.md"}  # resolved from the importing file
TICKED = re.compile(r"`([^`\s]+)`")
FENCE = re.compile(r"^```.*?^```[^\n]*$", re.M | re.S)
INLINE = re.compile(r"`[^`\n]*`")
PLACEHOLDER = re.compile(r"<[^>]*>")
DECISION = re.compile(r"^\s*- \d{4}-\d{2}-\d{2} \|")
# A path on one machine: home-relative, an absolute home or temp folder, a Windows drive. Not a URL (`https:` has a
# letter before its colon) and not `~5 min`.
LOCAL_PATH = re.compile(r"(?<![\w~])(?:~|\$HOME|%USERPROFILE%)[/\\]|(?<![\w.:/])/(?:home|Users|tmp)/"
                        r"|(?<![\w:/])[A-Za-z]:[/\\](?!/)")
STAYS_LOCAL = re.compile(r"stays local", re.I)
STAYS_OPEN = re.compile(r"^Stays open:[ \t]*\S", re.M)

TIDY_AT = 3             # records left behind; fewer are settled by whoever meets them
STALE_DAYS = 7          # a `working` record is rewritten at each milestone, so a week of silence means it was left


@dataclass
class Problem:
    path: str          # repo-relative, with :line when there is one
    message: str


def memory_table(repo: Path) -> list[tuple[str, list[str]]]:
    """(what, backticked files) for each row of the table in AGENTS.md's Memory section."""
    text = (repo / "AGENTS.md").read_text(encoding="utf-8", errors="replace")
    section = re.search(r"^(#{1,6}) Memory\s*$(.*?)(?=^#{1,6} |\Z)", text, re.M | re.S)
    if not section:
        return []
    rows = [line for line in section.group(2).splitlines() if line.lstrip().startswith("|")]
    out = []
    for line in rows[2:]:                                   # header and separator first
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        out.append((cells[0], TICKED.findall(cells[-1])))
    return out


def _pattern(token: str) -> str:
    return PLACEHOLDER.sub("*", token).rstrip("/")


def _exists(repo: Path, token: str) -> bool:
    pattern = _pattern(token)
    return any(True for _ in repo.glob(pattern)) if "*" in pattern else (repo / pattern).exists()


def _named(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, p) or path.startswith(p + "/") for p in patterns)


def _imports_agents(name: str, text: str) -> bool:
    """Claude Code imports `@path` outside code, resolved from the importing file's folder."""
    return re.search(rf"(?<!\S)@{IMPORTS[name]}(?!\S)", INLINE.sub("", FENCE.sub("", text))) is not None


def check_loading(repo: Path) -> list[Problem]:
    """Errors: AGENTS.md missing or over the size limit, CLAUDE.md that does not import it, no Memory table or no
    State row, a table row whose file is missing, a file under memory/areas/ that no row names."""
    agents = repo / "AGENTS.md"
    if not agents.is_file():
        return [Problem("AGENTS.md", "missing: no agent will find the memory")]
    problems = []
    size = agents.stat().st_size
    if size > AGENTS_MAX_BYTES:
        problems.append(Problem("AGENTS.md", f"{size:,} bytes, over {AGENTS_MAX_BYTES:,}: Codex may cut it; move detail into memory files"))
    claude = {n: (repo / n).read_text(encoding="utf-8", errors="replace") for n in IMPORTS if (repo / n).is_file()}
    if claude and not any(_imports_agents(n, t) for n, t in claude.items()):
        name = next(iter(claude))
        line = "@AGENTS.md" if name == "CLAUDE.md" else "@../AGENTS.md"
        problems.append(Problem(name, f"does not import AGENTS.md (add the line `{line}`): Claude Code reads it instead"))
    rows = memory_table(repo)
    if not rows:
        problems.append(Problem("AGENTS.md", "no table under a `## Memory` heading: agents have no map of the memory"))
    elif not any(what.lower() == "state" for what, _ in rows):
        problems.append(Problem("AGENTS.md", "the Memory table has no State row, and agents are told to read it first"))
    for what, files in rows:
        if not files:
            problems.append(Problem("AGENTS.md", f"Memory row '{what}' names no `file`"))
        for token in files:
            if not _exists(repo, token):
                problems.append(Problem("AGENTS.md", f"Memory row '{what}' names `{token}`, which does not exist"))
    named = [_pattern(t) for _, files in rows for t in files]
    for area in sorted((repo / AREAS_DIR).rglob("*.md")):
        rel = area.relative_to(repo).as_posix()
        if not _named(rel, named):
            problems.append(Problem(rel, "no row of the Memory table names it, so no agent will read it"))
    return problems


def _path_like(repo: Path, token: str) -> bool:
    """A file or folder of this repo, not a branch, command, URL or path kept elsewhere on purpose: it has a slash,
    a file extension or trailing slash, and its first folder exists here (`claude/project-thread-x` is a branch;
    `src/manual.md`, with no src/ here, lives elsewhere; `memory/STATE.md` is a path). memory/tasks/ is left out:
    it exists only while a branch has work in flight."""
    if PLACEHOLDER.search(token) or "/" not in token.rstrip("/") or "://" in token or token.startswith(TASKS_DIR):
        return False
    if any(c in token for c in "\\~$%*?") or token.startswith(("/", "-", "@", "archive:")) or re.match(r"^[A-Za-z]:", token):
        return False
    if not (repo / token.split("/")[0]).is_dir():
        return False
    return token.endswith("/") or re.search(r"\.[A-Za-z0-9]{1,8}$", token) is not None


def _memory_files(repo: Path) -> list[Path]:
    """The files under memory/ but its reference copies and tool, and the files the table names outside it (an
    existing DECISIONS.md); placeholder rows are left out. Not AGENTS.md: its rows are
    check_loading's, and its prose names many things that are not files."""
    if not (repo / "AGENTS.md").is_file():
        return []
    files = set()
    files.update(f for f in (repo / "memory").rglob("*.md") if not f.relative_to(repo).as_posix().startswith(NOT_MEMORY[:2]))
    for _, tokens in memory_table(repo):
        files.update(repo / t for t in tokens if not PLACEHOLDER.search(t) and (repo / t).is_file())
    return sorted(files)


def _check_task(rel: str, text: str) -> list[Problem]:
    """A record may be short (header, Goal, Next and a pointer to a detailed file), so only those are required."""
    problems = []
    present = set(re.findall(r"^## (.+?)\s*$", text, re.M))
    for heading in ("Goal", "Next"):
        if heading not in present:
            problems.append(Problem(rel, f"task record lacks '## {heading}'"))
    for field in ("Who", "Status", "State"):
        if not re.search(rf"^{field}:[ \t]*\S", text, re.M):
            problems.append(Problem(rel, f"task record has no '{field}:' line with a value"))
    status = re.search(r"^Status:[ \t]*(\S+)", text, re.M)
    if status and status.group(1) not in STATUSES:
        problems.append(Problem(rel, f"Status '{status.group(1)}' is not one of {', '.join(STATUSES)}"))
    if re.search(r"^Machine:[ \t]*\S", text, re.M):
        return problems                                 # a task about one machine's own setup names its paths freely
    for n, line in enumerate(text.splitlines(), 1):
        if LOCAL_PATH.search(line) and not STAYS_LOCAL.search(line):
            problems.append(Problem(f"{rel}:{n}", "points to a machine-local path, which another machine cannot open: move "
                                                  "what a later session needs onto the branch, or say on this line why it "
                                                  "stays local (`stays local: <why>`)"))
    return problems


def _git(repo: Path, *args: str) -> list[str]:
    p = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    if p.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip()}")
    return [line for line in p.stdout.split("\0" if "-z" in args else "\n") if line]


def _base_warnings(repo: Path, base: str) -> list[Problem]:
    since = _git(repo, "merge-base", base, "HEAD")[0]
    untracked = _git(repo, "ls-files", "-z", "--others", "--exclude-standard")
    changed = set(_git(repo, "diff", "-z", "--name-only", since)) | set(untracked)
    added = set(_git(repo, "diff", "-z", "--name-only", "--diff-filter=A", since, "--", TASKS_DIR)) | {
        f for f in untracked if f.startswith(TASKS_DIR + "/")}
    tables = [_pattern(t) for _, files in (memory_table(repo) if (repo / "AGENTS.md").is_file() else []) for t in files]

    def is_memory(f: str) -> bool:      # a state, decisions or area file
        return not f.startswith(NOT_MEMORY) and (f.startswith("memory/") or _named(f, tables))

    problems = []
    code = sorted(f for f in changed if f not in NEUTRAL and not f.startswith("memory/") and not is_memory(f))
    if code and not any(is_memory(f) for f in changed):
        problems.append(Problem(".", f"{len(code)} file(s) changed since {base} (e.g. {code[0]}) and no state, decisions "
                                     "or area file did: if what is true, what works or what is next changed, update them"))
    for f in sorted(added):
        if (repo / f).exists() and not STAYS_OPEN.search((repo / f).read_text(encoding="utf-8", errors="replace")):
            problems.append(Problem(f, "task record added on this branch is still here: give its lasting facts a home and "
                                       "delete it in the pull request that finishes the task, or add the "
                                       "header line `Stays open: <why>`"))
    return problems


def check_warnings(repo: Path, base: str | None) -> list[Problem]:
    """Warnings: a backticked path of this repo, in a memory file, that does not exist, a decision line under memory/
    without why: and by: (files elsewhere keep their own format), a task
    record without Goal, Next or its header lines; with a base, code changed but no state, decisions or area file
    did, and a task record this branch added is still present without a `Stays open: <why>` line."""
    problems = []
    for f in _memory_files(repo):
        rel = f.relative_to(repo).as_posix()
        text = f.read_text(encoding="utf-8", errors="replace")
        seen = set()
        for token in TICKED.findall(FENCE.sub("", text)):
            path = re.sub(r":\d+(-\d+)?$", "", token)
            if path in seen or not _path_like(repo, path):
                continue
            seen.add(path)
            if not ((repo / path).exists() or (f.parent / path).exists()):
                problems.append(Problem(rel, f"`{path}` does not exist in this repo"))
        for n, line in enumerate(text.splitlines(), 1):
            if rel.startswith("memory/") and DECISION.match(line) and not ("why:" in line and "by:" in line):
                problems.append(Problem(f"{rel}:{n}", "decision line without `why:` and `by:`"))
        if rel.startswith(TASKS_DIR + "/"):
            problems.extend(_check_task(rel, text))
    if base:
        problems.extend(_base_warnings(repo, base))
    return problems


def tidy_due(records: dict[str, str]) -> str | None:
    """One line when TIDY_AT of these task records (name -> text) were left behind: finished but still here, or `working` and not
    rewritten for STALE_DAYS. A tidy settles each (deleted, rewritten, or `Stays open: <why>`), so it is quiet after one.
    The warnings and the length of the decisions file are not counted: some of both stay after a good tidy."""
    finished, stale = [], []
    for name, text in sorted(records.items()):
        status = re.search(r"^Status:[ \t]*(\w+)", text, re.M)
        written = re.search(r"^Written:.*?(\d{4}-\d{2}-\d{2})", text, re.M)
        if not status or STAYS_OPEN.search(text):
            continue
        if status.group(1) == "done":
            finished.append(name)
        elif status.group(1) == "working" and written and written.group(1) < str(date.today() - timedelta(days=STALE_DAYS)):
            stale.append(name)
    if len(finished) + len(stale) < TIDY_AT:
        return None
    found = [f"{len(names)} {what} ({', '.join(names)})" for names, what in (
        (finished, "finished but still in memory/tasks/"), (stale, f"'working' but not updated for over {STALE_DAYS} days")) if names]
    return f"TIDY due. Task records left behind: {'; '.join(found)}. The project-memory skill, section 3, says how."


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")       # a Windows console must not crash on a Hebrew row name
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check", help="exit 1 only when the memory would not load; everything else is a warning")
    p.add_argument("--base", help="the branch this work will merge into, e.g. origin/main")
    args = parser.parse_args(argv)
    try:
        repo = Path(_git(Path.cwd(), "rev-parse", "--show-toplevel")[0])
    except (RuntimeError, IndexError):
        repo = Path.cwd()
    errors = check_loading(repo)
    try:
        warnings = check_warnings(repo, args.base)
    except RuntimeError as e:
        print(f"check: cannot compare with --base {args.base}: {e}", file=sys.stderr)
        return 2
    for kind, items in (("ERROR", errors), ("WARN", warnings)):
        for item in items:
            print(f"{kind} {item.path}: {item.message}")
    print(f"check: {len(errors)} error(s), {len(warnings)} warning(s)")
    due = None if args.base else tidy_due({     # --base is one change's own check; its author is not the one to tidy
        f.stem: f.read_text(encoding="utf-8", errors="replace") for f in (repo / TASKS_DIR).glob("*.md")})
    if due:
        print(due)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
