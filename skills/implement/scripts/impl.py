#!/usr/bin/env python3
"""implement's ledger: plan check, next task, done (checks -> progress line -> commit), final status.

  impl.py start  <TASKS.md> [--suite "<cmd>"]    check the plan, create progress.md, run the baseline suite
  impl.py next   <TASKS.md>                      the next ready task, HEAD, uncommitted files
  impl.py done   <TASKS.md> T<n> --red "<test> - <failure seen>" [--docs "<pkg@ver where>"] [--suite "<cmd>"] [--trailer "<line>"]
                 runs the task's Done-when commands and the suite; only if all pass and they changed
                 nothing, writes the progress line and commits the task's changes as "T<n>: <title>"
  impl.py status <TASKS.md>                      all tasks done + suite green at HEAD -> exit 0

Commands run from the repository root. progress.md sits next to TASKS.md and is committed with each task.
"""
import argparse
import datetime
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

TASK_RE = re.compile(r"^## (T\d+):\s*(.+?)\s*$")
FIELD_RE = re.compile(r"^\s*(?:[-*]\s*)?\**(Depends on|Covers|Files|Interfaces|Done when)(?::\**|\**:)\s*(.*)$")
TEST_PATH_RE = re.compile(r"(^|/)(tests?|specs?|__tests__)/|(^|/)tests?(_[^/]*)?\.\w+$|[_.](test|spec|cy)\.\w+$|Tests?(/|\.\w+$)")
STUB_RE = re.compile(r"NotImplementedError|not implemented", re.I)
AC_RE = re.compile(r"(?<![A-Za-z0-9])AC-?\d+(?:[.-]\d+)*", re.I)


def ac_ids(text):
    return {x.upper().replace("AC-", "AC") for x in AC_RE.findall(text)}
SECRET_RE = re.compile(r"(^|/)(\.env(\.(?!example$|sample$|template$)[^/]*)?|id_rsa[^/]*|[^/]*\.(pem|key|p12|pfx))$")
BUILTINS = {"cd", "export", "set", "source", ".", "test", "[", "true", "false", ":"}


def git_bash():
    """On Windows, the bash that ships with Git (Claude Code's own shell there), so checks run as written."""
    found = shutil.which("git")  # Git/cmd/git.exe, or Git/ucrt64/bin/git.exe when run inside Git Bash
    homes = list(Path(found).resolve().parents)[1:3] if found else []
    for b in (os.environ.get("CLAUDE_CODE_GIT_BASH_PATH"), *(str(h / "bin" / "bash.exe") for h in homes)):
        if b and Path(b).is_file():
            return b
    return None


def sh(cmd, cwd, shell=True, warnings=True):
    minutes = 90 if shell else 30  # Allow a one-hour queue plus test execution.
    if shell and os.name == "nt" and git_bash():
        cmd, shell = [git_bash(), "-c", cmd], False
    try:
        r = subprocess.run(cmd, cwd=cwd, shell=shell, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                           encoding="utf-8", errors="replace", timeout=minutes * 60)
    except subprocess.TimeoutExpired as exc:
        partial = "".join(s.decode("utf-8", "replace") if isinstance(s, bytes) else s or ""
                          for s in (exc.stdout, exc.stderr))
        return 124, f"timed out after {minutes} min: {cmd}\n" + partial
    return r.returncode, (r.stdout or "") + ((r.stderr or "") if warnings or r.returncode else "")


def git(args, cwd):
    # Non-ASCII paths as-is; stderr only on failure, since callers read the output as paths and ids.
    code, out = sh(["git", "-c", "core.quotePath=false"] + args, cwd, shell=False, warnings=False)
    return code, out.strip()


def changes(root):
    """Changed paths git does not ignore -> two-letter status (index, worktree), from porcelain -z (no stripping)."""
    r = subprocess.run(["git", "-c", "core.quotePath=false", "status", "--porcelain=v1", "-z", "-uall", "--no-renames"],
                       cwd=root, capture_output=True, stdin=subprocess.DEVNULL)
    r.check_returncode()
    return {e[3:]: e[:2] for e in r.stdout.decode("utf-8", "surrogateescape").split("\0") if e}


def snapshot(root):
    """The changed paths, their status and content ids – compared before and after the checks."""
    st = changes(root)
    files = sorted(f for f in st if (root / f).is_file())
    ids = subprocess.check_output(["git", "hash-object", "--", *files], cwd=root).decode().splitlines() if files else []
    return st, dict(zip(files, ids, strict=True))


