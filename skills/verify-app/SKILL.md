---
name: verify-app
description: "Drives the real app to check it works, after any change or before shipping: once per repo it writes a project-local verify skill (launch, drive by browser / CLI / HTTP, evidence, feature map), then checks every mapped feature (✓/✗/? report that catches regressions) or hunts for unlisted bugs (exploratory QA, replayed repro steps, handed to fix-bug). Use whenever the user wants a verification skill for a repo, the app checked end to end, a deployed URL smoke-tested, QA or edge-case hunting, or the feature map updated – 'תכין verify-app', 'תבדוק שהאפליקציה באמת עובדת', 'תעשה QA'. Not for a full product check before a launch, a one-off run or screenshot (built-in run), fixing a bug (fix-bug), PRs (ship), code or design review (critique, design), or unit tests."
---

# verify-app

**Output:** a committed project skill `<verify-dir>/` in the repo, and per run a report in `.verify-runs/<run>/` – `results.md` for check, `bugs.md` for explore – read by the user, `ship` and `fix-bug`. **Done when** the mode's report exists with evidence for every line (Create: the skill is committed and its step-3 proof passed), and anything the run started is stopped.
**Most costly mistake:** a check that passes whatever the app does – a recipe that confirms the page loaded, not that the task was saved. It turns every later ✓ into noise. Each recipe ends on a value a broken feature would change – with data where a near-miss implementation (the wrong item of several, a cache instead of storage) gives a different value.

After `fix-bug`, take its repro and proof as the starting point. It owns the cause and the fix. You own a working, isolated setup (Launch and Doctor) and coverage beyond the symptom. Use the exact repro as part of its mapped Check, with no separate replay beforehand. Keep all required feature checks.

Look for `verify-<app>/` in both project skill directories. Reuse the existing folder as `<verify-dir>`. For a new one use `.agents/skills/verify-<app>/` in Codex or `.claude/skills/verify-<app>/` in Claude Code.

Pick the mode and say which:

| Signal | Mode |
|---|---|
| no existing verify skill for this app, or the user asks for one | **Create** first, then the modes they asked for, if any |
| "does it work", before shipping, after a change, a URL to smoke-test, the map is out of date | **Check** |
| "QA", "find bugs", edge cases, weird inputs | **Explore** |

A request for both runs Check, then Explore.

Work from the repo, not from the user: ask only what you cannot observe (credentials, which of several apps). Write commands for the shell your command tool runs here, and test them there. Evidence goes to `.verify-runs/<UTC yyyymmddThhmmss>-<app>-<check|explore|create|break>/` at the repo root; add `.verify-runs/` to `.gitignore` if it is not there, and commit that line with the skill.

## Create

1. **Interview the repo.** From README, package scripts, Makefile, routes, CLI help and existing tests find: the surface a user touches (web UI, CLI, HTTP API – pick the primary one, note the rest), the command that starts it, how to drive it (an existing Playwright/Cypress/expect harness first; otherwise Playwright for web, a subprocess for CLI, HTTP for APIs), what can be observed (text, exit code, stdout/stderr, stored files or rows), and how to isolate a run (port, data dir, env). If the app does not start as checked out, fix the environment (install, build, env vars, a free port) – not the repo's files – or stop and report exactly why; a skill written against a broken base teaches wrong steps.
2. **Write the skill** from `assets/verify-template/` into `<verify-dir>/`: SKILL.md (from `SKILL.template.md`), `features/README.md`, one `features/<feature>.md` per user-facing feature. Every feature the README, routes, menus or commands promise gets a file, or a line under "Left out" with the reason; include the promises that only show over time (persists after restart, survives reload). Real selectors and commands from this repo only – no placeholders left. A helper script is worth shipping when the same multi-step drive repeats across features; show its invocation in the SKILL.md.
   **Proofs from someone who has not seen the code.** When you can launch agents, a fresh agent (description `verify-app expect-writer`) that reads only the README, the SPEC if there is one and your feature list – no source, no output of the app – writes for each sub-feature its input data and the exact value the user should then see; the recipes use those inputs and proofs. Without agents, work each proof out from the promise before the recipe first runs. A proof copied from the app's own output confirms whatever the app does (answers taken from an earlier version of a solver hid a wrong result for 30 versions).
