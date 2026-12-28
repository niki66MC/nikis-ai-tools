#!/usr/bin/env python3
"""Check an architect design folder: files, requirement IDs, coverage and the task graph.

Usage: python arch_lint.py <design-dir> [--spec <SPEC.md> | --tasks-only]
Exit 0 when there is no ERROR. Prints what passing does not prove.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

ID = r"\b(?:FR|NFR|AC)\d+\b"
# A definition: "- FR1: …", "**AC1 (FR1)** – …", "### NFR2 — …" or a table row "| AC1 | … |".
DEF = re.compile(r"^[ \t]*(?:[-*][ \t]*|#{1,6}[ \t]*|\|[ \t]*)?\**((?:FR|NFR|AC)\d+)\b\**(?:[ \t]*\(([^)]*)\))?\**[ \t]*[:–—|-](.*)$", re.M)
errors, warns = [], []
ASSETS = Path(__file__).resolve().parent.parent / "assets"
TEMPLATE_PLACEHOLDERS = sorted({p for f in ASSETS.glob("*.md") for p in re.findall(r"<[^<>\n!]+>", f.read_text(encoding="utf-8"))
                               if re.search(r"[\s|.]", p) or p in ("<signature>", "<part>", "<NNN>")})


def err(msg):
    errors.append(msg)


def warn(msg):
    warns.append(msg)


def sections(text):
    """Map '## Heading' -> body text."""
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            cur = m.group(1).strip()
            out[cur] = ""
        elif cur is not None:
            out[cur] += line + "\n"
    return out


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def norm(s):
    return re.sub(r"\W+", " ", s).strip().lower()


def table_rows(body):
    rows = []
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("|") and not re.match(r"^\|[\s|:-]+\|$", line):
            rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows[1:]  # drop the header row


def impl_check(d, tasks):
    """Run implement's own plan check when implement is installed next to this skill, so both read TASKS.md alike."""
    impl = Path(__file__).resolve().parent.parent.parent / "implement" / "scripts" / "impl.py"
    if not impl.exists():
        warn("implement's impl.py not found next to this skill – its plan check did not run; this lint's rougher Done-when check stands in")
        return False
    import importlib.util, subprocess, tempfile
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=d, capture_output=True, text=True).stdout.strip()
    except OSError:
        top = ""
    root = Path(top) if top else d.parent
    try:
        spec = importlib.util.spec_from_file_location("impl", impl)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "TASKS.md"
            p.write_text(tasks, encoding="utf-8")
            e, w = mod.lint(mod.parse_tasks(p, root))
    except Exception as x:  # an older or broken impl.py
        warn(f"implement's plan check failed to run ({type(x).__name__}: {x}); this lint's rougher Done-when check stands in")
        return False
    for m in e:
        err(f"implement would refuse TASKS.md: {m}")
    for m in w:  # implement accepts these with a Ruling line; a design fixes them, except one-word values it only notes
        (warn if "one word is a value" in m else err)(f"implement: {m}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("design_dir")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--spec")
    mode.add_argument("--tasks-only", action="store_true", help="check a short plan for an existing pattern")
    a = ap.parse_args()
    d = Path(a.design_dir)

    def read(p):
        try:
            return strip_comments(p.read_text(encoding="utf-8"))
        except FileNotFoundError:
            err(f"missing {p.relative_to(d) if p.is_relative_to(d) else p} – write it from the template in assets/")
            return ""

    tasks = read(d / "TASKS.md")
    if a.tasks_only:
        check_tasks(d, tasks, "", set(), {})
        return finish(tasks_only=True)
    arch = read(d / "ARCHITECTURE.md")
    adrs = sorted((d / "adr").glob("*.md")) if (d / "adr").is_dir() else []
    if not adrs:
        err("adr/ has no ADR – write one per load-bearing decision (assets/adr.md)")
    sec = sections(arch)
    for label in ("Spec:", "Level:"):
        if not re.search(rf"^{label}", arch, re.M):
            err(f"ARCHITECTURE.md: header line '{label}' missing")

    # Requirement definitions: the SPEC, else ARCHITECTURE.md ## Requirements.
    if not a.spec:
        m = re.search(r"^Spec:[ \t]*`?([^`\s]+)`?", arch, re.M)
        if m and m.group(1).lower().startswith("derived"):
            m = None
        if m:
            if (d / m.group(1)).exists():  # relative to the design folder; an absolute path stays as is
                a.spec = str(d / m.group(1))
            else:
                return finish(f"Spec: line names {m.group(1)}, not found relative to the design folder – fix the path or pass --spec")
    if a.spec:
        try:
            src = strip_comments(Path(a.spec).read_text(encoding="utf-8"))
        except OSError as e:
            return finish(f"cannot read the SPEC {a.spec}: {e.strerror}")
        src_name = a.spec
    else:
        src = sec.get("Requirements", "")
        src_name = "ARCHITECTURE.md ## Requirements"
    defs = {}
    for m in DEF.finditer(src):
        defs.setdefault(m.group(1), (m.group(2) or "") + " " + m.group(3))
    if not defs:
        return finish(f"no requirement IDs defined in {src_name} – write each as '- FR1: …', '### FR1 – …' or a table row '| FR1 | … |'")
    frs = {i for i in defs if i.startswith(("FR", "NFR"))}
    acs = {i for i in defs if i.startswith("AC")}
    ac_cites = {i: set(re.findall(ID, defs[i])) for i in acs}

    # Every ID used anywhere must exist.
    used_in = {"ARCHITECTURE.md": "\n".join(v for k, v in sec.items() if k != "Requirements"), "TASKS.md": tasks}
    for p in adrs:
        used_in[str(p.relative_to(d))] = strip_comments(p.read_text(encoding="utf-8"))
    for name, text in used_in.items():
        for i in sorted(set(re.findall(ID, text)) - set(defs)):
            err(f"{name}: cites {i}, which {src_name} does not define")

    def need(heading):
        if heading not in sec:
            err(f"ARCHITECTURE.md: section '## {heading}' missing")
        return sec.get(heading, "")

    trace = need("Trace")
    met = {i for r in table_rows(trace) if len(r) > 1 and r[1] for i in re.findall(ID, r[0])}
    for i in sorted(frs - met):
        err(f"ARCHITECTURE.md ## Trace: {i} has no row naming the part that meets it")
    tplan = need("Test plan")
    tested = set()
    for r in table_rows(tplan):
        if re.findall(ID, r[0]) and not re.match(r"\W*AC\d+", r[0]):
            err(f"ARCHITECTURE.md ## Test plan: row '{r[0]}' must start with an AC id")
            continue
        for i in re.findall(ID, r[0]):
            if len(r) > 3 and r[1] and re.search(r"\bT\d+\b", r[3]):
                tested.add(i)
            else:
                err(f"ARCHITECTURE.md ## Test plan: a row for {i} has no test or no task id (a `|` inside a cell splits it)")
    for i in sorted(acs - tested):
        err(f"ARCHITECTURE.md ## Test plan: {i} has no row with a test and a task (| AC | Test | Level | Task |)")
    beyond = need("Beyond the simplest")
    rows = [r for r in table_rows(beyond) if any(r)]
    if not rows and not re.search(r"^None\b", beyond, re.M):
        err("ARCHITECTURE.md ## Beyond the simplest: neither rows nor 'None – the design is the baseline.'")
    for r in rows:
        cite = " ".join(r[1:])
        q = re.search(r'(?:Constraint|Edge case):\s*"([^"]+)"', cite)
        if re.search(ID, cite):
            continue
        if not q:
            err(f"ARCHITECTURE.md ## Beyond the simplest: '{r[0]}' cites no requirement ID, or constraint or edge case quoted in straight quotes – delete the part or name what forces it")
        elif len(norm(q.group(1)).split()) < 4:
            err(f"ARCHITECTURE.md ## Beyond the simplest: '{r[0]}' quotes fewer than 4 words – quote enough of the SPEC line to show it forces the part")
        elif f" {norm(q.group(1))} " not in f" {norm(src)} ":
            err(f"ARCHITECTURE.md ## Beyond the simplest: '{r[0]}' quotes '{q.group(1).strip()}', which is not in {src_name} – quote the SPEC line or delete the part")

    tmap = check_tasks(d, tasks, tplan, frs, ac_cites)

    # Leftovers from the templates.
    for name, text in [("ARCHITECTURE.md", arch), ("TASKS.md", tasks)]:
        left = [p for p in TEMPLATE_PLACEHOLDERS if p in text]
        if left:
            warn(f"{name}: template placeholders left: {', '.join(sorted(set(left)))}")

    # The same passage in several files: each decision should be written once and pointed to.
    docs = {"ARCHITECTURE.md": arch, "TASKS.md": tasks, **{str(p.relative_to(d)): strip_comments(p.read_text(encoding="utf-8")) for p in adrs}}
    seen = {}
    for name, text in docs.items():
        w = re.findall(r"\w+", re.sub(r"`[^`\n]*`", " ", text).lower())
        for k in range(len(w) - 9):
            seen.setdefault(" ".join(w[k:k + 10]), set()).add(name)
    dup = {}
    for s, names in seen.items():
        if len(names) > 1:
            dup.setdefault(tuple(sorted(names)), []).append(s)
    for names, ss in sorted(dup.items(), key=lambda x: -len(x[1]))[:5]:
        warn(f"same passage in {', '.join(names)} ({len(ss)} ten-word runs, e.g. '{ss[0]}') – write it once and point to it")

    words = {n: len(t.split()) for n, t in [("ARCHITECTURE.md", arch), ("TASKS.md", tasks)]}
    print(f"SIZE  ARCHITECTURE.md {words['ARCHITECTURE.md']} words, TASKS.md {words['TASKS.md']} words, "
          f"{len(adrs)} ADRs, {len(tmap)} tasks")
    return finish()