def staged_matches(root, paths, tested, progress):
    """Compare the actual staged blobs with what passed, including deletions."""
    raw = subprocess.check_output(["git", "diff", "--cached", "--raw", "--no-abbrev", "--no-renames", "-z"], cwd=root)
    fields = raw.decode("utf-8", "surrogateescape").split("\0")
    staged = {path: meta.split()[3] for meta, path in zip(fields[::2], fields[1::2])}
    if set(staged) != set(paths):
        return False
    for path, oid in staged.items():
        blob = oid if oid.strip("0") else None  # Git's all-zero ID means deleted
        if path != progress and blob != tested.get(path):
            return False
    return True


def on_default_branch(root):
    _, branch = git(["branch", "--show-current"], root)
    _, origin = git(["symbolic-ref", "--short", "refs/remotes/origin/HEAD"], root)
    defaults = {"main", "master"} | ({origin.split("/", 1)[-1]} if origin else set())
    return branch if branch in defaults else ""


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def tail(text, n=15):
    lines = text.rstrip().splitlines()
    return "\n".join(lines[-n:])


def parse_tasks(path, root):
    tasks, cur = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = TASK_RE.match(line)
        if m:
            cur = {"id": m.group(1), "title": m.group(2), "block": [line]}
            if cur["id"] in tasks:
                cur["dup"] = True
            tasks[cur["id"]] = cur
            continue
        if cur is None:
            continue
        if line.startswith("## "):
            cur = None
            continue
        cur["block"].append(line)
        f = FIELD_RE.match(line)
        if f:
            cur[f.group(1)] = f.group(2).strip()
    for t in tasks.values():
        deps = t.get("Depends on", "")
        t["deps"] = [] if deps.lower() in ("", "none", "-") else re.findall(r"T\d+", deps)
        spans = re.findall(r"`([^`]+)`", t.get("Done when", ""))
        kinds = [(s, kind(s, root)) for s in spans]
        t["checks"] = [s for s, k in kinds if k != "text"]
        t["missing"] = [s for s, k in kinds if k == "missing"]
        t["text_spans"] = [s for s, k in kinds if k == "text"]
    return tasks


def kind(span, root):
    """'text' for one bare word (a value or a name), 'command' when the first word after any VAR=value is a program
    on PATH, a shell builtin or an executable file, 'missing' otherwise – a check that fails, never one skipped."""
    try:
        words = shlex.split(span)
    except ValueError:
        return "text"
    if len(words) <= 1:
        f = root / span.strip()
        return "command" if f.is_file() and os.access(f, os.X_OK) else "text"
    while words and re.fullmatch(r"[A-Za-z_]\w*=.*", words[0]):
        words = words[1:]
    if not words:
        return "text"
    first = words[0]
    f = root / first
    if first in BUILTINS or shutil.which(first) or (f.is_file() and os.access(f, os.X_OK)):
        return "command"
    return "missing"


def lint(tasks):
    errors, warns = [], []
    if not tasks:
        errors.append("no '## T<n>: <title>' headings – convert the plan to architect's TASKS.md format first")
    for t in tasks.values():
        if t.get("dup"):
            errors.append(f"{t['id']}: duplicate id")
        for d in t["deps"]:
            if d not in tasks:
                errors.append(f"{t['id']}: depends on {d}, which does not exist")
        if "Done when" not in t:
            errors.append(f"{t['id']}: no 'Done when:' line")
        elif not t["checks"]:
            warns.append(f"{t['id']}: Done when has no runnable command in backticks – add one (and a Ruling line) "
                         "or `done` will refuse it")
        if t.get("missing"):
            warns.append(f"{t['id']}: program not found for " + ", ".join(f"`{s}`" for s in t["missing"])
                         + " – `done` will fail it: install it, or fix the command (and a Ruling line)")
        if t.get("text_spans"):
            warns.append(f"{t['id']}: not run (one word is a value, not a command – a check needs arguments): "
                         + ", ".join(f"`{s}`" for s in t["text_spans"]) + " – check those by test or by eye")
        if "Files" not in t:
            warns.append(f"{t['id']}: no 'Files:' line")
    state = {}

    def visit(i, stack):
        if state.get(i) == 1:
            errors.append("dependency cycle: " + " -> ".join(stack + [i]))
            return
        if state.get(i) == 2 or i not in tasks:
            return
        state[i] = 1
        for d in tasks[i]["deps"]:
            visit(d, stack + [i])
        state[i] = 2

    for i in tasks:
        visit(i, [])
    return errors, warns


