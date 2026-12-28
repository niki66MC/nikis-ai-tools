// picture.mp4 + voice.wav + film.json's sounds and music -> film.mp4, and captions.srt for the upload.
//   "sfx":   [{ "at": "line.start+0.2", "file": "/example/sounds/tap.ogg", "db": -8, "pitch": 1 }]    also line.end, or plain seconds
//   "music": { "file": "bed.mp3", "db": -18, "from": 0, "duck": 7 }                                 duck: how many dB it steps back under the voice
// A file name that starts with / counts from the folder that holds the kit; any other name counts from the film's folder.
import { existsSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { RATE, ROOT, ffmpeg, film as folder, read, sound, writeWav } from './tools.mjs'
import { cut } from '../page/captions.js'

const gain = db => 10 ** (db / 20)
const clock = s => new Date(Math.round(s * 1000)).toISOString().slice(11, 23).replace('.', ',')

const subtitles = lines => cut(lines).map(({ words }, i) => `${i + 1}\n${clock(words[0].start)} --> ${clock(words.at(-1).end)}\n${words.map(w => w.w).join(' ')}\n`).join('\n')

export default async function mix(target) {
  const path = folder(target), spec = read(path, 'film.json'), marks = read(path, 'marks.json'), n = Math.round(marks.duration * RATE)
  if (!existsSync(join(path, 'picture.mp4'))) throw Error('there is no picture.mp4: run the draw step first')
  const place = file => file.startsWith('/') ? join(ROOT, file) : join(path, file), out = new Float32Array(n * 2)
  const when = at => {
    if (typeof at === 'number') return at
    const [, id, edge, shift] = /^([\w-]+)\.(start|end)\s*([+-]\s*[\d.]+)?$/.exec(at) ?? [], line = marks.lines.find(l => l.id === id)
    if (!line) throw Error(`no line for the sound at "${at}"`)
    return line[edge] + +(shift ?? '0').replace(/\s/g, '')
  }
  const voice = await sound(join(path, 'voice.wav')); for (let i = 0; i < Math.min(n, voice.length); i++) { out[i * 2] += voice[i]; out[i * 2 + 1] += voice[i] }
  if (spec.music) {
    const { file, db = -18, from = 0, duck = 7 } = spec.music, a = (await sound(place(file), { channels: 2 })).subarray(Math.round(from * RATE) * 2), size = a.length / 2
    const spoken = marks.lines.filter(l => l.words.length).map(l => [l.start - .12, l.end + .15]), ease = 1 / (.18 * RATE); let low = 0
    for (let i = 0; i < n; i++) {
      const t = i / RATE; low += Math.max(-ease, Math.min(ease, (spoken.some(([s, e]) => t >= s && t < e) ? 1 : 0) - low))
      const g = gain(db) * (1 - low * (1 - gain(-duck))) * Math.min(1, t / .15, marks.duration - t)
      for (const c of [0, 1]) out[i * 2 + c] += a[(i % size) * 2 + c] * g
    }
  }
  for (const s of spec.sfx ?? []) {
    const a = await sound(place(s.file), { rate: Math.round(RATE / (s.pitch ?? 1)), channels: 2 }), first = Math.max(0, Math.round(when(s.at) * RATE)), g = gain(s.db ?? -10)
    for (let i = 0; i < a.length && first * 2 + i < out.length; i++) out[first * 2 + i] += a[i] * g
  }
  const peak = out.reduce((m, x) => Math.max(m, Math.abs(x)), 0); if (peak > .98) for (let i = 0; i < out.length; i++) out[i] = Math.tanh(out[i] / peak * 1.05)
  writeWav(join(path, 'mix.wav'), out, { channels: 2 })
  // -14 LUFS is the loudness the short-video apps play at; a calm film may ask for less with "loudness". A film with no sound at all is left silent.
  // The whole track moves by one amount, so quiet parts stay quiet; only peaks that would distort are held back.
  const film = join(path, 'film.mp4'), loud = peak > .001 ? +/Input Integrated:\s+(-?[\d.]+)/.exec(await ffmpeg(['-i', join(path, 'mix.wav'), '-af', 'loudnorm=print_format=summary', '-f', 'null', '-']))?.[1] : NaN
  await ffmpeg(['-v', 'error', '-i', join(path, 'picture.mp4'), '-i', join(path, 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', ...(Number.isFinite(loud) ? ['-af', `volume=${(spec.loudness ?? -14) - loud}dB,alimiter=limit=0.8:level=false`] : []),
    '-ar', String(RATE), '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', film])
  writeFileSync(join(path, 'captions.srt'), subtitles(marks.lines))
  console.log(film)
}
