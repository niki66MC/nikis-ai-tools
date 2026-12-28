---
name: research
description: "Turns a question into a report you can trust: a plan with parallel fronts, findings labelled measured, estimate or hypothesis, each with a confidence and a word-for-word quote from a saved source that a script finds again, contradictions and gaps in the open, and an independent review. Use whenever an answer needs evidence from data, papers or the web – 'research this properly', 'what is really known about', 'every claim with a source and numbers', 'תחקור את זה', 'מה ידוע באמת על', 'כל טענה עם מקור ומספרים'. Not for looking up one fact, a quick overview where trust does not matter, or how a piece of code works (how)."
---

# research

**Output:** a research folder – `plan.md`, `findings/F<k>.md`, `sources/` (saved copies) and `research-report.md` – and a short reply. **Done when** `C <folder> --final` exits 0, the review is closed, and the reply says what stayed open.
**Most costly mistake:** a confident report on unverified ground: a number with no table behind it, an inference labelled as measured, a conflict resolved silently. So every finding carries its label, its confidence and a quote from a saved source (only a hypothesis may have none, and says so), and the script finds the quote in that copy. Whether the quote supports the claim is judgment: yours while you write, then the reviewer's.

`<skill-dir>` is this skill's folder; `C` is `python3 <skill-dir>/scripts/check_research.py` (`python` on Windows). Write in the question's language; the headings and field names in the templates stay as they are, because the script reads them.

## 1. Plan

One fact is answered from its source, with the passage quoted, and needs none of this. Otherwise work in `research/<yyyymmdd>-<slug>/` in the working folder. If the question already has a folder that is not `delivered`, continue it from the `Status` line in its plan.md.

First look cheaply at what can be reached: the user's files and data, and one fetch of each kind of source the question needs. Then copy `assets/plan.md` and fill it until `C <folder>` passes. Split the question into fronts that do not overlap, each about one agent's worth of work that ends at something found out, not at a number of searches; two to five is typical. Whoever works a front reads plan.md and nothing of this conversation, so what they need goes there.

Stop here once, unless nobody is there to answer: show the user the question as you understood it, the sub-questions, the fronts, what cannot be reached, and open questions with your recommended answers. This is where they steer what matters. Write their answers into plan.md.

## 2. Fronts

Give each front to a fresh agent, all at once, or work them yourself in order when there are one or two or you cannot start agents:

```text
Work front F<k> of the research plan <folder>/plan.md; read the plan first. Answer its sub-questions from primary sources and write <folder>/findings/F<k>.md in the format of <skill-dir>/assets/findings.md, with your saved sources in <folder>/sources/F<k>/. Something nobody asked about that changes how the answer reads is a finding too. A topic the answer needs outside your front goes under Gaps as `new front: <topic> – why`. Conflicting sources go under Contradictions, and what you could not find or reach under Gaps; never fill a gap from memory. Finish when `python3 <skill-dir>/scripts/check_research.py <folder>/findings/F<k>.md` exits 0.
```

A front that found nothing still writes its file, with the reason under Gaps. Then read all the Gaps: if the answer needs a `new front:`, add it, once.

## 3. Report

Write `research-report.md` from `assets/research-report.md` and the findings only, with no new research. The answer comes first, at the level asked. Then each method in plain words, so that the reader can judge whether it is sound. Then the findings as connected prose, under headings that state their answer. Each claim keeps its finding's label, confidence and any caveat that changes its reading, in the Answer too; a claim that combines findings is an estimate or a hypothesis, never measured. Every sub-question is answered or named in Gaps.

## 4. Review

When `C <folder>` passes, have the report reviewed by an agent that did not write it: `critique`, with plan.md as the decisions and the folder's path in the request, so that the critic can open the sources behind the claims the conclusion rests on. Without that skill, one fresh agent asked to do just that. A small question can end with the script; say so.

For a report that goes out to others, also have a fresh agent open the original of every source behind the Answer, not our saved copy, and compare: does it exist, does it say this, do the numbers match?

A correction rarely sits in one place. Follow it through the finding, every repeat, the numbers computed from it and the Answer. What cannot be settled moves to Gaps as an open question.

## 5. Deliver

Run `C <folder> --final` and set plan.md to `Status: delivered`. Reply with the answer in two to four lines, the method behind each main number and what it assumes, who reviewed the report and what that changed, the gaps and contradictions that change the answer, and the path.
