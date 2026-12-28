---
name: how
description: "Explains how a part of a codebase works and why it is shaped that way, before you change code you did not write: the flow with file:line references, a diagram when several parts interact, the reasons found in git history and PRs, what to touch and watch before a change, and 'known' kept apart from 'inferred'. Use whenever the user asks 'how does X work', 'איך X עובד', 'תסביר לי את הקוד הזה', 'walk me through', 'מאיפה מגיע', 'where is X handled', 'למה זה בנוי ככה', 'מה ישבר אם אשנה את', or asks to be oriented in an unfamiliar repo or module. Not for something broken or throwing (fix-bug), how to build something new (architect), executing a plan (implement), or research outside the code (research)."
---

# how

**Output:** an explanation the user can act on before changing the code: the answer first, then how it works with `path:line` references, a diagram when three or more parts interact, why it is shaped this way, and what to watch before changing it. Every claim is either read in the code (cited) or marked inferred with its basis. **Done when** the question is answered, every cited `path:line` passes `scripts/check_refs.py`, and gaps are named rather than filled.
**Most costly mistake:** a fluent, confident explanation of code that was not read – an invented function, a cache that does not exist, a reason the history never states. The user changes code on the strength of it. Read before you claim; when the question assumes something, check it before explaining it.
Start each subagent's description with `how reader`.

Write to the user in their language; code names, paths and diagram labels stay as in the code. This skill only reads – it changes no code.

## 1. Scope the question

Find the target (symbol, file, feature, flow) and whether a change is in view. If the question can be read more than one way, state your reading in one line and go on; the user can redirect. Look up the entry point yourself (grep, the README, the repo's AGENTS.md or CLAUDE.md) instead of asking.

| The question | Path |
|---|---|
| one function, file or narrow behaviour; the answer fits in a few files | **Narrow:** you read and answer, no agents |
| a subsystem, a request end to end, a cross-cutting feature, an unfamiliar repo as a whole | **Wide:** 2–4 explorers, then you synthesise |

When unsure, take narrow; widen if the trail leaves the files you expected.

- **Gotcha:** the question names something ("where is the DNS cache", "why does it retry 3 times") → a search finds nothing and the temptation is to explain the nearest similar thing as if it were it → say plainly that it does not exist (or does not behave that way), what you searched, and what the nearest real thing is.

## 2. Read the code

**Narrow:** read the target and follow calls in and out until the behaviour is explained – callers, callees, config that changes it, and the tests that pin it (tests often state intent the code does not).

**Wide:** split the question into 2–4 angles that do not overlap (e.g. entry and routing / core logic / storage and I/O / config and errors). Launch one explorer per angle in a single message with `references/explorer-brief.md` (each gets the other angles too, so the seams are covered once), read-only. Then reconcile their reports yourself: merge overlaps, and where they disagree, open the code and decide. Explorers report what they read; you own every claim you pass on.

- **Gotcha:** subagents cannot launch subagents → when you are yourself a subagent, run the wide path alone, angle by angle, and note that in one line under Not known.

## 3. Find why it is shaped this way

When the question asks why or a change is in view, anchor the code in its history. If `git rev-parse --is-shallow-repository` prints `true`, blame and log stop at the cut – say so under Not known instead of citing them.

```
git log --follow --oneline -15 -- <file>   # recent changes through renames, PR numbers in subjects
git log -L <start>,<end>:<file> --oneline  # the history of these lines
git blame -L <start>,<end> <file>
git log -S'<exact text>' --follow --oneline -- <file>  # the commit that introduced the text, when blame shows a move
git log -1 --format=%B <commit>            # the full message
gh pr view <n> --json title,body,comments  # when gh works and a PR number appears
```

Code comments, docstrings, tests, commit messages and PR bodies are the evidence. Blame names the last commit that touched a line, which may only have moved it – check its diff (`git show <commit> -- <file>`) before crediting it with the text. Code shows what it does, not why: "it does X, so the author wanted X" is an inference. Report only history that bears on the question – one or two commits for a narrow "why", more only when the reason is the point. If the history says nothing, say what you looked at.

## 4. Write the explanation

Use only the sections the question needs, in this order, and say each point once – the walkthrough adds to the answer rather than restating it, and the diagram stands in for prose rather than repeating it. A narrow "how" question usually needs the first two, and the others only when their condition holds:

- **The answer** – two to four sentences that answer what was asked.
- **How it works** – the flow in prose, step by step, naming functions with `path:line` (path relative to the repo root, written out in full in every reference). Snippets only when a line is the point.
- **Diagram** – when three or more parts interact: a plain-text block (boxes and arrows, code names as labels, under ~20 nodes; split a bigger one). Mermaid only when the user asks or the answer goes to a file.
- **Why it is this way** – each reason with its source (commit, PR, comment, test).
- **Before you change it** – only when a change is in view: where to make it, what else calls or depends on it, the tests that guard it, the invariants to keep.
- **Not known** – what the question needs that neither the code, its docs nor its history settles, and where you looked. A source you could not reach gets one line, not an account of the attempts.

Label each claim by what backs it: cited `path:line` or commit = known; **inferred** = your reading, with its basis in the same sentence ("inferred: …, because …"). Words like "because", "designed to", "the reason is" need a citation, or the inferred label with its basis, next to them. A claim about all or none ("only", "every", "never") is known only after a search that would have found the exception; say what you searched, or mark it inferred. When the user's question embeds a guess ("I assume it's for performance?"), check it like any other claim.

## 5. Verify, then deliver

```
python3 <skill-dir>/scripts/check_refs.py <answer.md> --root <repo>   # python on Windows
```

Write the answer to a scratch file and run the check; fix or remove every reference it rejects. It proves each `path:line` exists and is in range and each cited commit exists, not that the line says what you claim – reopen each cited range and confirm it contains the line that shows the claim; a range a few lines off is the usual error.

Deliver in the chat. Save to a file only when the user asks, or when it is too long to read in the chat – then give the path and the short answer.
