---
name: project-memory
description: "Keeps a project's memory in its own git repo, so that an agent with only a clone (Claude Code or Codex, on any computer) knows where the project stands: sets a repo up (a Memory section in AGENTS.md, files under memory/, a check script), moves scattered notes into it, tidies it, and tests whether a fresh agent gets the project right. Use whenever the user wants the project's memory in the repo, or is tired of explaining the project again – 'set up project memory', 'make the agent remember this project', 'would a new agent understand where we are', 'תקים זיכרון פרויקט בריפו', 'תסדר את הזיכרון של הפרויקט', 'האם סוכן חדש יבין איפה הפרויקט עומד'. Not for explaining code (how) or for an assistant's own private memory feature."
---

# project-memory

**Output:** a repo whose `AGENTS.md` and `memory/` files let a fresh agent with only a clone say what is being built, why the recent decisions were made, what really works and where to continue. **Done when** `python3 memory/tool/memory.py check` exits 0 (`python` on Windows), and after moving notes in, a cold-start test finds no wrong or missing material fact.

Day-to-day reading and writing needs no skill: the Memory section in the repo says how, and agents follow it. This skill is for the jobs around it:

| The user wants | Do |
|---|---|
| memory in a repo that has none | 1 Set up |
| notes from other places moved into the repo | 1, then 2 Move in, then 4 |
| the memory cleaned up, or `check` prints `TIDY due` | 3 Tidy |
| to know whether a fresh agent would get the project right | 4 Cold-start test |

`<skill-dir>` is this skill's folder. Work on a branch, and leave the merge to the user or the repo's rules. In a repo other people can read, everything written here is published to them: leave out what they should not see, and ask when unsure.

## 1. Set up

1. **Entry.** Add `<skill-dir>/assets/agents-memory-section.md` to `AGENTS.md` at the repo root (create it if there is none) and put in the real default branch. Codex reads that file by itself; Claude Code reads `CLAUDE.md`, so make `@AGENTS.md` its first line, creating it if needed. Lines in an existing `CLAUDE.md` that hold for every agent move to `AGENTS.md`; lines only for Claude stay.
2. **Files.** The table in that section says what to read when. Point each row at the file that already holds that knowledge. Only where nothing does, create `memory/STATE.md`, `memory/decisions.md` or `memory/areas/<area>.md` from `<skill-dir>/assets/`, and fill them from what the repo shows: README, code, `git log`, the tests run now. What you do not know is written as unknown, and no placeholder stays. An area earns a row when a fresh agent working there would get something wrong without it; fewer is better.
3. **Tool.** Copy `<skill-dir>/scripts/memory.py` and `<skill-dir>/assets/task.template.md` into `memory/tool/`, in the same commit.
4. **Check.** `python3 memory/tool/memory.py check` exits 0. Then show the user STATE.md: they see at once what you got wrong, and only they know what waits for them.

- **Gotcha:** agents take these rules literally, from whatever branch they stand on. Name the branch instead of "this branch", and give every permission its condition.

## 2. Move in

The memory is written from the sources themselves, never from a summary of them.

1. **Collect** unchanged copies in a folder outside the repo: old notes, plans, decisions, hand-offs, another tool's memory of this project. List what could not be reached. Secrets, personal data and raw chats stay out.
2. **Write** State, decisions and areas from them:
   - An old index is a map, not a source. Work from the detailed files, newest first.
   - Check every fact about where something is, or which version it has, against git or the code before you write it. This is where the wrong facts come from.
   - Each fact gets one home. Each decision line names its source: a commit, a PR or a document.
   - A document the memory sends an agent to is copied to `memory/reference/`.
   - A contradiction the sources cannot settle goes under "Waiting for the owner" in STATE.md, with both versions.
   - The user's personal working rules do not belong in the repo.
3. **Test** (section 4). Once the change is merged, leave one line in the old place that says where the memory lives now, and keep the old notes as they are.

## 3. Tidy

This changes the memory only; anything else you notice goes into your reply.

- Copy `memory.py` and `task.template.md` from this skill over `memory/tool/`.
- Run the check with `--base origin/<default branch>` and settle every warning, or say in the line why it stays.
- Read State against the repo and rewrite what is no longer true. It is the current state, never a log.
- Go through the task records. Finished: give its lasting facts a home and delete it. Finished but waiting for something: add `Stays open: <why>`. "Working" with nobody on it: write what is true now.
- Move a decision about one area into that area's file. Delete lines a later one replaced, rows whose file is gone, and reference copies nothing points at.

## 4. Cold-start test

1. **Questions.** Copy `<skill-dir>/assets/cold-start-questions.md` to a folder outside the repo and add a few short questions on facts you have checked yourself: names, versions, places, states.
2. **Reader.** Clone the branch into a new folder and have a fresh agent answer from that clone alone, with nothing from you: `claude -p "<questions>"` or `codex exec --sandbox read-only "<questions>"` run inside it, or a new agent told to stay inside it.
3. **Compare** each answer with git, the code and the sources. A fact is material when an agent would act wrongly without it. When much depends on the result, let another fresh agent do the comparing.
4. **Fix the memory** at the cause of each miss and ask the same questions once more. What is still wrong then goes to the user.
