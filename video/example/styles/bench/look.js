// The bench: flat painted shapes under one lamp, seen straight on. Red belongs to the fault and to nothing else.
// Everything here is drawn from numbers it is given, so a film can ask for any second in any order.
export const INK = { wall: '#24463f', peg: '#1b3731', bench: '#b9803f', benchEdge: '#8d5d2b', tyre: '#1d2324', tread: '#333c3d', rim: '#d9d3c1', steel: '#c3cbc6', hub: '#8c9692', brass: '#e2ab3f', paper: '#f6ecd4', fault: '#e4502e', shade: '#0f211d' }
const FONT = 'Zilla Slab'
export const load = () => new FontFace(FONT, 'url(/node_modules/@fontsource/zilla-slab/files/zilla-slab-latin-700-normal.woff2)').load().then(f => document.fonts.add(f))

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const ease = x => { x = clamp(x); return x * x * (3 - 2 * x) }
/** Comes in fast and settles, like a thing put down on a bench. */
export const land = x => 1 - (1 - clamp(x)) ** 3
const round = (c, x, y, w, h, r, fill) => { c.fillStyle = fill; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill() }

export function wall(c) {
  c.fillStyle = INK.wall; c.fillRect(0, 0, 1080, 1920)
  c.fillStyle = INK.peg; for (let y = 60; y < 1500; y += 90) for (let x = 45; x < 1080; x += 90) { c.beginPath(); c.arc(x, y, 7, 0, 7); c.fill() }
  c.fillStyle = INK.bench; c.fillRect(0, 1500, 1080, 420); c.fillStyle = INK.benchEdge; c.fillRect(0, 1500, 1080, 26)
  c.fillStyle = '#a8712f'; for (const [x, y, w] of [[60, 1600, 420], [560, 1660, 380], [180, 1760, 520], [760, 1810, 260]]) c.fillRect(x, y, w, 7)
}

/** The wheel from the side. pluck(i) -> how far spoke i swings just now, in pixels; `loose` is the spoke at fault, `found` 0..1 paints it. */
export const SPOKES = 20
export const spokeAngle = i => -Math.PI / 2 + (i + .5) * 2 * Math.PI / SPOKES
export function wheelSide(c, { x = 504, y = 960, r = 440, pluck = () => 0, loose = -1, found = 0 } = {}) {
  const ring = (radius, width, colour) => { c.strokeStyle = colour; c.lineWidth = width; c.beginPath(); c.arc(x, y, radius, 0, 7); c.stroke() }
  c.save(); c.translate(16, 20); ring(r, 62, INK.shade); c.restore()
  for (let i = 0; i < SPOKES; i++) {
    const a = spokeAngle(i), lean = (i % 2 ? 1 : -1) * .42, from = [x + 46 * Math.cos(a + lean), y + 46 * Math.sin(a + lean)], to = [x + (r - 46) * Math.cos(a), y + (r - 46) * Math.sin(a)]
    const swing = pluck(i), side = [-Math.sin(a) * swing * 2, Math.cos(a) * swing * 2], mid = [(from[0] + to[0]) / 2 + side[0], (from[1] + to[1]) / 2 + side[1]]
    const red = i === loose ? found : 0
    c.lineCap = 'round'; c.lineWidth = 8 + 8 * red; c.strokeStyle = red > .5 ? INK.fault : INK.steel
    c.beginPath(); c.moveTo(...from); c.quadraticCurveTo(...mid, ...to); c.stroke()
    c.save(); c.translate(...to); c.rotate(a); round(c, -16, -9, 34, 18, 5, red > .5 ? INK.fault : INK.brass); c.restore()
  }
  ring(r - 34, 30, INK.rim); ring(r, 54, INK.tyre); ring(r + 14, 5, INK.tread)
  c.fillStyle = INK.hub; c.beginPath(); c.arc(x, y, 60, 0, 7); c.fill(); c.fillStyle = INK.paper; c.beginPath(); c.arc(x, y, 18, 0, 7); c.fill()
}

/** The wheel from the front, between the brake pads. `turns` rolls the tread; `out` moves the tyre sideways; `rub` 0..1 heats the pad it touches. */
export function wheelFront(c, { turns = 0, out = 0, rub = 0 } = {}) {
  const x = 504 + out, half = 92, top = 500, low = 1560
  round(c, 504 - 262, 640, 524, 74, 37, INK.hub); round(c, 504 - 262, 640, 62, 420, 28, INK.hub); round(c, 504 + 200, 640, 62, 420, 28, INK.hub)
  round(c, x - half + 16, top + 20, half * 2, low - top, 92, INK.shade)
  round(c, x - half, top, half * 2, low - top, 92, INK.tyre)
  c.save(); c.beginPath(); c.roundRect(x - half, top, half * 2, low - top, 92); c.clip()
  for (let k = 0; k < 16; k++) { // blocks of tread go round a drum: slow at the edges, quick in the middle
    const a = ((k / 16 + turns) % 1) * Math.PI, y = (top + low) / 2 - Math.cos(a) * (low - top) / 2, h = 52 * Math.sin(a)
    for (const s of [-1, 1]) round(c, x + s * 44 - 30, y - h / 2 + s * h * .3, 60, h, 8, INK.tread)
  }
  c.restore()
  for (const s of [-1, 1]) round(c, s < 0 ? 504 - 208 : 504 + 116, 880, 92, 150, 16, s > 0 && rub > .3 ? INK.fault : INK.paper)
}

/** A brass pick that plucks. */
export function pick(c, x, y, angle) {
  c.save(); c.translate(x, y); c.rotate(angle); c.fillStyle = INK.shade; c.beginPath(); c.moveTo(8, 8); c.lineTo(-34, -108); c.quadraticCurveTo(8, -140, 50, -108); c.closePath(); c.fill()
  c.fillStyle = INK.brass; c.beginPath(); c.moveTo(0, 0); c.lineTo(-42, -116); c.quadraticCurveTo(0, -150, 42, -116); c.closePath(); c.fill(); c.restore()
}
/** The spoke key: a round steel tool that grips the nipple at (x, y) and turns. */
export function key(c, x, y, angle) {
  c.save(); c.translate(x, y); c.rotate(angle); round(c, -26, -96, 52, 104, 14, INK.shade); round(c, -34, -104, 52, 104, 14, INK.steel); c.fillStyle = INK.steel; c.beginPath(); c.arc(-8, -130, 58, 0, 7); c.fill()
  c.fillStyle = INK.wall; c.beginPath(); c.arc(-8, -130, 26, 0, 7); c.fill(); c.restore()
}

/** The words, painted on the wall above the work: cream slab letters, one or two rows, always in the same place. */
export function caption(c, now) {
  if (!now) return
  const size = 74, words = now.text.split(' '); c.save(); c.font = `${size}px "${FONT}"`; c.textAlign = 'center'; c.fillStyle = INK.paper
  let rows = [now.text]
  if (c.measureText(now.text).width > 740) { // break where the two rows are most even
    const cuts = words.map((_, i) => [words.slice(0, i).join(' '), words.slice(i).join(' ')]).slice(1), wide = p => Math.max(...p.map(s => c.measureText(s).width))
    rows = cuts.sort((a, b) => wide(a) - wide(b))[0]
  }
  rows.forEach((s, i) => c.fillText(s, 504, (rows.length > 1 ? 356 : 396) + i * 80)); c.restore()
}
