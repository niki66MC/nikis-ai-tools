<!-- Drawn from a survey of public design skills and systems: Impeccable (github.com/pbakaus/impeccable, © Paul Bakaus, Apache License 2.0), Radix Colors, Material, Tailwind, WCAG, Anthropic's frontend-design and the other public design skills it compares. Rewritten, not copied. -->
# Colour, type, and how they meet in code

No source shows that any rule here makes a page look better; they are the points the strongest skills and design systems agree on. Generated pages give themselves away by choices nobody made. Make each one on purpose, and the rest follows.

## Colour

- **Work in OKLCH** (equal lightness steps look equal across hues) and keep each colour inside the display's gamut.
- **Strategy first, colours second.** *Restrained*: tinted or pure neutrals and one accent kept rare – most tools and products. *Committed*: one colour owns large regions. *Full palette*: 3–5 colours, each with a job. *Drenched*: the ground itself is the colour. A work screen spends colour on action, selection and status; a selling page may go to Committed or beyond. No fixed percentage: the accent is rare enough when it still points somewhere.
- **The hue comes from the subject or the client's brand,** not from the category ("finance is blue") and not from the framework's default palette.
- **Roles, each with its "on" colour:** ground and 2–3 surfaces, primary and secondary text, accent (action, focus, selection), border, and success / warning / error / info; every surface names the text colour that sits on it. Radix's 12 steps are a good map: 1–2 backgrounds, 3–5 component fills by state, 6–8 borders, 9–10 solid fills, 11–12 text.
- **Neutrals** may be pure grey or lean slightly toward the brand hue; both are legitimate, pick one. On a coloured surface, secondary text is a darker step of that surface, not grey.
- **Scales:** keep hue, vary lightness, lower chroma toward white and black. **Combining:** colours that sit together share lightness and chroma and move in hue; colours that must be told apart differ in lightness, not only hue.
- **Dark mode is a second mapping of the same roles,** not an inversion: ground around OKLCH L 0.13–0.19, elevation shown by a lighter surface, text a step softer than white. Do not desaturate the accent by reflex – check it on the dark ground and adjust only if it vibrates.
- **Light or dark comes from the use scene** (who, where, what light), not the category.
- **Contrast is measured:** WCAG 2 – body text and placeholders 4.5:1; large text (about 24px regular or 18.5px bold, not 18px) 3:1; controls, icons and focus rings 3:1. Colour is never the only signal.

## Type

- **By surface:** a work screen can use the system UI stack or one solid interface face – speed and legibility beat personality. A selling page gets a face chosen for it.
- **Choosing a face (procedure, not a list):** write three concrete voice words for the brand as a physical object ("a museum caption", "a diner receipt"); write down the three fonts you would reach for by reflex and drop them; pick from a real catalog (Google Fonts, or a foundry when licensing allows); if the pick is one of the reflexes, start over. Lists of banned fonts rotate every few months – the procedure is what holds. Claude Design's own neutral default (Inter with Space Grotesk) is a reflex too.
- **One family first;** at most two, clearly different (serif + sans, condensed display + wide body), each with a fixed role. Two similar sans faces fight.
- **Scale:** few sizes. As a start, a ratio of 1.125–1.2 on a work screen and 1.25 or more on a selling page; the eye decides. Body about 16px in rem; measure 45–75 characters; line height shrinks as type grows and lines shorten (body about 1.5, display near 1), and opens up for long lines and light text on dark; all caps get 5–12% letter spacing, body text none. Fluid `clamp()` for selling-page headings only.
- Hebrew: `hebrew-rtl.md`.

## Signs of a generated page

Signs, not proof: each is fine when the brief asks for it. The fix is a choice made for this subject – not the opposite trope, which becomes the next default.
- **Colour nobody chose:** purple-to-blue or cyan gradients on dark; cream ground with terracotta or clay (near #D97757) and a high-contrast serif; near-black with one acid-green or neon accent; the framework's default hues (Tailwind blue-600, violet-600).
- **Template chrome:** a tracked all-caps label above every heading; one word of a headline in italic or another colour; "A · B · C" meta lines; 01 / 02 / 03 on things that are not a sequence; "→" welded to every button.
- **The card kit:** identical cards in a row, a card inside a card, an icon in a rounded square above each heading, a coloured border on one side, one radius and the same soft shadow on everything.
- **Unstyled browser surfaces** (next section): the cheapest sign that a page was assembled, not designed.

## In code

- **Two token layers.** Primitives hold values (the OKLCH steps, font stacks, spacing steps, radii); semantic roles (`--surface-1`, `--on-surface`, `--accent`, `--text-body`) are defined again for each theme; components use only roles. No literal colour, font or spacing in a component; the framework's default palette is turned off.
- **Each layer its own job.** Structure in HTML, style in CSS, behaviour in JS: no `style=` in markup; state reaches CSS as a class or `data-` attribute, and a value only script knows as a CSS variable (`el.style.setProperty('--x', …)`); a media or container query over a width flag in JS; native controls (`<input type="checkbox">`, `<select>`, `<dialog>`, `<details>`) over hand-built ones.
- **Spacing by role.** Padding inside a box (the component's own); `gap` between siblings (the parent's, the default); margin only for `auto` (push or centre), prose flow (one parent rule such as `* + *`) or a justified negative bleed. A component never sets its own outer margin; no empty spacer elements.
- **Type tokens by role,** each with family, size, weight, line height and tracking.
- **Fonts:** load only the weights used, `font-display: swap`, a fallback `@font-face` with matched metrics (`size-adjust`, ascent and descent overrides) so the swap does not jump; preload the body weight only.
- **No theme flash:** set the theme before first paint (a class on `<html>` from a tiny inline script, or `prefers-color-scheme`).
- **Theme what the browser draws:** `::selection`, `caret-color`, `accent-color` on form controls, the focus ring, scrollbars, `color-scheme`; `font-variant-numeric: tabular-nums` in tables; `text-wrap: balance` on headings, `pretty` on body.

## Review: the first-draft problems

On the screenshots at desktop and phone width, besides what `scripts/check.mjs` reports:
- every text passes contrast, including placeholders, disabled text and text on images;
- the hierarchy reads at a glance: one clear primary action, sizes and weights not too close;
- spacing has a rhythm: related things tight, groups apart, more space above a heading than below;
- one system: one button pair, one card style, one radius scale; no stray literal colour, font or spacing, no `style=`;
- hover, visible keyboard focus, disabled, empty, error and loading states exist where they apply;
- dark mode, if any, is composed, not inverted;
- none of the signs above slipped in, and the page could only belong to this subject.