3. **Prove it.** Run `python3 <this-skill>/scripts/check_verify_skill.py <verify-dir>` (`python` on Windows) and fix what it reports. Then follow the generated skill cold: launch, doctor, drive one feature, capture evidence, clean up, and confirm the evidence is still there. Then make it fail on purpose, in a `-break` run, on the feature whose proof you trust least – a promise that shows over time, when the map has one: copy a product file it depends on to the run dir, edit one line and save its diff there, relaunch (rebuild if the app is built), and run its recipe – it must go ✗ on its proof value, not on launch or connection. Every sub-feature that edit touches must go ✗; a ✓ there means its proof is satisfied by the start state, and it gets a stronger proof; a recipe changed after the break is broken again with its final version. Restore the copy, rebuild if built, re-run the recipe to ✓, and check `git status` shows what it showed before, plus the new skill and `.gitignore` (if changed).
4. Commit the skill (and `.gitignore`, if changed) on the current branch – if that is the default branch, on a new branch `verify-<app>` – and tell the user the path, the branch, the features mapped and what was left out.

## Check

1. Read `verify-<app>/SKILL.md` and `features/README.md`. Launch, then Doctor; a failing doctor is fixed or reported before any feature runs. With a URL instead of a local app (a deployed target), skip Launch and run only the features the index marks `smoke` – they do not write data; the report's total then counts only those.
2. Drive every feature in the index from its file, starting each from the baseline (the index says how to reset to it), and record ✓/✗/? per sub-feature with its evidence. When the check follows a report from the user, drive the action the way their words describe it (the cursor's route toward the buttons, the exact touch), not a generic hover or click: a generic one passes while the path they actually use still fails. Re-run a ✗ once from the baseline before reporting it; if the re-run passes, report `?` (flaky) with both evidence paths.
3. When a recipe fails, decide which side is wrong. The app breaks a promise the README or the user made → ✗, the map stays as it is. The map is wrong (a renamed label, a changed command) and the app does what the user is promised → fix the feature file and re-run it, and say so in the report; commit map fixes on the current branch (if that is the default branch, on a new one as in Create, unless the repo takes direct commits there) before writing the report, so its sha is the one tested. Never edit a recipe so that it passes on behaviour the user would call broken, and never edit product code in this mode.
4. Clean up (Cleanup section), then write `results.md` from `assets/results.md`. Features added to the app since the map was written go under "Not in the map" with where you saw them; when the user asked for upkeep, add them to the map and commit them the same way before writing `results.md`. Reply with the report's first line, its ✗ and ? lines, and its path.

## Explore

Load `references/explore.md` and follow it. It finds and reports; it never fixes product code, because `fix-bug` first writes a test that fails on the bug and a fix here would skip it. End by listing the bugs in severity order with "→ fix-bug" for the user to pick; an unattended caller hands the critical and high ones to fix-bug itself.

## Gotchas

- **Kill only what you started, and all of it.** Killing by process name or port takes down the user's own dev server; killing only the PID you got leaves the real server running when the launch went through a wrapper (`npm run`, `uvicorn --reload`, a shell job). Start it in its own process group (`setsid` on Linux) and stop the group (`kill -- -<pid>`; on Windows `taskkill /PID <pid> /T /F`), then confirm the port is free.
- **Ready is not "the process is up".** Wait for the doctor's real signal (health endpoint answers with the right version, prompt printed); for web pages wait for the element or value the recipe reads, not for a fixed delay.
- **A pipe hides the exit code.** Capture a CLI's exit code, stdout and stderr separately; `cmd | tee` reports tee's 0.
- **Live targets are shared.** On a deployed URL write nothing – no sign-ups, no orders – unless the user named a test account for it.