def progress_path(tasks_path):
    return tasks_path.parent / "progress.md"


def read_progress(pp):
    text = pp.read_text(encoding="utf-8") if pp.exists() else ""
    tasks_part = text.split("## Tasks", 1)[-1].split("\n## ", 1)[0] if "## Tasks" in text else ""
    done = set(re.findall(r"^- (T\d+): done", tasks_part, re.M))
    m = re.search(r"Suite: `([^`]*)`", text)
    base = re.search(r"Base: (\w+)", text)
    return text, done, (m.group(1) if m else ""), (base.group(1) if base else "")


def write_section(text, section, line=None, replace=None):
    """Append a line under a section, or replace the section body."""
    parts = text.split(section)
    if len(parts) != 2:
        return text.rstrip() + f"\n\n{section}\n" + (line or replace or "") + "\n"
    before, after = parts
    nxt = [after.find("\n## ")] if "\n## " in after else []
    cut = nxt[0] if nxt else len(after)
    body, rest = after[:cut], after[cut:]
    if replace is not None:
        body = "\n" + replace + "\n"
    else:
        body = body.rstrip() + "\n" + line + "\n"
    return before + section + body + rest


def ready(tasks, done):
    return [t for t in tasks.values() if t["id"] not in done and all(d in done for d in t["deps"])]


def files_of(t):
    files = re.sub(r"\([^)]*\)", "", t.get("Files", ""))
    return {re.sub(r"^\./", "", f.strip().strip("`*").strip()) for f in files.split(",") if f.strip()}


def parallel(r):
    """Ready tasks that share no file with each other, in plan order."""
    picked, used = [], set()
    for t in r:
        fs = files_of(t)
        if fs and not fs & used:
            picked.append(t)
            used |= fs
    return picked if len(picked) >= 3 else []


def next_line(tasks, done):
    r = ready(tasks, done)
    if r:
        return f"{r[0]['id']}: {r[0]['title']} – run `impl.py next`"
    if len(done) >= len(tasks):
        return "all tasks done – follow Finish: simplify, then `impl.py status` on the final clean commit"
    return "no task is ready – a dependency is not done; check the Tasks lines"


def foreign_ledger(tasks_path, root, tasks, text, done):
    """Why progress.md is not this plan's ledger, or "" – a stale ledger makes whole tasks look done."""
    m = re.search(r"^# Progress: (.+)$", text, re.M)
    rel = tasks_path.resolve().relative_to(root).as_posix()
    if m and m.group(1).strip() != rel:
        return f"it was written for {m.group(1).strip()}, not {rel}"
    if not done:
        return ""
    _, log = git(["log", "--format=%s", "-n", "2000"], root)
    subjects = log.splitlines()
    gone = [i for i in sorted(done, key=lambda x: int(x[1:]))
            if i not in tasks or not any(s.endswith(f"{i}: {tasks[i]['title']}") for s in subjects)]
    return f"no commit '<id>: <title in this plan>' for {', '.join(gone)}" if gone else ""


def check_ledger(tasks_path, root, tasks):
    text, done, _, _ = read_progress(progress_path(tasks_path))
    why = foreign_ledger(tasks_path, root, tasks, text, done) if text else ""
    if why:
        print(f"ERROR progress.md looks like another plan's ledger: {why}. If it is another plan's, move it aside "
              "(rename to progress-old.md) and run `impl.py start`; if it is this plan's and a task title was edited, "
              "restore the title; if a `done` was interrupted before its commit, delete that line from progress.md and rerun "
              "done; in a shallow clone, `git fetch --unshallow` first.")
    return not why


