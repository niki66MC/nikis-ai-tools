---
name: design
description: "Gives a product, page or screen a look that does not read as generated – colour, type, copy and how they meet in code – using existing components for small edits or three directions for a new look, then a review of the usual first-draft problems on the rendered page. Two levels: a quick look, or a full design system. Use whenever the user wants something designed, redesigned, reviewed or made to look good, or a design system – 'תעצב לי', 'דף נחיתה', 'זה נראה כמו AI', 'כיוונים עיצוביים', 'שיהיה יפה', 'תבנה לי דיזיין סיסטם', 'תבדוק את העיצוב', landing page, dashboard UI, 'make this look less generic'. Not for software or system architecture (architect), broken behaviour (fix-bug), checking the app still works (verify-app), charts, slide decks, PDFs with fixed designs, or going over a whole existing product element by element, its hover and press answers or its motion."
---

# design

**Output:** a design that fits the request and the product – on a Claude Design canvas, in the project's code, or as a Design System artifact – with its colours and fonts as tokens and its voice written down. **Done when** the rendered page was checked and reviewed and the user has the link, the screenshots and what was not checked.
A subagent's description starts `design <role>`.

Claude already designs well. Generated designs go wrong in four places: colour and type picked by reflex, both wired into the code by hand, copy that could belong to any site, and nobody looking at the rendered page. This skill keeps those choices deliberate and adds the look. Read `references/color-and-type.md` before choosing a new look, `references/copy.md` before writing any visible text, and `references/hebrew-rtl.md` for Hebrew. Talk to the user in their language.

**Two levels.** *Quick look* (default): something needs to look good without a long design process. *Design system*: the user asks for one, or several products or pages will share the look. Use step 2 when choosing a new look. *Review only* (review or diagnose an existing look): step 1's reading, then step 4, reporting what fails rather than redesigning, and fixing what the user picks.

## 1. Understand the look

Read what exists: brand colours and fonts, tokens, a design system (also the user's Claude Design systems), sibling pages, the project's voice notes, and `~/.claude/design-taste.md` (the user's earlier picks). Decide the surface, because the rules differ: a **work screen** (tool, dashboard, app) spends colour on action and status and keeps a compact type scale and plain functional copy; a **selling page** (landing, brand) can go bolder in colour and type and persuades with facts.

For a small change, identify what the user wants to do and find the closest working example in the product. Reuse its components, tokens, text style and behaviour. If none fits, start with the platform or library default. Go straight to implementation and rendered review, without a style interview, mood boards or new design files. Respect explicit requests for alternatives.

For a new look ask, once, only what characterises the look and you could not find, each question with your recommended answer: who uses it and where (that decides light or dark), the feel in three words, what it must not look like, what is fixed (logo, brand colours, a font), and – when the page carries copy – the real material: what it is, for whom, the facts and prices. A piece inside an existing system skips step 2: design it with that system's tokens, fonts and voice only, and leave its design files as they are; a value it lacks is proposed to the user, not added.

## 2. Three quick directions

Show three directions, one small artboard each, on one Claude Design canvas (Artifact `quickstart`, intent `design`) or one HTML page when that tool is unavailable.
- the palette with its roles and its colour strategy;
- the type pair, set as the headline and a short paragraph written in the direction's voice (who speaks to whom, one "this, not that" pair);
- one small fragment of the real product (a button row, a card, a table header) in those tokens.

Make them differ in strategy, type voice and tone, not only in hue. One is the category's standard look done really well; the other two take a position from the subject. Offer them as options: name each, say in one line what it bets on, recommend one. A full mockup only when the user asks or a fragment cannot show the choice.

Stop for the pick: the user picks, mixes ("A's colours with B's type"), or comments on the canvas. Then add one line to `~/.claude/design-taste.md` (date, project, chosen, rejected, why in their words). Called by another skill, or told not to ask: go on with your recommendation and say it is provisional.

## 3. Design

- **Quick look:** design the screens on the canvas, or build them in the project's code when that is the deliverable, with existing or chosen tokens as the one source of truth (`color-and-type.md` → In code) and record a new voice only when defining one. Keep to what the user asked; offer additions instead of building them.
- **Design system:** start a Design System artifact (Artifact `quickstart` with intent `other`, then the Design System type) and follow its instructions: primitive and semantic tokens, light and dark, the type scale, the voice card, and the components the product needs, each with a preview. In a repo, the same tokens also go into the code's theme file.
- For a standalone design without an Artifact tool or Design type, build an HTML page and show screenshots instead of a link.
- Follow a fitting in-product pattern for routine interactions. When a choice changes the user's workflow or what they can undo, compare familiar products and explain the trade-off. Show meaningful alternatives side by side with a recommendation if the decision is open. Respect the caller’s rules for unattended work.

## 4. Review, deliver

Run `node <skill-dir>/scripts/check.mjs <html file or URL>`: it saves screenshots at 1440 and 390 px wide in `design-review/` and lists the mechanical faults – text under 12px, line height under 1.3, lines over about 80 characters, a heading-to-body step under 1.25, tracked body text, text against the screen edge, fonts that did not load, sideways scroll on a phone, `style=` attributes and empty spacer elements. Then look at the screenshots yourself: first each screen as a whole, to its edges and not only the new part – its balance, where the eye goes, what lies over what – then element by element, and go through the review lists in `color-and-type.md` and `copy.md`; an existing component the work puts in a new place goes through them too, as if it were new. Fix what fails and run it again; after two fix rounds, what is still open goes into the delivery. For a canvas, take screenshots with a browser tool when you have one. Without Playwright the script says so: say the check did not run.

**Design system:** run `critique` on screenshots and files with the user’s request verbatim.

Deliver the link, the final screenshots, what the review fixed, and what was not checked (widths, states, real photos or facts still missing). The user's ok ends it.
