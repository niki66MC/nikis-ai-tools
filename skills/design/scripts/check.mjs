#!/usr/bin/env node
// check.mjs – screenshots and mechanical first-draft faults of a rendered page, for the `design` skill.
//   node check.mjs <file.html | URL> [--out <dir>]      (default out: ./design-review)
// Saves <out>/1440.png and <out>/390.png (full page) and prints the faults found at each width.
// Exit: 0 no fault, 2 faults found, 3 not run (no Playwright), 1 error.
// It reads the page only. A clean run means these faults are absent, not that the design is good.

import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { createRequire } from "node:module";

const args = process.argv.slice(2);
const target = args.find((a, i) => !a.startsWith("--") && args[i - 1] !== "--out");
const outDir = args.includes("--out") ? args[args.indexOf("--out") + 1] : "design-review";
if (!target) { console.error("usage: node check.mjs <file.html | URL> [--out <dir>]"); process.exit(1); }

let chromium;
try {
  ({ chromium } = createRequire(path.join(process.cwd(), "x.js"))("playwright"));
} catch {
  try { ({ chromium } = await import("playwright")); } catch {
    console.log("check did not run: Playwright is not installed (npm i -D playwright, then npx playwright install chromium).");
    process.exit(3);
  }
}

const url = /^https?:|^file:/.test(target) ? target : pathToFileURL(path.resolve(target)).href;
if (url.startsWith("file:") && !fs.existsSync(new URL(url))) { console.error(`no such file: ${target}`); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });

