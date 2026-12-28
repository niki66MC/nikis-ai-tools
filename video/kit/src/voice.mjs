// film.json -> voice.wav + marks.json. The voice is the clock of the film: the picture takes its times from the marks.
//   "recording": "take.mp3"   one reading of all the lines in order, yours or an actor's; it is cut between the lines where it is quietest
//                             (English, because the times of its words come from a model that knows English)
//   a "recording" on a line   a file for that line alone, in any language; outside English the words share the line's time by their length
//   nothing                   a free local voice reads each line in English, good for finding the timing
//   --silent                  no sound; the times are guessed
import { writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { RATE, film as folder, read, sound, writeWav } from './tools.mjs'

const quiet = seconds => new Float32Array(Math.max(0, Math.round(seconds * RATE)))
const split = text => text.trim().split(/\s+/)
const resample = (a, from, to) => { const n = Math.floor(a.length * to / from), out = new Float32Array(n); for (let i = 0; i < n; i++) { const x = i * from / to, k = Math.floor(x); out[i] = a[k] + ((a[k + 1] ?? a[k]) - a[k]) * (x - k) } return out }
/** Every line at one loudness, so that music and sounds can be set against the voice once. */
function level(a) {
  const hop = RATE / 50, loud = []
  for (let i = 0; i + hop <= a.length; i += hop) { let sum = 0; for (let k = i; k < i + hop; k++) sum += a[k] ** 2; loud.push(sum / hop) }
  const top = Math.max(...loud), said = loud.filter(x => x > top * .01), gain = 10 ** (-22 / 20) / Math.sqrt(said.reduce((x, y) => x + y, 0) / said.length)
  return a.map(x => { const y = x * gain, over = Math.abs(y) - .7; return over > 0 ? Math.sign(y) * (.7 + .25 * Math.tanh(over / .25)) : y })
}
const trim = a => { const first = a.findIndex(x => Math.abs(x) > .008), last = a.findLastIndex(x => Math.abs(x) > .008); return a.slice(Math.max(0, first - RATE / 100), last + RATE / 25) }

const english = l => /^[\p{Script=Latin}\P{L}]*$/u.test(l.say)
const share = (words, seconds) => { const all = words.reduce((n, w) => n + w.length + 2, 0); let n = 0; return words.map(w => [n / all * seconds, (n += w.length + 2) / all * seconds]) }

async function readings(spec, path, silent) {
  const lines = spec.lines.filter(l => l.say), out = new Map()
  if (silent) {
    for (const l of lines) { let t = 0; const spans = split(l.say).map(w => { const from = t; t += .13 + .045 * w.length; const end = t; if (/[.,?!:;—]["”’]?$/.test(w)) t += .16; return [from, end] }); out.set(l, [quiet(t), spans]) }
    return out
  }
  const foreign = lines.find(l => !english(l) && (spec.recording || !l.recording))
  if (foreign) throw Error(`"${foreign.say}" is not English: give that line its own "recording", one file for the line`)
  const { say, align } = lines.some(english) ? await import('./speech.mjs') : {}
  if (!spec.recording) {
    for (const l of lines) {
      const read = l.recording ? { samples: await sound(join(path, l.recording)), rate: RATE } : await say(l.say, { voice: l.voice ?? spec.voice, speed: l.speed ?? spec.speed })
      const a = trim(level(resample(read.samples, read.rate, RATE))), words = split(l.say)
      out.set(l, [a, english(l) ? await align(resample(a, RATE, 16000), words) : share(words, a.length / RATE)])
    }
    return out
  }
  const a = trim(level(await sound(join(path, spec.recording)))), spans = await align(resample(a, RATE, 16000), lines.flatMap(l => split(l.say)))
  let from = 0, n = 0
  for (const l of lines) {
    const count = split(l.say).length, mine = spans.slice(n, n += count); let cut = a.length
    if (n < spans.length) { // the quietest hundredth of a second between this line and the next
      let least = Infinity
      for (let i = Math.floor(mine.at(-1)[1] * RATE), end = Math.max(i + 1, spans[n][0] * RATE); i < end; i += RATE / 100) { const sum = a.slice(i, i + RATE / 100).reduce((x, y) => x + Math.abs(y), 0); if (sum < least) { least = sum; cut = i } }
    }
    out.set(l, [a.slice(from, cut), mine.map(([s, e]) => [s - from / RATE, e - from / RATE])]); from = cut
  }
  return out
}

export default async function voice(target, { silent } = {}) {
  const path = folder(target), spec = read(path, 'film.json'), said = await readings(spec, path, silent), r = x => +x.toFixed(3)
  const track = [quiet(spec.lead ?? .2)], lines = []; let t = track[0].length / RATE
  for (const line of spec.lines) {
    const [a, spans] = said.get(line) ?? [quiet(line.hold ?? 1), []], start = t, end = t + a.length / RATE
    const shown = split(line.show ?? line.say ?? ''), same = shown.length === spans.length
    // A caption written differently from what is said (90% / ninety percent) shares the time of the whole line.
    const words = spans.length ? shown.map((w, i) => { const [s, e] = same ? spans[i] : [i, i + 1].map(k => k / shown.length * a.length / RATE); return { w, start: r(t + s), end: r(Math.min(end, t + e)) } }) : []
    lines.push({ id: line.id, start: r(start), end: r(end), words })
    console.log(`${start.toFixed(2).padStart(6)} to ${end.toFixed(2).padStart(6)}  ${line.id.padEnd(10)} ${line.say ?? '(no words)'}`)
    const gap = quiet(line.gap ?? (spec.recording ? 0 : spec.gap ?? .25)); track.push(a, gap); t = end + gap.length / RATE
  }
  track.push(quiet(spec.tail ?? 1)); const all = new Float32Array(track.reduce((n, a) => n + a.length, 0)); let i = 0; for (const a of track) { all.set(a, i); i += a.length }
  writeWav(join(path, 'voice.wav'), all)
  const marks = { duration: r(all.length / RATE), lines }
  writeFileSync(join(path, 'marks.json'), JSON.stringify(marks, null, 1) + '\n')
  console.log(`${marks.duration} s${silent ? ', without a voice' : ''}`)
}