def cmd_start(a, tasks_path, root, tasks):
    errors, warns = lint(tasks)
    for w in warns:
        print("WARN  " + w)
    for e in errors:
        print("ERROR " + e)
    if errors:
        return 1
    pp = progress_path(tasks_path)
    if pp.exists():
        _, done, _, _ = read_progress(pp)
        if not check_ledger(tasks_path, root, tasks):
            return 1
        print(f"progress.md exists ({len(done)}/{len(tasks)} done) – resuming, not recreating it")
        return cmd_next(a, tasks_path, root, tasks)
    baseline = "none (no suite yet – pass --suite at the first done)"
    if a.suite:
        code, out = sh(a.suite, root)
        if code == 5:
            print(tail(out))
            print(f"\nNO TESTS: `{a.suite}` found no tests (exit 5). Run start without --suite and pass it at the "
                  "first done. Nothing was written.")
            return 1
        if code != 0:
            print(tail(out))
            print(f"\nBASELINE RED: `{a.suite}` exits {code} before any change. Those failures are not this run's. "
                  "Rerun start with a suite command that excludes them (or without --suite if the project has "
                  "no tests yet), then note them under 'Found, not in the plan'. Nothing was written.")
            return 1
        baseline = f"pass at {now()}"
    _, branch = git(["branch", "--show-current"], root)
    _, head = git(["rev-parse", "--short", "HEAD"], root)
    rel = tasks_path.resolve().relative_to(root)
    text = (f"# Progress: {rel.as_posix()}\n"
            f"Branch: {branch or '(detached)'} | Base: {head} | Suite: `{a.suite or ''}`\n"
            f"Baseline: {baseline}\n\n"
            "## Tasks\n\n## Rulings\n<!-- - T<n>: Ruling: <what> – <why> – <cost if wrong> -->\n\n"
            "## Found, not in the plan\n\n## Next\n" + next_line(tasks, set()) + "\n")
    pp.write_text(text, encoding="utf-8")
    print(f"wrote {pp}")
    return cmd_next(a, tasks_path, root, tasks)


def cmd_next(a, tasks_path, root, tasks):
    pp = progress_path(tasks_path)
    if not pp.exists():
        print("no progress.md – run `impl.py start` first")
        return 1
    _, done, _, _ = read_progress(pp)
    if not check_ledger(tasks_path, root, tasks):
        return 1
    own = {pp.relative_to(root).as_posix(), tasks_path.relative_to(root).as_posix()}
    status = "\n".join(f"{state} {path}" for path, state in changes(root).items() if path not in own)
    if status:
        print("Uncommitted changes (an interrupted task? read them before writing more):\n" + status)
    _, head = git(["rev-parse", "--short", "HEAD"], root)
    print(f"Done: {len(done)}/{len(tasks)} ({', '.join(sorted(done, key=lambda x: int(x[1:]))) or 'none'}) | HEAD: {head}")
    r = ready(tasks, done)
    if not r:
        print(next_line(tasks, done))
        return 0
    print("Ready: " + ", ".join(t["id"] for t in r))
    par = parallel(r)
    if par:
        print("Parallel: " + ", ".join(t["id"] for t in par) + " – ready and no shared Files (SKILL step 2, parallel tasks)")
    head_part = tasks_path.read_text(encoding="utf-8").split("\n## T", 1)[0]
    for k, v in re.findall(r"^\**(Architecture|SPEC|Spec)\**:\s*(\S+)", head_part, re.M):
        print(f"{k}: {os.path.relpath(tasks_path.parent / v.strip('`'), root)}")
    print("\n" + "\n".join(r[0]["block"]).rstrip())
    return 0


def acs_in_tests(root, base, plan_dir, own):
    """Full AC ids on lines this plan added since Base in test files or files this task lists (Rust tests sit
    in src/), committed, uncommitted, or in new files; and the files that counted."""
    _, diff = git(["diff", "-U0", "--no-renames"] + ([base] if base else ["HEAD"]), root)
    def counts(f):
        return (TEST_PATH_RE.search(f) or f in own) and not (plan_dir and f.startswith(plan_dir))
    found, scanned, f = set(), set(), ""
    for l in diff.splitlines():
        if l.startswith("+++ "):
            f = l[6:] if l.startswith("+++ b/") else ""
        elif l.startswith("+") and counts(f):
            found |= ac_ids(l)
            scanned.add(f)
    _, new = git(["ls-files", "-o", "--exclude-standard"], root)
    for f in new.splitlines():
        if counts(f) and (root / f).is_file():
            found |= ac_ids((root / f).read_text(encoding="utf-8", errors="replace"))
            scanned.add(f)
    return found, scanned


