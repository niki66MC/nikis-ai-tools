# When you think a failing test is itself wrong

The agent that has to get to green is the wrong one to rule alone that the test is mistaken. So before you change, loosen, skip or remove it, a fresh agent checks (description `<skill> test-check`).

This is about a test you believe is mistaken, including one left behind by someone's earlier change. It is not about a test that asserts what your own task was asked to change, or one you are still writing: update those as part of the work.

Give the checker this brief, filled in. Leave your own conclusion out, so that its answer is worth having:

```text
A test fails and we need to know what is wrong: the test, the code, both, or something around them such as setup or environment.
Repository: <path> at <commit, and any uncommitted change that matters>. Test: <file and name>. Run it with: <command>. What it exercises: <code paths>.
Intended behaviour: <the request, SPEC, docs, or commit or PR that states it, by path or link; "not stated anywhere I found" if so>.
Work in a scratch copy and leave the repository as it is. Decide from the intended behaviour, not from what the code happens to do.
If the test is wrong, give the smallest correction that still protects that behaviour, and show with real output that it passes now and fails when you break the behaviour on purpose. If nothing the test protects is intended any more, say so and show where that was decided.
Answer: `wrong: test | code | both | other | cannot tell`, then the evidence.
```

- **The test is wrong:** apply the correction, and put the verdict with its evidence in the commit message or report, so nobody has to check it again.
- **Anything else:** the test stays as it was (restore it if it was already changed) and you go on from what the checker found. If the intended behaviour is stated nowhere, or you still disagree, that is a question for the user.
- **You cannot launch agents:** leave the test as it is, finish what does not depend on it, and return the test, its failure and your reason to whoever gave you the work; they run this check.
