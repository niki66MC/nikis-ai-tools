#!/usr/bin/env python3
"""Check the structure of a generated verify-<app> skill.

Usage: python check_verify_skill.py <repo>/.claude/skills/verify-<app>
Exit 0 when the structure is complete; 1 with one line per problem otherwise.
"""
import re
import sys
from pathlib import Path

SKILL_SECTIONS = ["Launch", "Doctor", "Drive", "Evidence", "Cleanup", "Gotchas"]
FEATURE_SECTIONS = ["Sub-features", "How to get to it (user POV)", "Driving it", "Gotchas"]
# Template placeholders: named ones (checked everywhere, code included) and <text with spaces> outside code.
NAMED = re.compile(r"<(app|Feature name)>|`<id>`|<exact command[^<>\n]*>")
PROSE = re.compile(r"<(id|action|feature-id)>|<[A-Za-z][^<>\n]*\s[^<>\n]*>")


def strip_code(text):
    # Blank out code but keep the line count, so reported line numbers stay right.
    text = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def h2s(text):
    return [m.group(1).strip() for m in re.finditer(r"^## (.+)$", strip_code(text), re.M)]


def check_order(found, wanted, where, problems):
    missing = [s for s in wanted if not any(f == s or f.startswith(s) for f in found)]
    if missing:
        problems.append(f"{where}: missing section(s) {', '.join('## ' + s for s in missing)}")
        return
    pos = [next(i for i, f in enumerate(found) if f == s or f.startswith(s)) for s in wanted]
    if pos != sorted(pos):
        problems.append(f"{where}: sections out of order, want {' → '.join(wanted)}")


def check_text(path, text, problems):
    if "Generated from verify-app's template" in text:
        problems.append(f"{path}: template comment still there – delete it")
    raw, prose = text.splitlines(), strip_code(text).splitlines()
    for n, line in enumerate(raw, 1):
        m = NAMED.search(line) or (n <= len(prose) and PROSE.search(prose[n - 1]))
        if m:
            problems.append(f"{path}:{n}: placeholder left: {m.group(0)[:60]}")


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows pipes default to cp1252
    root = Path(argv[1]).resolve()
    problems = []
    skill = root / "SKILL.md"
    if not skill.is_file():
        print(f"{skill}: missing")
        return 1
    text = skill.read_text(encoding="utf-8")
    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not fm:
        problems.append("SKILL.md: no YAML frontmatter – the skill will not register")
    else:
        name = re.search(r"^name:\s*(\S+)", fm.group(1), re.M)
        if not name or not name.group(1).startswith("verify-"):
            problems.append("SKILL.md: frontmatter name must be verify-<app>")
        elif name.group(1) != root.name:
            problems.append(f"SKILL.md: name {name.group(1)} differs from folder {root.name}")
        desc = re.search(r"^description:\s*(\S.*)$", fm.group(1), re.M)
        if not desc:
            problems.append("SKILL.md: frontmatter description missing")
        elif re.search(r"[<>]", desc.group(1)):
            problems.append("SKILL.md: description contains < or > – Claude Code hides such a skill")
    check_order(h2s(text), SKILL_SECTIONS, "SKILL.md", problems)
    check_text("SKILL.md", text, problems)

    fdir = root / "features"
    index = fdir / "README.md"
    if not index.is_file():
        problems.append("features/README.md: missing")
    else:
        itext = index.read_text(encoding="utf-8")
        check_order(h2s(itext), ["Baseline", "Features"], "features/README.md", problems)
        check_text("features/README.md", itext, problems)
        linked = re.findall(r"^- \[[^\]]+\]\(([^)]+\.md)\)", itext, re.M)
        if not linked:
            problems.append("features/README.md: no feature lines `- [Name](file.md) – …`")
        for f in linked:
            if not (fdir / f).is_file():
                problems.append(f"features/README.md: links {f}, which does not exist")
        files = {p.name for p in fdir.glob("*.md") if p.name != "README.md"}
        for f in sorted(files - set(linked)):
            problems.append(f"features/{f}: not linked from features/README.md, so check mode skips it")
        for f in sorted(files):
            ftext = (fdir / f).read_text(encoding="utf-8")
            where = f"features/{f}"
            check_order(h2s(ftext), FEATURE_SECTIONS, where, problems)
            check_text(where, ftext, problems)
            subs = re.search(r"^## Sub-features.*?(?=^## |\Z)", ftext, re.S | re.M)
            drive = re.search(r"^## Driving it.*?(?=^## |\Z)", ftext, re.S | re.M)
            ids = re.findall(r"^- `([^`]+)`", subs.group(0), re.M) if subs else []
            if subs and not ids:
                problems.append(f"{where}: no sub-feature lines `- `id` – …` under Sub-features")
            proved = set()
            for m in re.finditer(r"^- `([^`]+)`:(.*)$", drive.group(0) if drive else "", re.M):
                if "proof:" in m.group(2).lower():
                    proved.add(m.group(1))
            for i in ids:
                if i not in proved:
                    problems.append(f"{where}: sub-feature `{i}` has no `- `{i}`: … proof: …` line in Driving it – it would never be checked")

    for p in problems:
        print(p)
    if problems:
        print(f"FAIL: {len(problems)} problem(s)")
        return 1
    print("PASS: structure complete. Not proven by this check: that the commands run, "
          "that each proof would turn ✗ on a broken feature, that every promised feature is mapped.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
