---
name: ship
description: "Takes finished code to a reviewed pull request: runs the tests the change touches, opens the PR with its proof, has one fresh agent that did not write the code review the diff, fixes what is really wrong, and stops when the PR is ready to merge. Merges, and checks the deployment, only when the user asked for the merge. Asked only to review a PR, it reports and changes nothing. Use whenever the code is done and the user says 'ship', 'ship it', 'open a PR', 'babysit the PR', 'review this PR', 'ship it and merge', 'תפתח PR', 'תעלה את זה כ-PR', 'תבדוק את ה-PR', 'תמזג לבד'. Not for writing the change (implement, fix-bug), judging a document, plan or design (critique), or checking the whole app (verify-app)."
---

# ship

**Output:** an open PR whose body shows what was tested and what an independent reviewer found, with everything that blocks it fixed. **Done when** the PR is ready to merge (or merged, when asked), or stopped at a named blocker, and the report says which.
**Most costly mistake:** calling code tested or reviewed when that happened to an earlier version of it. So Proof and Review each name the commit they cover, and every later commit brings them up to date.

The repo's own rules come first: read its `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md` and PR template for the base branch, commit style, checks and who may merge. What follows fills in what they leave open.

## What the request allows

| The user asked for | You may |
|---|---|
| ship, open a PR, babysit a PR | commit and push this task's branch, open the PR, fix findings, answer comments on it. Stop at **Ready to merge**. |
| the merge too, in their own words | the same, then merge once step 6 is clean, and check the deployment |
| only a review | read. No push, comment, label or merge. Do step 4 in a temporary worktree of the PR's head and give the findings to the user; if you did not write the code, you may be the reviewer yourself. |

Never push to the default branch, force-push a branch others use, or bypass branch protection. Even with a yes to the merge, ask first when it would delete or rewrite live data, spend money, or do anything else that cannot be undone.

## 1. Start

Find the base: the branch the repo merges work into, else the default branch. `git fetch`. On the default branch, create a branch first. Commit only this task's changes, leaving the user's unrelated ones alone. Bring the base in, so that the tests and the review see what will merge: rebase a branch only you have used, merge the base into one that is already shared. If this branch already has a PR, continue it from whatever is missing.

## 2. Test

Run the typecheck and the tests that exercise the changed files, or the whole suite when it is quick or the change reaches most of it. Only docs changed: say so, no tests.

- A failure is evidence. Find its cause; do not rerun it hoping for green. Only an infrastructure error the log names (network, a lost runner) gets one retry.
- Red on the base too, with the same failure, and this PR does not touch it: leave it, and name it in the PR.
- You think the test itself is wrong: read `references/wrong-test.md` before you touch it.
- What this change made false in the README or docs is fixed in the same PR.

## 3. Open the PR

Read the diff once as a stranger would, for leftovers, secrets and private details. The title says why the change matters. The body follows the repo's template, else `assets/pr-body.md`, and opens with the problem in the user's terms, then the fix:

- ❌ "Removed implicit workspace carry-over from every new-thread entry point"
- ✅ "My 'new worktree' default was ignored when I started a thread from an existing one. Now it always applies."

Push, then `gh pr create --base <base> --title … --body-file <file>`. On another host use its own tool. With no host that has PRs, push the branch if there is a remote, keep the body in a file outside the repo, and do the rest the same way; the report then says there is no PR.

## 4. Review

Start one fresh agent that did not write the code and gets none of your conversation; for a large or risky change, on the strongest model and effort you can give it. If you cannot start agents, say that you reviewed it yourself and that this is not independent. The brief, filled in:

```text
You review a change you did not write. Goal: <the user's request in one or two sentences>. Repository: <path>, base <sha>, head <sha>; the change is `git diff <base>...<head>`. Tests run: <commands and result>.
<Only when there is a plan:> Plan: <paths>. Is each of its requirements in the diff, whole and read correctly, and does the diff add anything they do not ask for? Changed on purpose: <the author's rulings, or none>.
Read the diff and the code it touches, follow changed behaviour into its callers, and run a focused check where a claim needs one. Do not edit the repository or post anywhere.
Where the change touches them, look at: who can do what, and whether outside input can alter a query, a command or a path; whether data can be lost; what changes in production; for a screen, keyboard use, labels, contrast and narrow widths.
Each finding names file:line, the input or state that triggers it, and its evidence. State its severity as it is: if it needs unusual conditions, say so first. When it is one case of a pattern, name every place. If you are not sure it is real, check it or leave it out: a false blocker costs a whole round.
Not findings: code that looks wrong but is correct, taste, what a linter or the tests already catch, general hardening nobody asked for.
Report 1. What blocks: a defect this change introduces or worsens that a user can reach, a goal or requirement it misses, or a rule of the repo it breaks. 2. Follow-ups: anything else real, including defects that were there before.
End with one line: `verdict: nothing blocks` or `verdict: blocked by <numbers>`.
```

Put the verdict, the commit it covers and what happened to each finding under Review in the PR body. If no review could run, write that; a review that did not happen is never written as a pass.

## 5. Fix and look again

- Check each finding against the code before acting on it. Fix what blocks by its cause, with the smallest change. The rest is listed under Follow-ups or answered with a reason, and starts no further round.
- After a repair: run the tests it touches, push, bring Proof up to date, and have a fresh agent read only the repair (`git diff <reviewed>..<new>`), its callers and the findings so far. Two questions: is each blocker fixed, and did the repair break anything? Three repairs at most; if something still blocks then, stop and bring it to the user with the options.
- A later commit that changes no behaviour (a typo, a clean merge of the base that leaves this PR's own diff as it was) keeps the review; say so in a line. Any other gets the same short look.
- Comments on the PR from people and bots are findings too. Answer each, and resolve its thread when it is handled.

## 6. Ready, or merged

The PR is ready when, on its current head, all of this holds: Proof and Review cover it, every check passed, no change request, unanswered comment or unresolved thread is open, and GitHub can merge it. Read that from the live PR, not from memory:

```
gh pr checks <n> --watch
gh pr view <n> --json headRefOid,isDraft,mergeable,mergeStateStatus,reviewDecision,comments,reviews
gh api graphql -f o=<owner> -f r=<repo> -F n=<n> -f query='query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){reviewThreads(first:100){nodes{isResolved path line comments(first:3){nodes{author{login} body}}}}}}}'
```

Run a long wait in the background. A red check: read its log, reproduce it locally, fix the cause.

**Asked to merge:** `gh pr merge <n> --squash|--merge|--rebase --match-head-commit <full head sha>`, with the method the repo uses. If merging deploys, wait for the deployment of that commit and check the live result, with the project's `verify-<app>` skill when it has one. If the deployment or the live check fails, open a revert PR and put it first in the report; do not push another fix on top.

## 7. Report

First line, the state: **Ready to merge** / **Merged** / **Merged and live** / **Reviewed, nothing changed** / **Blocked:** what is needed. Then the link, what was tested and what was not, what the reviewer found and what became of it, decisions you made for the user, and what is left for them.
