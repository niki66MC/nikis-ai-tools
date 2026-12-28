#!/usr/bin/env python3
"""Check a research folder: plan.md, findings/F*.md and research-report.md.

Usage:
    python check_research.py <research-folder>            everything that exists so far
    python check_research.py <research-folder> --final    also require every front's findings and the report
    python check_research.py <findings-file>              one front's findings (whoever works it runs this)
    python check_research.py <folder>/research-report.md   the report only (the writer's check)

Exit 0 = passes, 1 = errors (each message says what to fix).
What passing does NOT prove: that a quote supports its claim, that a label is the right one,
or that the answer is good. That is judgment: the writer's, then the reviewer's.
"""
import html
import re
import sys
import unicodedata
from pathlib import Path

LABELS = {"measured": "measured", "estimate": "estimate", "hypothesis": "hypothesis",
          "נמדד": "measured", "אומדן": "estimate", "השערה": "hypothesis"}
RANK = {"high": 3, "medium": 2, "low": 1, "גבוה": 3, "גבוהה": 3, "בינוני": 2, "בינונית": 2, "נמוך": 1, "נמוכה": 1}
CONF = set(RANK)
PLAN_HEADINGS = ["Question", "Sub-questions", "Fronts", "Glossary", "Environment", "Evidence rules"]
REPORT_HEADINGS = ["Answer", "Method", "Findings", "Contradictions", "Gaps", "Glossary", "Sources"]
QUOTE = re.compile(r"«([^»]+)»")
NEAR = 400  # fragments of one quote must sit in one passage or table row
errors, warnings = [], []


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Cf")  # invisible marks (RLM, soft hyphen)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("״", '"').replace("׳", "'")
    return re.sub(r"\s+", " ", s).strip().lower()


_cache = {}


def text_of(path: Path) -> str:
    if path not in _cache:
        raw = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix.lower() in (".html", ".htm") or re.match(r"\s*<(!doctype html|html)", raw, re.I):  # quotes come from the rendered page
            raw = re.sub(r"<(script|style)\b.*?</\1>", " ", raw, flags=re.S | re.I)
            raw = re.sub(r"</?(a|em|strong|b|i|u|s|span|sup|sub|code|abbr|small|mark|q|cite)\b[^>]*>", "", raw, flags=re.I)
            raw = html.unescape(re.sub(r"<[^>]+>", " ", raw))
        joined = re.sub(r"(\w)[-‐\u00ad]\s*\n\s*(\w)", r"\1\2", raw)  # words hyphenated across lines
        if path.suffix.lower() in (".csv", ".tsv"):  # a table: fragments of one quote must sit in one row
            _cache[path] = (" " + "\x00" * (NEAR + 1) + " ").join(norm(l) for l in raw.splitlines())
            return _cache[path]
        _cache[path] = norm(raw) + " " + "\x00" * (NEAR + 1) + " " + norm(joined) if joined != raw else norm(raw)
    return _cache[path]


def all_near(text: str, frags: list, pos: int) -> bool:
    end = pos + len(frags[0])
    for f in frags[1:]:
        nxt = text.find(f, end)
        if nxt < 0 or nxt - end > NEAR:
            return False
        end = nxt + len(f)
    return True


def headings(text: str) -> list:
    return [h.strip() for h in re.findall(r"^##\s+(.+)$", text, re.M)]