// Line height is checked on text up to 24px: display type may set tighter.
// Runs inside the page; returns [{kind, where}] for one viewport.
function audit() {
  const vw = document.documentElement.clientWidth;
  const edge = vw < 480 ? 12 : 16;
  const out = [];
  const add = (kind, el, extra = "") => {
    const text = (el.innerText || el.textContent || "").trim().replace(/\s+/g, " ").slice(0, 40);
    out.push({ kind, where: `<${el.tagName.toLowerCase()}> "${text}"${extra}` });
  };
  const ctx = document.createElement("canvas").getContext("2d");
  const visible = (el, cs) => cs.display !== "none" && cs.visibility !== "hidden" && +cs.opacity > 0 && el.getClientRects().length > 0;
  const texts = [];
  for (const el of document.body.querySelectorAll("*")) {
    if (["SCRIPT", "STYLE", "NOSCRIPT", "SVG", "svg"].includes(el.tagName)) continue;
    const own = [...el.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => n.textContent.trim()).join(" ");
    if (!own) continue;
    const cs = getComputedStyle(el);
    if (!visible(el, cs)) continue;
    texts.push({ el, cs, own, fs: parseFloat(cs.fontSize) });
  }
  // body size: the size carrying the most characters of running text
  const weight = {};
  for (const t of texts) if (t.own.length > 40) weight[t.fs] = (weight[t.fs] || 0) + t.own.length;
  const body = +Object.entries(weight).sort((a, b) => b[1] - a[1])[0]?.[0] || 16;

  for (const { el, cs, own, fs } of texts) {
    const r = el.getBoundingClientRect();
    if (fs < 12) add("text under 12px", el, ` (${fs}px)`);
    const lh = cs.lineHeight === "normal" ? fs * 1.2 : parseFloat(cs.lineHeight);
    const px = (k) => parseFloat(cs[k]) || 0;
    const inner = r.height - px("paddingTop") - px("paddingBottom") - px("borderTopWidth") - px("borderBottomWidth");
    const lines = Math.round(inner / lh);
    if (lines >= 2 && fs <= 24 && lh / fs < 1.3) add("line height under 1.3 on multi-line text", el, ` (${(lh / fs).toFixed(2)})`);
    if (lines >= 2) {
      ctx.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
      const sample = own.slice(0, 400);
      const perChar = ctx.measureText(sample).width / sample.length;
      const width = r.width - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      const chars = Math.round(width / perChar);
      if (chars > 80) add("lines over about 80 characters", el, ` (~${chars})`);
    }
    const ls = cs.letterSpacing === "normal" ? 0 : parseFloat(cs.letterSpacing);
    if (fs <= 20 && own.length > 40 && cs.textTransform !== "uppercase" && ls > 0.05 * fs) add("letter spacing over 0.05em on body text", el);
    const range = document.createRange(); range.selectNodeContents(el);
    const tr = range.getBoundingClientRect();
    if (tr.width > 0 && (tr.left < edge || tr.right > vw - edge) && cs.position !== "fixed") add(`text closer than ${edge}px to the screen edge`, el);
  }
  // structure: a style= attribute that sets more than CSS variables, and empty elements that only grow (spacers)
  for (const el of document.body.querySelectorAll("[style]")) {
    const props = [...el.style].filter((p) => !p.startsWith("--"));
    if (props.length) add("style= attribute in markup", el, ` (${props.slice(0, 3).join(", ")})`);
  }
  for (const el of document.body.querySelectorAll("*")) {
    if (el.children.length || el.textContent.trim() || /^(IMG|SVG|INPUT|TEXTAREA|SELECT|BUTTON|CANVAS|VIDEO|IFRAME|HR|BR)$/i.test(el.tagName)) continue;
    if (parseFloat(getComputedStyle(el).flexGrow) > 0) add("empty element used as a spacer", el, el.className ? ` .${el.className}` : "");
  }
  const heads = texts.filter((t) => /^H[1-3]$/.test(t.el.tagName)).map((t) => t.fs);
  const top = Math.max(0, ...heads, ...texts.map((t) => t.fs));
  if (top && top / body < 1.25) out.push({ kind: "heading-to-body step under 1.25", where: `largest ${top}px vs body ${body}px` });

  // fonts: declared faces that failed, and named families the browser does not have
  for (const f of document.fonts) if (f.status === "error") out.push({ kind: "font did not load", where: f.family });
  const generic = /^(serif|sans-serif|monospace|cursive|fantasy|system-ui|ui-\w+|-apple-system|blinkmacsystemfont|emoji|math|inherit|initial)$/i;
  const firsts = new Set(texts.map((t) => t.cs.fontFamily.split(",")[0].trim().replace(/^["']|["']$/g, "")));
  for (const fam of firsts) {
    if (generic.test(fam)) continue;
    const declared = [...document.fonts].filter((f) => f.family.replace(/^["']|["']$/g, "") === fam);
    if (declared.some((f) => f.status === "loaded")) continue;
    const w = (f) => { ctx.font = `40px ${f}`; return ctx.measureText("mmmmmmmmmmlli אבגד").width; };
    if (w(`"${fam}", monospace`) === w("monospace") && w(`"${fam}", serif`) === w("serif")) out.push({ kind: "font not available (fallback shown)", where: fam });
  }
  if (document.documentElement.scrollWidth > vw + 1) out.push({ kind: "page scrolls sideways", where: `${document.documentElement.scrollWidth}px wide in a ${vw}px window` });
  return out;
}

let browser;
let total = 0;
try {
  try { browser = await chromium.launch().catch(() => chromium.launch({ channel: "chrome" })); } catch (e) {
    console.log(`check did not run: Playwright could not start a browser (npx playwright install chromium). ${e.message.split("\n")[0]}`);
    process.exit(3);
  }
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    await page.goto(url, { waitUntil: "load", timeout: 30000 });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    const shot = path.join(outDir, `${w}.png`);
    await page.screenshot({ path: shot, fullPage: true });
    const faults = await page.evaluate(audit);
    total += faults.length;
    console.log(`\n${w}px – screenshot ${shot} – ${faults.length ? faults.length + " fault(s)" : "no faults"}`);
    const byKind = {};
    for (const f of faults) (byKind[f.kind] ||= []).push(f.where);
    for (const [kind, where] of Object.entries(byKind)) {
      console.log(`  ${kind}: ${where.length}`);
      for (const x of where.slice(0, 5)) console.log(`    ${x}`);
    }
    await page.close();
  }
} catch (e) {
  console.error(`error: ${e.message}`);
  process.exit(1);
} finally {
  await browser?.close();
}
process.exit(total ? 2 : 0);
