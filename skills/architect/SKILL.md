---
name: architect
description: "Decides how to build a product or feature before code is written: the simplest design that meets the requirements, checked by a script and reviewed by a fresh agent, ending in a TASKS.md that implement can carry out. For one feature or a whole system. Use whenever the user has a spec or a clear, non-trivial feature and asks how to build it – 'design this before coding', 'how should we build this', 'which stack', 'break it into tasks', 'תציע ארכיטקטורה', 'איך נבנה את זה', 'תתכנן לפני שכותבים קוד', 'תפרק למשימות' – and as the first step when they ask to build or add something bigger than a few lines. Not for writing the code (implement), reviewing a finished output (critique), or how it looks (design)."
---

# architect

**Output:** `TASKS.md` for `implement`. A full design adds `ARCHITECTURE.md`, short decision records (ADRs) and skeleton stubs. **Done when** the plan passes the script and the review, and the user has the report.
**Most costly mistake:** over-engineering nobody asked for: a queue, a service, a cache or Postgres because a requirement *sounded* big. Every part beyond the plain baseline (step 2) names what forces it, a requirement or a constraint quoted from the spec; a part with neither is deleted. The opposite mistake, keeping the baseline when it fails a requirement, is caught by naming that requirement.

`<skill-dir>` is this skill's folder, `<design-dir>` the design folder chosen in step 1. `python3` is `python` on Windows.

## 1. Ground

- **Requirements.** Read the spec or the request. For a whole product with no spec, first settle with the user, in one message with your recommended answers, who it is for, what it must do, what it will not do and how you will both know it works.
- **What exists.** Read the code the change touches and the project's design documents and decisions. Reuse what works. Update documents the change makes inaccurate, in place.
- **Design folder:** the one the user or the repo names, else `docs/architecture/<feature>/`, or `architecture/` for a new system. A change to an earlier design continues that folder, and a reversed decision gets a new ADR.

**Short plan or full design.** When the feature follows a pattern the repo already has, trace one working example of it from caller to implementation, compare its real inputs, outputs and data flow with the request, and run a focused check through those interfaces. If that covers the whole change, write only `TASKS.md`: above the tasks, name the example by path and symbol, the check and its result, and why the same interfaces suffice. Everything else gets the full design: a new system, a change to a contract or the data model, work that needs accounts or a deployment, or any doubt about the fit.

## 2. Full design

Sketch one design: the simplest that meets every requirement, in the existing stack, reusing what already solves each part.

- **The baseline** is the existing stack, or for a new system one process with a file or SQLite. Every part added over it is a row in `## Beyond the simplest` that names the requirement the baseline fails.
- **Do the arithmetic.** Words like "scale", "real-time" and "reliable" invite infrastructure. Work out the requirement's number (5,000 rows, 2,000 imports in 60 seconds) and size the design to it.
- **Look for** one piece of state written by two owners, two ways to do one task, a module whose interface is as big as what it hides, the same list kept by hand in two places. Fix them.
- Without a spec, write under `## Requirements` only what the request and the code imply.

## 3. Write it

From the templates in `assets/`; the script and `implement` read their headings and labels.

- **ARCHITECTURE.md:** the design, starting from how its caller uses it; what is deliberately not built; which part meets each requirement; and a test for each acceptance criterion, at the lowest level that checks the real behaviour: a unit test for pure logic, an integration test against a throwaway real database or folder for what crosses one, end-to-end only for the few flows a user must never lose.
- **`adr/NNN-<slug>.md`:** one for each decision a later reader would question.
- **Skeleton:** new types and signatures with bodies that raise "not implemented", in the repo's style. Existing code keeps working.
- **TASKS.md:** slices that each end in something testable, with their dependencies. A task holds what `implement` cannot decide alone: every file it changes, tests and lockfiles included; the interfaces it produces and uses; and a done check, one or more commands in backticks that run from the repo root, end by themselves and exit 0 only when the task works. Put only commands of two words or more in backticks there.
- **What only the user can do** (accounts, secrets, deployments, production data) is not a task. It goes under `## Operations`, as steps with what each needs and when.
- **What only the user can decide** goes under `## Open questions`, each with your recommended answer: tagged `hold`, with the tasks it blocks, when a wrong guess is expensive to undo, and `assume` otherwise. Work goes on with the recommended answers.

Write each decision once and point to it from elsewhere.

## 4. Check, review, report

```
python3 <skill-dir>/scripts/arch_lint.py <design-dir>
```

Add `--tasks-only` for a short plan. Then reread the plan as `implement` would: does it have what each task needs, and can the commands really prove the result?

Run `critique` on the plan against the request: does the code support this design, and could it be simpler? Without that skill, one fresh agent with those two questions will do. Fix what is material with the smallest change and run the script again. In a git repo, commit the plan and any skeleton on a branch, not on the default branch.

Report briefly, in the user's language. First, in a few plain lines, what they will be able to see or do when it is built. Then the design and why; what was added beyond the simplest and what forced it; what the review changed; the open questions with your answers; what they must do themselves and when; and the next step, `implement` on TASKS.md. If they asked for the thing to be built and nothing is on `hold`, go on to it.
