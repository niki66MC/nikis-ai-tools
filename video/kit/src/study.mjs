// Pictures of a video that worked, for learning how it is built. It stays on your computer: other people's films are for looking, not for using.
import { existsSync, mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { facts, ffmpeg } from './tools.mjs'

export default async function study(video, out) {
  if (!existsSync(video) || !out) throw Error('give it a video file and a folder to write in')
  mkdirSync(out, { recursive: true })
  const f = await facts(video), sheet = (args, filter, name) => ffmpeg(['-v', 'error', ...args, '-i', video, '-vf', `${filter}:padding=4`, '-frames:v', '1', '-q:v', '3', join(out, name)])
  const [log] = await Promise.all([ffmpeg(['-i', video, '-an', '-vf', 'select=gt(scene\\,0.25),showinfo', '-f', 'null', '-']),
    sheet([], `fps=24/${f.seconds},scale=230:-2,tile=8x3`, 'whole.jpg'), sheet(['-t', '3'], 'fps=4,scale=230:-2,tile=6x2', 'first3.jpg'),
    sheet([], 'select=eq(n\\,0)+gt(scene\\,0.25),scale=180:-2,tile=10x4', 'shots.jpg')])
  const cuts = [...log.matchAll(/pts_time:([\d.]+)/g)].map(m => (+m[1]).toFixed(1))
  writeFileSync(join(out, 'facts.txt'), `${f.seconds.toFixed(1)} s, ${f.width}x${f.height}, ${f.audio ? 'with sound' : 'no sound'}\n${cuts.length} cuts${cuts.length ? ` at ${cuts.join(', ')} s` : ''}\n`)
  console.log(`${out}: whole.jpg (24 moments), first3.jpg (the opening, 4 pictures a second), shots.jpg (each shot), facts.txt`)
}
