// What a script can judge about film.mp4. LOOK is a question for whoever watches, not yet a fault. Beauty, humour and clarity need a person.
import { existsSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { CLEAR, H, W, facts, ffmpeg, film as folder, read } from './tools.mjs'
import { browser, open, photo } from './draw.mjs'

/** The same second drawn twice, in a different order, must be the same picture. */
async function pure(path, duration) {
  const app = await browser(), dir = mkdtempSync(join(tmpdir(), 'film-')), at = [.12, .37, .58, .83].map(k => +(k * duration).toFixed(2)), off = []
  try {
    const shots = await Promise.all([at, [...at].reverse()].map(async times => { const { page } = await open(app, path), out = {}; for (const t of times) out[t] = await photo(page, t, 'png'); return out }))
    for (const t of at) {
      const [a, b] = await Promise.all(shots.map(async (s, i) => { const f = join(dir, `${i}-${t}.png`); writeFileSync(f, s[t]); return ffmpeg(['-v', 'error', '-i', f, '-vf', 'scale=270:480,format=gray', '-f', 'rawvideo', '-'], { binary: true }) }))
      if (a.some((x, i) => Math.abs(x - b[i]) > 8)) off.push(t)
    }
  } finally { await app.close(); rmSync(dir, { recursive: true, force: true }) }
  return off
}

export default async function check(target) {
  const path = folder(target), film = join(path, 'film.mp4'), marks = read(path, 'marks.json'), aim = read(path, 'film.json').loudness ?? -14, report = []
  if (!existsSync(film)) throw Error('there is no film.mp4: run the mix step first')
  const say = (ok, text) => report.push(`${ok ? 'ok  ' : 'LOOK'} ${text}`)
  const [f, log, off] = await Promise.all([facts(film),
    ffmpeg(['-i', film, '-vf', 'blackdetect=d=0.3:pix_th=0.03,freezedetect=n=-62dB:d=1.5', '-af', 'silencedetect=n=-50dB:d=1.2,loudnorm=print_format=summary', '-f', 'null', '-']), pure(path, marks.duration)])
  const all = re => [...log.matchAll(re)].map(m => (+m[1]).toFixed(1)).join(', ')
  say(f.width === W && f.height === H, `${f.width}x${f.height}, ${f.fps} frames a second, ${f.seconds.toFixed(1)} s`)
  const loud = +/Input Integrated:\s+(-?[\d.]+)/.exec(log)?.[1]; say(Math.abs(loud - aim) < 1.5, `loudness ${loud} LUFS, meant to be ${aim} (the apps play at about -14; under 10 s the number is rough)`)
  for (const [name, found] of [['black picture', all(/black_start:([\d.]+)/g)], ['nothing moves for 1.5 s or more', all(/freeze_start: ([\d.]+)/g)], ['no sound for 1.2 s or more', all(/silence_start: (-?[\d.]+)/g)]]) say(!found, `${name}: ${found ? `from ${found} s` : 'never'}`)
  say(!off.length, off.length ? `the same second drawn twice differs at ${off.join(', ')} s: the scene remembers something, so parts drawn apart will not fit` : 'the same second is always the same picture')
  const words = marks.lines.flatMap(l => l.words)
  if (words.length) {
    say(words[0].start <= .8, `first word at ${words[0].start.toFixed(2)} s`)
    const pace = words.length / words.at(-1).end * 60; say(pace >= 120 && pace <= 200, `${pace.toFixed(0)} words a minute, pauses included (150 to 180 suits a film carried by talk; slower where the viewer has to think)`)
  }
  // look.jpg: twelve moments, with a frame around the part that the apps leave uncovered.
  const { left, right, top, bottom } = CLEAR
  await ffmpeg(['-v', 'error', '-i', film, '-vf', `fps=12/${f.seconds},drawbox=x=${left}:y=${top}:w=${right - left}:h=${bottom - top}:color=red:t=6,scale=360:-2,tile=6x2:padding=6:color=0x777777`, '-frames:v', '1', '-q:v', '3', join(path, 'look.jpg')])
  writeFileSync(join(path, 'report.txt'), report.join('\n') + '\n')
  console.log(report.join('\n')); console.log(`\nNow open look.jpg: words and faces belong inside the red frame. Then watch film.mp4 once with sound and once without, at phone size.`)
}