def cmd_done(a, tasks_path, root, tasks):
    tid = a.task
    if tid not in tasks:
        print(f"no task {tid} in {tasks_path}")
        return 1
    t = tasks[tid]
    pp = progress_path(tasks_path)
    text, done, suite, base = read_progress(pp)
    if not pp.exists():
        print("no progress.md – run `impl.py start` first")
        return 1
    if not check_ledger(tasks_path, root, tasks):
        return 1
    if tid in done:
        print(f"{tid} is already done – nothing to do")
        return 0
    missing = [d for d in t["deps"] if d not in done]
    if missing:
        print(f"{tid} depends on {', '.join(missing)}, not done yet")
        return 1
    acs = sorted(ac_ids(t.get("Covers", "")))
    ruled = {x for l in text.splitlines() if l.startswith(f"- {tid}: Ruling:")
             for x in ac_ids(" ".join(re.findall(r"(?i)(AC-?[\d.-]*\d)\W*no test", l)))}
    if set(acs) - ruled and re.match(r"none\b", a.red.strip(), re.I):
        print(f"NOT DONE: {tid} covers {', '.join(acs)}, so a test failed before its code – name it in --red. "
              "Nothing was recorded.")
        return 1
    plan_dir = tasks_path.parent.relative_to(root).as_posix() + "/"
    tested, scanned = acs_in_tests(root, base, "" if plan_dir == "./" else plan_dir, files_of(t)) if acs else (set(), set())
    untested = [x for x in acs if x not in tested and x not in ruled]
    if untested:
        print(f"NOT DONE: no test changed on this branch names {', '.join(untested)} (read added lines in: "
              f"{', '.join(sorted(scanned)) or 'no test file'}). Put the AC id in a comment or "
              f"the name of the test that proves it; an AC no test can prove gets a line `- {tid}: Ruling: <AC id> no test – "
              "<why> – <cost if wrong>`. Nothing was recorded.")
        return 1
    if not t["checks"]:
        print(f"{tid} has no runnable command in its Done when. Write one into TASKS.md and a Ruling line, then rerun.")
        return 1
    if a.suite and suite and a.suite != suite:
        print(f"NOT DONE: the suite is `{suite}`; --suite cannot replace it at a task. To change it on purpose, edit "
              "the Suite: line in progress.md and add a Ruling. Nothing was recorded.")
        return 1
    if a.suite and not suite:
        text = re.sub(r"Suite: `[^`]*`", lambda _: f"Suite: `{a.suite}`", text, count=1)
        suite = a.suite
    _, unmerged = git(["diff", "--name-only", "--diff-filter=U"], root)
    if unmerged:
        print(f"NOT DONE: unmerged files (a merge conflict): {', '.join(unmerged.splitlines())} – resolve them, or "
              "run that task on its own. Nothing was recorded.")
        return 1
    others = set().union(*[files_of(o) for o in tasks.values() if o["id"] not in done and o["id"] != tid]) - files_of(t)
    own = {pp.relative_to(root).as_posix(), tasks_path.relative_to(root).as_posix()}
    head = git(["rev-parse", "HEAD"], root)
    before = snapshot(root)
    if refuse_tree(before[0], files_of(t), others, own, root, tid):
        return 1
    runs = list(t["checks"]) + ([suite] if suite and suite not in t["checks"] else [])
    results = []
    for c in runs:
        code, out = sh(c, root)
        print(f"$ {c}  -> exit {code}\n{tail(out, 8)}\n")
        results.append((c, code))
    failed = [c for c, code in results if code != 0]
    if failed:
        print(f"NOT DONE: {len(failed)} check(s) failed: " + "; ".join(f"`{c}`" for c in failed)
              + ". Find the cause; nothing was recorded.")
        return 1
    after = snapshot(root)
    moved = sorted(f for f in set(before[0]) | set(after[0])
                   if before[0].get(f) != after[0].get(f) or before[1].get(f) != after[1].get(f))
    if head[0] or head != git(["rev-parse", "HEAD"], root):
        print("NOT DONE: cannot confirm the checks ran on the current HEAD. Nothing was recorded.")
        return 1
    if moved:
        bad = [f for f in moved if SECRET_RE.search(f)]
        print(f"NOT DONE: the checks changed {', '.join(moved)}" + (f" ({', '.join(bad)} look like secrets)" if bad else "")
              + " – the commit would hold content no check passed. Read the change; if it is wanted, rerun done so the "
              "checks test it; output a check writes on every run goes into .gitignore. Nothing was recorded.")
        return 1
    if not suite:
        print("WARN  no suite recorded – pass --suite \"<full test command>\" once the project has tests")
    line = f"- {tid}: done {now()} – checks: " + ", ".join(f"`{c}` pass" for c, _ in results)
    line += f" – red: {a.red}"
    if a.docs:
        line += f" – docs: {a.docs}"
    done.add(tid)
    text = write_section(text, "## Tasks", line=line)
    text = write_section(text, "## Next", replace=next_line(tasks, done))
    progress = pp.relative_to(root).as_posix()
    paths = sorted(set(before[0]) | {progress})
    code, idx = git(["rev-parse", "--git-path", "index"], root)
    if code:
        print(f"NOT DONE: cannot locate the Git index: {idx}")
        return 1
    idx = root / idx
    saved, original = idx.read_bytes(), pp.read_bytes()
    try:
        pp.write_text(text, encoding="utf-8")
        # `add -A` exits 1 for a tracked file under an ignored folder; `-u` does not and takes no new ignored file.
        new = [f for f in paths if before[0].get(f) == "??"]
        for flag, group in (("-u", [f for f in paths if f not in new]), ("-A", new)):
            code, out = git(["--literal-pathspecs", "add", flag, "--", *group], root) if group else (0, "")
            if code:
                break
        if code or not staged_matches(root, paths, before[1], progress):
            raise ValueError(out or "staged files differ from tested content")
        code, expected = git(["write-tree"], root)
        branch = git(["symbolic-ref", "-q", "HEAD"], root)
        if code or branch[0]:
            raise ValueError("cannot identify the checked tree and task branch")
        msg = f"{tid}: {t['title']}" + ("\n\n" + "\n".join(a.trailer) if a.trailer else "")
        code, out = git(["commit", "-m", msg], root)
        if code:
            raise ValueError(out)
        # A successful hook can restage a formatted file or even add another path.
        code, record = git(["log", "-1", "--format=%H%n%P%n%T%n%s"], root)
        fields = record.splitlines()
        if (code or len(fields) != 4 or fields[1] != head[1]
                or branch != git(["symbolic-ref", "-q", "HEAD"], root)):
            print("NOT DONE: cannot identify the task commit. Inspect HEAD and progress before continuing.")
            return 1
        commit, _, tree, subject = fields
        if tree != expected:
            # Undo only our own local ref update. Leave the hook's working edits for the next check.
            if subject != msg.splitlines()[0] or git(["update-ref", "-m", "impl: reject untested tree",
                                                      branch[1], head[1], commit], root)[0]:
                print(f"NOT DONE: unexpected tree in {commit}. Inspect the commit and progress before continuing.")
                return 1
            raise ValueError("a Git hook changed the checked tree. Review its edits and rerun done.")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        pp.write_bytes(original)
        idx.write_bytes(saved)
        print(f"commit failed – progress.md and staging restored. Nothing recorded:\n{exc}")
        return 1
    _, head = git(["rev-parse", "--short", "HEAD"], root)
    print(f"DONE {tid} – commit {head} with:\n" + "\n".join(paths) + f"\nNext: {next_line(tasks, done)}")
    return 0


