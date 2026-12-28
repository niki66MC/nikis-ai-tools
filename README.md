# Niki's AI tools

[עברית](README.he.md)

Two things I use with Claude Code and Codex, shared so that you and your agent can build your own version.

- **[Skills](#install-the-skills)**: eleven routines for building software with an agent, from a plan to a reviewed pull request. You install them once.
- **[video/](video/README.md)**: how to make good short films together with agents. A small free kit that runs on your computer, the principles we work by, which tools are worth it, and how to grow a style of your own.

![Four moments from the sample film: a wheel hits its brake, one spoke is found loose, a key tightens it, the wheel runs straight](video/example/wobble.jpg)

## Make films

Open Claude Code or Codex in an empty folder and tell it:

> Clone https://github.com/niki66MC/nikis-ai-tools, copy its video folder here, read README.md in it, set up the kit and show me the sample film. Then help me find my own style.

You need [Git](https://git-scm.com/downloads) and [Node.js](https://nodejs.org/) 20 or newer.

Your copy is yours: updates here never touch it.

## Install the skills

A skill is a folder with a text file, `SKILL.md`, that tells the agent how to do one kind of work: what to look at first, what to check, what to hand back. Most of it is judgment written down; small scripts check what a script can.

You need [Claude Code](https://code.claude.com/docs/en/setup) or [Codex](https://learn.chatgpt.com/docs/codex/cli), either one, with Git and [Python](https://www.python.org/downloads/) 3.10 or newer. In a terminal, for Claude Code:

```
claude plugin marketplace add niki66MC/nikis-ai-tools
claude plugin install friends@nikis-ai-tools
```

For Codex:

```
codex plugin marketplace add niki66MC/nikis-ai-tools
codex plugin add friends@nikis-ai-tools
```

Then start a new session and ask for what you want in your own words; the agent picks a skill when your request fits it. To call one by name, type `/friends:how` in Claude Code or `$friends:how` in Codex.

**Start with `how`.** It changes nothing. In a project you know, ask: *how does login work here?*

## What each one is good for

**Build**
- **[architect](skills/architect/SKILL.md)**: before you build something that is more than a few lines. It finds the simplest design that does the job and splits it into tasks.
- **[implement](skills/implement/SKILL.md)**: carries out that plan, test first, one commit per task. Stop whenever you like; the next session continues from the file it keeps.
- **[ship](skills/ship/SKILL.md)**: takes finished code to a pull request with proof that it works and a review by an agent that did not write it. It stops before merging unless you ask for the merge.

**Fix and check**
- **[fix-bug](skills/fix-bug/SKILL.md)**: makes the bug happen, finds where it really starts, fixes it there and shows the same test passing.
- **[verify-app](skills/verify-app/SKILL.md)**: runs your app and checks each feature the way a user would, or goes looking for bugs nobody reported.
- **[critique](skills/critique/SKILL.md)**: an honest second opinion on anything you made, from an agent that did not make it. It fixes only what is really wrong. If you have both Claude Code and Codex, each can review the other.

**Understand**
- **[how](skills/how/SKILL.md)**: explains how a part of a codebase works and why, with the exact lines, before you change it.
- **[research](skills/research/SKILL.md)**: answers a question with a source and a quote behind every finding, marks what is only a guess, and says what it could not find out.

**Make**
- **[design](skills/design/SKILL.md)**: designs a page or screen, or reviews one, so that it does not look generated.
- **[write-prompt](skills/write-prompt/SKILL.md)**: writes instructions for another agent that say what you mean and leave it room to think.
- **[project-memory](skills/project-memory/SKILL.md)**: keeps what a project is, what was decided and what is next in its own repo, so a new session does not start from zero.

**What to expect.** A strong model already does much of this well without skills, and my own tests so far found no clear jump in quality. What you get is a steady routine: the same care every time, and work that stops and shows you proof.

**What they do on your computer.** They work in your project, and several start other agents, which uses more of your plan. `architect`, `implement`, `fix-bug` and `verify-app` commit on a branch; `fix-bug` may set your uncommitted changes aside for a moment, tells you, and puts them back. `project-memory` adds instructions to your repo that later sessions follow, such as to commit when they stop, and to push if you allow it. `ship` pushes a branch and opens a pull request. `critique` keeps its notes in your temporary folder and can send the work to the other tool too, if you have both. `design` remembers the looks you picked in `~/.claude/design-taste.md`.

Some need more: `ship` uses the [GitHub CLI](https://cli.github.com/) to open pull requests (sign in once with `gh auth login`); `design`, and `verify-app` on web apps, use [Node.js](https://nodejs.org/) and [Playwright](https://playwright.dev/) in your project (`npm i -D playwright`, then `npx playwright install chromium`).

## Updates

Automatic updates bring instructions and scripts I changed to your computer, and your agent follows them before you have read them. So decide:

- **Claude Code** updates only when you run these two commands. For automatic updates: `/plugin`, **Marketplaces**, `nikis-ai-tools`, **Turn on auto-update**.

  ```
  claude plugin marketplace update nikis-ai-tools
  claude plugin update friends@nikis-ai-tools
  ```

- **Codex** fetches the newest version each time it starts. To stay on a version you have read, add `--ref <commit>` to the `marketplace add` line (remove it first if it is already installed), with a commit from [this list](https://github.com/niki66MC/nikis-ai-tools/commits).

## Read them, change them

Please read a skill before you trust it; each is a page or two of plain English. They are written for how I work, and the best version for you is one you changed. Copy a skill's folder to `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex) and edit the copy, or ask your agent to. It answers to its short name, without `friends:`, and updates leave it alone. The original stays installed beside it, so call yours by name when you want to be sure: `/how` in Claude Code, `$how` in Codex.

## Remove

```
claude plugin marketplace remove nikis-ai-tools
```

```
codex plugin remove friends@nikis-ai-tools
codex plugin marketplace remove nikis-ai-tools
```

## Licence

[MIT](LICENSE) for what I wrote: use it, change it, pass it on, and keep the licence text with it. What others made keeps its own licence: the four sounds in `video/example/sounds` are by Kenney and stay [CC0](video/example/sounds/LICENCE-kenney.txt), and the kit's tools are listed [here](video/TOOLS.md#in-the-kit).
