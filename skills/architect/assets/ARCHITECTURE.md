# Architecture: <name>
<!-- Read by implement and the user. Fixed: the headings and the header lines (arch_lint.py reads them); "## Requirements" only when there is no SPEC. Keep each section to the decisions it carries. Leave this note out of the written file. -->

Spec: <SPEC path relative to this folder, or absolute; or "derived below – not a spec">
Level: <feature | system>

## Requirements
<!-- Only without a SPEC. One per line: "- FR1: …", "- NFR1: …", "- AC1 (FR1): …" – arch_lint.py reads this form. -->

## Context
<what exists already, and what already solves which sub-problem>

## Design
<data model, parts and their one owner each, main flows; the caller's usage first; what the request implies but is deliberately not built, and what would change if it were>

## Beyond the simplest
| Part | Forced by |
|---|---|
| <part not in the baseline> | <FR/NFR/AC ID, or Constraint: "<4+ words quoted from the SPEC>" / Edge case: "<4+ words quoted from the SPEC>"> |
<!-- Or the single line: None – the design is the baseline. -->

## Trace
| Requirement | Met by |
|---|---|
| FR1 | <part> |

## Test plan
| AC | Test | Level | Task |
|---|---|---|---|
| AC1 | <test name or check> | <unit|integration|e2e|manual> | T1 |

## Operations
<!-- Only when the work needs accounts, secrets, a deploy, real devices or a production data change: numbered steps for the user, each with what it needs and when ("before T2", "after T5"). Otherwise leave the section out. -->

## Open questions
<!-- Numbered, each with a default and a tag hold/assume; a hold ends with the tasks it blocks ("– blocks T2, T4"); unattended: "Ruling: <what> – <why> – <cost if wrong>". If none: "None." -->