def refuse_tree(st, mine, others, own, root, tid):
    """Why the changed paths cannot all be this task's commit; printed, and True when done must stop before the checks.
    done commits every changed path or none, so the commit holds exactly the tree the checks passed."""
    secrets = [f for f in st if SECRET_RE.search(f)]
    held = [f for f in st if f in others or (root / f).is_dir()]  # dirs = nested worktrees
    stray = [f for f in st if f not in secrets + held and f not in mine | own]
    partial = [f for f, xy in st.items() if xy[0] not in " ?" and xy[1] != " "]
    if secrets:
        print(f"NOT DONE: {', '.join(secrets)} look like secrets – never commit them: add them to .gitignore (or "
              ".git/info/exclude) and rerun. Nothing was recorded.")
    if held:  # e.g. tests a test-writer wrote ahead for another task: they would ride in this task's commit
        print(f"NOT DONE: {', '.join(held)} belong to an open task or are nested worktrees (add those to "
              ".git/info/exclude) – stash them (git stash push -u -- <files>; `git stash pop` when that task starts) "
              "if they are that task's, or add them to this task's Files with a Ruling if it needs them. "
              "Nothing was recorded.")
    if stray:
        print(f"NOT DONE: {', '.join(stray)} outside {tid}'s Files. List this task's files including tests. "
              "Isolate unrelated work. Local build output goes in .git/info/exclude. Nothing was recorded.")
    if partial:
        print(f"NOT DONE: {', '.join(partial)} are partly staged – the staged part and the rest may be different work. "
              "If all of it is this task's, `git add` it; otherwise commit or stash the other part first. "
              "Nothing was recorded.")
    return bool(secrets or held or stray or partial)


