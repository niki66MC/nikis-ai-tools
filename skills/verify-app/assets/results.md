<!-- Check-mode report. Fixed: the first line `verify: …` and the symbols ✓ ✗ ?. Total = sub-features in scope, ✗ and ? included (on a URL, the smoke ones). `+dirty` when the tree had uncommitted changes other than a just-created `.claude/skills/verify-<app>/`. `Ran on` names the OS and shell; say in the reply when that differs from the user's machine. ✗ and ? lines first. Delete this comment. -->
verify: <passed>/<total> passed[, <x> failed][, <y> not checked] – <app> @ <git short sha>[+dirty][ – <url>]
Ran on: <OS, shell>

✗ <feature>/<sub-id> – <what happened instead> – <evidence path>
? <feature>/<sub-id> – not checked: <why>; <what would check it> | flaky: ✗ then ✓ – <both evidence paths>
✓ <feature>/<sub-id> – <the value observed> – <evidence path>

Map changes in this run: <file – what was wrong in the map – evidence the app is right> | none
Not in the map: <feature seen – where> | none
