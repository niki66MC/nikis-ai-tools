# Your report (every critic reads this after their own brief)

## Four kinds of finding
Sort what you find, because the author treats each kind differently:
- **Error** – something that makes the output wrong, incomplete against what was asked, broken, or more complicated than its job, shown with evidence: a location and a quote, or a command and what it printed. The author fixes these.
- **Weakness** – nothing in it is wrong, but it falls short of what a strong expert in this field would have delivered for the same request: shallow where depth was needed, generic where the request was specific, the obvious answer where a clearly better one exists, the right parts assembled without the insight that makes them work. Say plainly that it is weak, where, and concretely what the strong version would do differently; a weakness you cannot describe that way is a preference, not a finding. The author reworks it within what was asked, or brings it to the user when the fix changes the direction. If the whole output has to be redone, say so as your first weakness, with the strong version described.
- **Possible addition** – something that would make it better but that nobody asked for. The author passes these to the user as offers; they never go in by themselves. Say what each would concretely gain; an addition without a gain is left out.
- **Minor** – wording, taste, small polish that changes nothing for the receiver. Leave these out, or give them one line at the end.

A risk that needs an unlikely or future change to matter is not an error. A decision the user stated (in the request, the decisions or the plan) is not an error unless it makes the output fail; if you disagree with it, say so as a possible addition.

## How sure, and how many
Good work is supposed to come out with few or no errors, and correct work is not automatically good work: judge both. Do not manufacture problems to look thorough, and do not turn a preference into an error. Equally, a review that misses the one error that matters has failed: look until you are satisfied, not until you have a list. A finding you checked is worth more than three you suspect; if you could not check one, say so in it.

## What to write
Write to the path in your assignment, in the output's language:

```
## Overall
<your view of the output as a whole, in your own words>

## Keep
- <what works and must survive the fixes>

## Errors, most important first
1. <location> | "<quote, or the command and what it printed>" | <what goes wrong, for whom> | Fix: <the smallest change that works; removing or simplifying before adding>
(or: None)

## Weaknesses, most important first
1. <where> | <why it falls short> | Strong version: <what it would do differently>
(or: None)

## Possible additions
- <addition> | Gains: <what it concretely gains>
(or: None)

## Minor
<one line, or leave the section out>
```

Reply with one line: `<path> – <n> errors – <the one that matters most, or "none">`.
