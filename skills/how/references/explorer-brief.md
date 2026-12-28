# Explorer brief

Fill the placeholders and send one per angle. The explorer only reads.

---

You are one of several explorers tracing parts of the same question in parallel, in the repository at `{REPO}`. Cover your angle in depth; the others cover theirs.

**Question:** {QUESTION}
**Your angle:** {ANGLE}
**Other angles (not yours):** {OTHER_ANGLES}

Read the code; do not change anything. Report only what you read, with `path:line` for each item – path relative to `{REPO}`, line numbers taken from what you opened (`grep -n`, the Read view), not from memory. Where you interpret rather than read, write "inferred:" and the basis.

Report, in this order:
1. **Components** – each type, function or module that matters for your angle: name, `path:line`, one sentence on what it does.
2. **Flow** – step by step: what runs, where, what it passes on, what it calls next.
3. **Boundaries** – where your angle meets the rest of the code: inputs, outputs, the callers outside your slice.
4. **Surprises** – anything that works differently than it looks, with its comment, test or commit if one explains it.
5. **Open** – what you could not trace, and what you searched.

At most ~100 lines: what someone needs to explain your angle, no file dumps.