def check_tasks(d, tasks, tplan, frs, ac_cites):
    # Tasks, split the way implement splits them: a task is "## T<n>: <title>" up to the next "## " heading.
    tmap = {}
    for part in re.split(r"^(?=## )", tasks, flags=re.M):
        m = re.match(r"## (T\d+):\s*(.+?)\s*$", part.split("\n", 1)[0])
        if m:
            if m.group(1) in tmap:
                err(f"TASKS.md: duplicate task id {m.group(1)}")
            tmap[m.group(1)] = part.split("\n", 1)[1] if "\n" in part else ""
    if not tmap:
        err("TASKS.md: no '## T<n>: <title>' tasks")
    impl_ran = impl_check(d, (d / "TASKS.md").read_text(encoding="utf-8") if (d / "TASKS.md").exists() else "")
    deps, covered = {}, set()
    for t, body in tmap.items():
        for f in ("Depends on:", "Covers:", "Files:", "Interfaces:", "Done when:"):
            m = re.search(rf"^{f}[ \t]*(.*)$", body, re.M)
            if not m or not m.group(1).strip():
                err(f"TASKS.md {t}: '{f}' missing or empty")
            elif f == "Done when:" and not impl_ran:
                runs = [s for s in re.findall(r"`([^`]+)`", m.group(1)) if len(s.split()) > 1]
                if not runs:
                    err(f"TASKS.md {t}: 'Done when:' has no `command with arguments` in backticks – implement runs it and refuses the task without one")
                for s in runs:
                    first = next((w for w in s.split() if not re.fullmatch(r"[A-Za-z_]\w*=.*", w)), "")
                    if not (shutil.which(first) or first in ("test", "[", "cd", "true", "false") or (Path(first).suffix and "/" in first)):
                        err(f"TASKS.md {t}: 'Done when:' `{s}` – program '{first}' not found; implement would fail it")
            elif f == "Done when:" and re.search(r"pytest[^`]*\s-k\s", m.group(1)):
                warn(f"TASKS.md {t}: 'Done when:' selects tests with -k, which silently skips names it does not match – name the tests (file::test)")
        m = re.search(r"^Depends on:[ \t]*(.*)$", body, re.M)
        deps[t] = set(re.findall(r"\bT\d+\b", m.group(1))) if m else set()
        for x in sorted(deps[t] - set(tmap)):
            err(f"TASKS.md {t}: depends on {x}, which does not exist")
        m = re.search(r"^Covers:[ \t]*(.*)$", body, re.M)
        for i in re.findall(ID, m.group(1) if m else ""):
            covered.add(i)
            covered |= ac_cites.get(i, set())
    for r in table_rows(tplan):
        for x in re.findall(r"\bT\d+\b", r[3] if len(r) > 3 else ""):
            if tmap and x not in tmap:
                err(f"ARCHITECTURE.md ## Test plan: {r[0]} names task {x}, which TASKS.md does not have")
    for i in sorted(frs - covered):
        warn(f"TASKS.md: no task covers {i} (directly or through an AC that cites it)")
    state = {}

    def visit(t, path):
        if state.get(t) == 1:
            err(f"TASKS.md: dependency cycle {' -> '.join(path + [t])}")
            return
        if state.get(t) == 2:
            return
        state[t] = 1
        for x in deps.get(t, ()):
            if x in tmap:
                visit(x, path + [t])
        state[t] = 2

    if not impl_ran:  # implement's check already reports cycles
        for t in tmap:
            visit(t, [])

    return tmap


def finish(stop=None, *, tasks_only=False):
    """Print the findings; with stop, the requirement checks could not run at all."""
    if stop:
        err(stop + " (requirement, coverage and task checks did not run)")
    for m in errors:
        print("ERROR", m)
    for m in warns:
        print("WARN ", m)
    if tasks_only:
        print("NOT CHECKED: whether the existing pattern fits or the integration test proves it.")
    else:
        print("NOT CHECKED: whether Beyond the simplest lists everything the design adds over the baseline, whether Done-when commands end by themselves and pass from the repo root, the content of the ADRs, whether each cited ID really forces its part, "
              "whether the skeleton matches the interfaces – critique and the user decide those.")
    print("RESULT", "FAIL" if errors else "PASS")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