def section(text: str, name: str) -> str:
    m = re.search(rf"^##\s+{re.escape(name)}\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def resolve(ref: str, root: Path, near: Path):
    ref = ref.strip().strip("`")
    for base in (root, near.parent, Path("/")):
        p = (base / ref) if not Path(ref).is_absolute() else Path(ref)
        if p.is_file():
            return p
    return None


def check_evidence(line: str, where: str, root: Path, near: Path):
    """`<path> «quote» [… «quote»]`, several sources separated by ';'."""
    for part in [p for p in re.split(r";(?![^«]*»)", line) if p.strip()]:
        m = re.match(r"\s*([^«]+?)\s*«", part)
        if not m:
            errors.append(f"{where}: evidence '{part.strip()[:60]}' needs `<path> «exact text»`")
            continue
        src = resolve(m.group(1), root, near)
        if not src:
            errors.append(f"{where}: source file '{m.group(1).strip()}' not found (paths are relative to the research folder)")
            continue
        if src.suffix.lower() == ".pdf" or src.open("rb").read(5) == b"%PDF-":
            errors.append(f"{where}: {src.name} is a PDF – save its text (pdftotext) and quote from that copy")
            continue
        if src.name.endswith(".webfetch.md"):
            warnings.append(f"{where}: quotes {src.name}, a model's rendering of the page, not its text – fine only when nothing else covers the claim")
        text = text_of(src)
        if "«" in QUOTE.sub("", part) or not all(norm(q) for q in QUOTE.findall(part)):  # before fragments are joined
            errors.append(f"{where}: a quote is empty or has no closing » – write «exact text»")
        part = re.sub(r"»\s*…\s*«", "…", part)  # «a» … «b» is one quote in two fragments
        for q in QUOTE.findall(part):
            frags = [f for f in map(norm, q.split("…")) if f]
            pos = text.find(frags[0]) if frags else -1
            while pos >= 0 and not all_near(text, frags, pos):
                pos = text.find(frags[0], pos + 1)
            if pos < 0:
                errors.append(f"{where}: quote «{q.strip()[:60]}» is not in {src.name} – copy it exactly; "
                              f"fragments joined by … must appear in order within {NEAR} characters (one row or passage)")


def finding_meta(text: str) -> dict:
    """{id: (label, confidence rank)} of every finding in a findings file."""
    meta = {}
    for b in re.split(r"^###\s+", text, flags=re.M)[1:]:
        m = re.match(r"(F\d+\.\d+)\s", b)
        if m:
            lab = re.search(r"^-\s*label:\s*(\S+)", b, re.M | re.I)
            con = re.search(r"^-\s*confidence:\s*([^\s–—\-:,]+)", b, re.M | re.I)
            meta[m.group(1)] = (LABELS.get(lab.group(1).lower()) if lab else None,
                                RANK.get(con.group(1).lower(), 0) if con else 0)
    return meta


def check_findings(path: Path, root: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    for name in ("Contradictions", "Gaps"):
        if name not in headings(text):
            errors.append(f"{path.name}: missing '## {name}' (write 'none found' if there are none)")
        elif not section(text, name):
            errors.append(f"{path.name}: '## {name}' is empty – write 'none found' if there are none")
    blocks = re.split(r"^###\s+", text, flags=re.M)[1:]
    gaps = section(text, "Gaps")
    if not blocks and re.fullmatch(r"(none( found)?\.?|לא נמצא\.?|<.*)?", re.sub(r"^[-*\s]+", "", gaps).strip().lower(), re.S):
        errors.append(f"{path.name}: no findings (each starts with '### F<k>.<n> <claim>'); "
                      "if nothing was reachable, say why under '## Gaps'")
    for b in blocks:
        head = b.splitlines()[0]
        m = re.match(r"(F\d+\.\d+)\s+\S", head)
        if not m:
            errors.append(f"{path.name}: heading '### {head[:50]}' must be '### F<k>.<n> <claim in one sentence>'")
            continue
        fid, where = m.group(1), f"{path.name} {m.group(1)}"
        if len(re.findall(r"^-\s*evidence:", b, re.M | re.I)) > 1:
            errors.append(f"{where}: one '- evidence:' line – put several sources on it, separated by ';'")
        if re.search(r"^(?!\s*-\s*(evidence|derived):).*«", b.split("\n## ")[0].split("\n", 1)[-1], re.M | re.I):
            errors.append(f"{where}: a «quote» off the '- evidence:' line is not checked – put every source on that one line")
        fields = dict((k.lower(), v.strip()) for k, v in re.findall(r"^-\s*(label|confidence|evidence|derived):\s*(.*)$", b, re.M | re.I))
        label = LABELS.get(fields.get("label", "").split()[0].lower() if fields.get("label") else "")
        if not label or "|" in fields.get("label", ""):
            errors.append(f"{where}: label must be measured | estimate | hypothesis (נמדד | אומדן | השערה)")
        conf = fields.get("confidence", "")
        cword = re.split(r"[\s–—\-:,]+", conf)[0].lower() if conf else ""
        if cword not in CONF:
            errors.append(f"{where}: confidence must start with high | medium | low, then why")
        elif len(conf.split()) < 3:
            errors.append(f"{where}: confidence needs its reason ('medium – one source, 2019 only')")
        ev = fields.get("evidence", "")
        if not ev:
            errors.append(f"{where}: missing '- evidence:'")
        elif ev.lower().startswith("none"):
            if label != "hypothesis":
                errors.append(f"{where}: only a hypothesis may have no evidence")
        else:
            check_evidence(ev, where, root, path)
        if label == "estimate" and not fields.get("derived"):
            errors.append(f"{where}: an estimate needs '- derived: <table/file, version or date, computation>'")
    return finding_meta(text)


def check_plan(path: Path):
    text = path.read_text(encoding="utf-8")
    hs = headings(text)
    for h in PLAN_HEADINGS:
        if h not in hs:
            errors.append(f"plan.md: missing '## {h}'")
    fronts = re.findall(r"^###\s+(F\d+)\b(.*?)(?=^###\s|^##\s|\Z)", text, re.M | re.S)
    if not fronts:
        errors.append("plan.md: no fronts ('### F1 – <title>' under '## Fronts')")
    for fid, body in fronts:
        if not re.search(r"done-when:\s*\S", body, re.I):
            errors.append(f"plan.md {fid}: needs 'done-when: <what must be found out>'")
    if re.search(r"<(the question|what this research|a part the answer|\.\.\.>)", section(text, "Question") + section(text, "Sub-questions")) or not section(text, "Question"):
        errors.append("plan.md: '## Question' or '## Sub-questions' still has template text")


def check_report(path: Path, root: Path, ids: dict, final: bool):
    text = path.read_text(encoding="utf-8")
    hs = headings(text)
    for h in REPORT_HEADINGS:
        if h not in hs:
            errors.append(f"research-report.md: missing '## {h}'")
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S).strip().splitlines()
    if not (body and body[0].startswith("# ")):
        errors.append("research-report.md: must open with its '# ' title")
    found = section(text, "Findings")
    paras = []  # paragraphs and top-level list items; an untagged line with ids supports the claim above it
    for c in re.split(r"\n\s*\n|\n(?=(?:[-*+]|\d+[.)]) |\s+(?:[-*+]|\d+[.)]) \*\*\[)", found):
        if "**[" in c:
            paras.append(c)
        elif paras and re.search(r"\bF\d+\.\d+\b", c):
            paras[-1] += "\n" + c
        elif re.match(r"\s*(?:[-*+]|\d+[.)]) ", c):
            errors.append(f"report finding '{' '.join(c.split())[:50]}…': a list item under Findings needs finding ids "
                          "(it then supports the claim above) or its own **[label · confidence]** tag and ids")
    nothing_found = not ids and any((root / "findings").glob("F*.md"))  # every front empty: Gaps says why
    if not paras and not nothing_found:
        errors.append("research-report.md: '## Findings' has no finding (each carries **[label · confidence]** and its finding ids)")
    for p in paras:
        where = f"report finding '{' '.join(p.split())[:50]}…'"
        refs = re.findall(r"\bF\d+\.\d+\b", p)
        tags = list(re.finditer(r"\*\*\[([^\]]*)\]\*\*", p))
        for i, m in enumerate(tags):  # a tag rests on the ids up to the next tag
            seg = p[m.start():tags[i + 1].start() if i + 1 < len(tags) else len(p)]
            seg_ids = [r for r in re.findall(r"\bF\d+\.\d+\b", seg) if r in ids]
            known = [ids[r] for r in seg_ids]
            rule = "a tag covers the ids after it, up to the next tag – put each tag before its claim"
            parts = [s.strip().lower() for s in m.group(1).split("·")]
            label = LABELS.get(parts[0]) if len(parts) == 2 else None
            conf = re.sub(r"^(confidence|ביטחון)\s+", "", parts[1]) if len(parts) == 2 else ""
            if not label or conf not in CONF:
                errors.append(f"{where}: tag must be **[label · confidence]**, e.g. **[estimate · high]** or **[אומדן · ביטחון בינוני]**")
            elif known and label == "measured" and any(k[0] != "measured" for k in known):
                errors.append(f"{where}: tagged measured, but {', '.join(r for r in seg_ids if ids[r][0] != 'measured')} is not – keep the findings' label ({rule})")
            elif known and RANK[conf] > max(k[1] for k in known):
                errors.append(f"{where}: confidence {conf} is above every finding it rests on ({', '.join(seg_ids)}; {rule})")
        if not refs:
            errors.append(f"{where}: name the finding(s) it rests on, e.g. (F2.3)")
        for r in refs:
            if r not in ids:
                errors.append(f"{where}: {r} is not in findings/")
    if "Method" in hs and not section(text, "Method"):
        errors.append("research-report.md: '## Method' is empty – explain each method, or write that every number is read directly from a source")
    for name in ("Contradictions", "Gaps"):
        if name in hs and not section(text, name):
            errors.append(f"research-report.md: '## {name}' is empty – write 'none found'")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # a Windows console may not print Hebrew or ✓
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    final = "--final" in sys.argv
    if len(args) != 1:
        print(__doc__)
        return 1
    target = Path(args[0]).resolve()
    if target.name == "research-report.md":
        root = target.parent
        ids = {}
        if not target.is_file():
            errors.append("research-report.md not found")
        for f in sorted((root / "findings").glob("F*.md")):
            ids.update(finding_meta(f.read_text(encoding="utf-8")))
        if target.is_file():
            check_report(target, root, ids, final)
    elif target.is_file():
        root = target.parent.parent if target.parent.name == "findings" else target.parent
        check_findings(target, root)
    else:
        root = target
        if (root / "plan.md").is_file():
            check_plan(root / "plan.md")
        else:
            errors.append("plan.md not found in the research folder")
        ids = {}
        for f in sorted((root / "findings").glob("F*.md")):
            ids.update(check_findings(f, root))
        if final:  # every front in the plan wrote its findings
            plan = (root / "plan.md").read_text(encoding="utf-8") if (root / "plan.md").is_file() else ""
            for k in re.findall(r"^###\s+F(\d+)\b", plan, re.M):
                if not (root / "findings" / f"F{k}.md").is_file():
                    errors.append(f"findings/F{k}.md not found – the front in plan.md wrote nothing; its part belongs under Gaps")
        report = root / "research-report.md"
        if report.is_file():
            check_report(report, root, ids, final)
        elif final:
            errors.append("research-report.md not found")
    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"{len(errors)} error(s). Passing proves format, labels and quotes, not that quotes support claims.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
