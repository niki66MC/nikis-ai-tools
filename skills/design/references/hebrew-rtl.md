# Hebrew and RTL

Read before designing when the page is in Hebrew (or mixes Hebrew and another language). A Hebrew page is designed Hebrew-first, not an English layout flipped at the end.

## Faces

Hebrew families on Google Fonts, checked against the google/fonts repository on 2026-11-02 (re-check availability and weights before you commit; outside Google Fonts, Israeli foundries sell and give away more faces: check the license, self-host).

- **The defaults (need a reason, like Inter in English):** Heebo, Assistant, Rubik, Open Sans Hebrew, Arimo, Alef, Varela Round, Secular One, Noto Sans Hebrew. They are on most Israeli sites and templates, so a page set in one of them reads as unchosen.
- **Serifs and text faces:** Frank Ruhl Libre (classic book and newspaper; common in editorial), David Libre, Noto Serif Hebrew, Libertinus Serif, Cardo (scholarly, full niqqud and cantillation), Bona Nova.
- **Display:** Suez One (heavy serif), Bellefair (light, high-contrast), Karantina (condensed, posters), Handjet (modular, pixel), Rubik's display family (Rubik Mono One, Rubik Dirt, Rubik Glitch… loud by design; use only as a deliberate signature).
- **Sans with character:** Miriam Libre (narrow, classic Israeli signage feel), IBM Plex Sans Hebrew (precise; good body for tools and data), Lunasima, Fredoka (rounded, playful).
- **Scripts and hands:** Noto Rashi Hebrew (Rashi script: Jewish texts and commentary), Solitreo (historic Ladino cursive), Gveret Levin, Playpen Sans Hebrew, Amatic SC.

Choose like any face: from the subject's world (its signage, print, era), in the register of the mode. Pair with a Latin face of matching color and size; Hebrew usually looks smaller at the same size, so check visually and adjust with `size-adjust` or a separate size.

## Type

- Hebrew has no capitals: the all-caps eyebrow becomes tracked small text, which is the same tell. Emphasis is weight or size.
- Hebrew has no true italic; a slanted Hebrew is a fake oblique. Do not use italic for emphasis or for "editorial" flavor.
- Do not track Hebrew body text; letter-spacing breaks word shapes.
- Give text with niqqud more line-height (about 1.8+) so marks do not collide.

## Direction

- `<html lang="he" dir="rtl">` on the document; flex and grid then flow right-to-left on their own.
- Logical properties: `margin-inline-start`, `padding-inline-end`, `inset-inline-start`, `border-inline-start`, `text-align: start`. Physical `left`/`right` read backwards in RTL.
- Mirror what points in the reading direction: arrows, chevrons, back/next, progress, sliders, breadcrumbs. Do not mirror logos, media play buttons, clocks, checkmarks, or numbers.
- Numbers, phone numbers, dates, code, URLs and Latin product names stay LTR inside Hebrew text. Wrap mixed or user-supplied strings in `<bdi>` or `dir="auto"` so punctuation does not jump to the wrong end.
- Tables start on the right (the first column is the rightmost). Chart axes: decide on purpose and keep one direction across the page.
- Check the mobile screenshot specifically: RTL bugs (a stuck `left: 0`, an unmirrored icon, a sentence ending in a stray period on the left) show there first.