def cmd_status(a, tasks_path, root, tasks):
    pp = progress_path(tasks_path)
    text, done, suite, base = read_progress(pp)
    if not check_ledger(tasks_path, root, tasks):
        return 1
    open_ = [i for i in tasks if i not in done]
    ok = True
    if open_:
        print("OPEN tasks: " + ", ".join(open_))
        ok = False
    dirty = "\n".join(f"{state} {path}" for path, state in changes(root).items())
    if dirty:
        print("UNCOMMITTED changes – the suite below runs on them, not on HEAD; commit or drop them:\n" + dirty)
        ok = False
    if suite:
        code, out = sh(suite, root)
        print(f"$ {suite}  -> exit {code}\n{tail(out, 8)}")
        ok = ok and code == 0
    else:
        print("no suite recorded in progress.md – pass --suite \"<full test command>\" at the next done")
        ok = False
    if base:
        _, changed = git(["diff", "--name-only", f"{base}..HEAD"], root)
        stubs = []
        for f in changed.splitlines():
            p = root / f
            if p.is_file() and p.resolve() != pp.resolve():
                for n, l in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if STUB_RE.search(l):
                        stubs.append(f"{f}:{n}: {l.strip()}")
        if stubs:
            print("Stub markers left in changed files (a missed task, or intended – say which):\n" + "\n".join(stubs))
    rulings = len(re.findall(r"^- T\d+: Ruling:", text, re.M))
    print(f"{'PASS' if ok else 'FAIL'}: {len(done)}/{len(tasks)} done, {rulings} ruling(s). "
          "Not proven by this: that the code matches the SPEC beyond the checks – that is the code review's job, and it comes next.")
    return 0 if ok else 1


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # a Windows console code page must not crash after checks passed
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["start", "next", "done", "status"])
    p.add_argument("tasks")
    p.add_argument("task", nargs="?")
    p.add_argument("--suite", default="")
    p.add_argument("--red", default="")
    p.add_argument("--docs", default="")
    p.add_argument("--trailer", action="append", default=[], help="a line the commit message must end with")
    a = p.parse_args()
    tasks_path = Path(a.tasks).resolve()
    if not tasks_path.is_file():
        print(f"no such file: {a.tasks}")
        return 2
    code, top = git(["rev-parse", "--show-toplevel"], tasks_path.parent)
    if code != 0:
        print("not inside a git repository – implement works on a branch; run `git init` or work in the repo")
        return 2
    root = Path(top).resolve()
    code, cwd_top = git(["rev-parse", "--show-toplevel"], Path.cwd())
    if code == 0 and Path(cwd_top).resolve() != root:
        print(f"TASKS.md is in {root}, but you are in {cwd_top}: checks and commits happen where TASKS.md is. "
              "Working in a worktree? Copy the plan into it and pass that copy.")
        if a.cmd in ("start", "done"):
            return 2
    branch = on_default_branch(root)
    if a.cmd in ("start", "done") and not branch and not git(["branch", "--show-current"], root)[1]:
        print(f"refusing: {root} is on a detached HEAD – work on a branch or worktree of its own")
        return 2
    if branch and a.cmd in ("start", "done"):
        print(f"refusing: {root} is on the default branch '{branch}' – work on a branch or worktree of its own")
        return 2
    tasks = parse_tasks(tasks_path, root)
    if a.cmd == "done":
        if not a.task or not re.fullmatch(r"T\d+", a.task):
            print("usage: impl.py done <TASKS.md> T<n> --red \"<test> - <failure seen>\"")
            return 2
        if not a.red:
            print("--red is required: the test you saw fail before the code, and how it failed "
                  "(or 'none - <why this task has no failing test>')")
            return 2
    return {"start": cmd_start, "next": cmd_next, "done": cmd_done, "status": cmd_status}[a.cmd](a, tasks_path, root, tasks)


if __name__ == "__main__":
    sys.exit(main())
