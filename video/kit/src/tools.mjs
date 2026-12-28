// Shared by every step: where things are, how to run ffmpeg, how to read and write sound.
import { execFile, spawnSync } from 'node:child_process'
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

export const KIT = dirname(dirname(fileURLToPath(import.meta.url)))
export const ROOT = dirname(KIT)            // the folder that holds the kit, the styles and the films
export const [W, H] = [1080, 1920]
export const RATE = 48000
// TikTok, Reels and Shorts put their buttons and text over the edges. Between these lines the picture is clear in all three.
export const CLEAR = { left: 120, right: 888, top: 288, bottom: 1248 }

export const read = (film, name) => JSON.parse(readFileSync(join(film, name), 'utf8'))
export const film = path => {
  if (!existsSync(join(path, 'film.json'))) throw Error(`there is no film.json in ${path}`)
  return resolve(path)
}

let found
/** $FFMPEG, then the computer's own ffmpeg, then the one `setup` downloaded. */
export function ffmpegPath() {
  if (found) return found
  for (const path of [process.env.FFMPEG, 'ffmpeg', createRequire(import.meta.url)('ffmpeg-static')]) {
    if (path && spawnSync(path, ['-version']).status === 0) return found = path
  }
  throw Error('ffmpeg is missing: run `node kit.mjs setup`')
}
/** Runs ffmpeg. Resolves to what it printed; `binary` gives what it wrote to its output as bytes. */
export const ffmpeg = (args, { binary = false } = {}) => new Promise((done, fail) =>
  execFile(ffmpegPath(), ['-hide_banner', '-nostdin', '-y', ...args], { encoding: 'buffer', maxBuffer: 2 ** 31 - 1 }, (error, out, log) =>
    error ? fail(Error(`ffmpeg: ${log.toString().trim().split('\n').slice(-3).join(' ')}`)) : done(binary ? out : log.toString())))

/** Any sound file as numbers between -1 and 1. Two channels come one after the other: left, right, left, right. */
export async function sound(path, { rate = RATE, channels = 1 } = {}) {
  const bytes = await ffmpeg(['-v', 'error', '-i', path, '-vn', '-ac', String(channels), '-ar', String(rate), '-f', 'f32le', '-'], { binary: true })
  return new Float32Array(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + (bytes.length & ~3)))
}
export function writeWav(path, samples, { rate = RATE, channels = 1 } = {}) {
  const b = Buffer.alloc(44 + samples.length * 2)
  b.write('RIFF', 0); b.writeUInt32LE(36 + samples.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16)
  b.writeUInt16LE(1, 20); b.writeUInt16LE(channels, 22); b.writeUInt32LE(rate, 24); b.writeUInt32LE(rate * channels * 2, 28)
  b.writeUInt16LE(channels * 2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(samples.length * 2, 40)
  for (let i = 0; i < samples.length; i++) b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, samples[i])) * 32767), 44 + i * 2)
  writeFileSync(path, b)
}
/** Length, size, frame rate and whether there is sound, read from ffmpeg's own description of the file. */
export async function facts(path) {
  const log = await ffmpeg(['-i', path, '-frames:v', '1', '-f', 'null', '-'])
  const [, h, m, s] = /Duration: (\d+):(\d+):([\d.]+)/.exec(log), [, w, height] = /Video: .*?, (\d{2,5})x(\d{2,5})/.exec(log)
  return { seconds: h * 3600 + m * 60 + +s, width: +w, height: +height, fps: +/([\d.]+) fps/.exec(log)?.[1], audio: /Stream .*Audio:/.test(log) }
}
