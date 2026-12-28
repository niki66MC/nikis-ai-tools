---
name: write-prompt
description: "Writes, improves or refactors instructions a model will act on – a subagent brief, a thread's or workflow's prompts, a scheduled task, a system prompt, CLAUDE.md lines, the text of a skill – so the receiver understands the goal and is left to reason. Use whenever an agent is about to delegate or hand work on, writes instructions for a model, or the user asks 'תכתוב פרומפט ל-', 'תנסח בריף לסוכן', 'תכתוב הוראות ל-thread', 'תשפר את הפרומפט הזה', 'write the brief for the subagent', 'improve this prompt'. Not for a skill's files, scripts, triggers and tests or reviewing a finished document (critique)."
---

# write-prompt

**Output:** the simplest instructions that let their receiver understand the job well enough to do it the way the user means. **Done when** the receiver would understand what is wanted and why, has what it cannot find out alone, and is left to decide the rest.

Everything starts from understanding the real purpose: what the user is actually trying to achieve, which can be broader or narrower than their words. Get that right first, asking when it is unclear, and write it in your own words so the receiver understands it as you do. The principles below serve that.

The receiver is there to think: the more of the method the instructions fix in advance, the less of its reasoning is used, and the more the result depends on the writer having foreseen everything.

## Principles

1. **Write for the actual receiver.** Consider which model runs it and what it starts with: some receivers have only the prompt and what their setup loads, others run inside a session that already has the context. Tell it what is settled (and how you know it, where that helps it judge), what you only assume or guess (say so, so it is not taken as fact or as where to start), and what is still open for it. Add what else it cannot know – boundaries, where things are, and how to check its work when a check exists – and point to what it already has instead of restating it.
2. **Leave the judgment and reasoning to it.** Say what the work is for and, when the output is itself the product, what makes it good; leave open how to get there, and how to lay out the answer unless a script or another step depends on its exact form. Lists of criteria or steps on work that needs judgment replace thinking and miss the cases nobody foresaw. A requirement you made up becomes a rule the receiver obeys, so a requirement goes in when the user or a fact calls for it.
3. **Be exact only where exactness is the point** – a format another step reads, a name, a hard boundary – and explain the rest with its reason. Few things in instructions are truly absolute; written as absolutes ("never", "only", "every", capitals), they make the model bend the work to fit them, often into something more complex. Write a default and its reason; where the instructions stay in use (a skill, CLAUDE.md), a rule that really cannot bend is better held by a check, hook or script.
4. **Keep it coherent and current.** Instructions that pull against each other make a careful model spend its reasoning reconciling them; remove the conflict, or say which aim wins. Wording added to push older models to try harder is usually over-applied by current ones; keep it where a run shows this receiver needs it.
5. **Read it as the receiver would,** including the most literal reading of each sentence. Cut a sentence the receiver would do as well without, and rewrite one that could be misread.

## Changing instructions

Change the cause, not the symptom: find the line that produces the behaviour and change it. A rule per symptom turns instructions into a list of edge cases; the better fix is usually a clearer idea that covers them. To improve a whole text, start from what it is for, not from its lines: what serves that purpose stays, in whatever shape is now simplest. Reshape or remove before you add. A change to instructions that keep running is judged by the receiver's output over several runs, including cases it was not aimed at; one run is noise.
