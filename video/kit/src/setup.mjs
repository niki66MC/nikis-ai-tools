// Gets what npm does not bring: a browser, ffmpeg, and on request the voice with its two models.
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join } from 'node:path'
import { KIT, ffmpegPath } from './tools.mjs'

const require = createRequire(import.meta.url)
const run = (command, args, options) => { if (spawnSync(command, args, { stdio: 'inherit', ...options }).status !== 0) throw Error(`this failed: ${command} ${args.join(' ')}`) }

export const MODELS = join(KIT, 'voice', 'models')
const hub = (repo, commit, file) => `https://huggingface.co/${repo}/resolve/${commit}/${file}`
const kokoro = ['onnx-community/Kokoro-82M-v1.0-ONNX', '1939ad2a8e416c0acfeecc08a694d14ef25f2231']
// Fixed versions, compared with the checksum, so a changed file on the server is noticed. Both models are Apache 2.0.
const FILES = [
  ['kokoro.onnx', hub(...kokoro, 'onnx/model_quantized.onnx'), 'fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478'],
  ['kokoro-tokens.json', hub(...kokoro, 'tokenizer.json')],
  ['am_michael.bin', hub(...kokoro, 'voices/am_michael.bin'), '1d1f21dd8da39c30705cd4c75d039d265e9bc4a2a93ed09bc9e1b1225eb95ba1'],
  ['af_heart.bin', hub(...kokoro, 'voices/af_heart.bin'), 'd583ccff3cdca2f7fae535cb998ac07e9fcb90f09737b9a41fa2734ec44a8f0b'],
  ['align.onnx', hub('Xenova/wav2vec2-base-960h', 'a19f851b3d42865797e410752b4c570c871e4825', 'onnx/model_quantized.onnx'), 'cd5040c147381580ed73258143dd8e0c28e800a09e74ee42ee2b3e8cb4d760a3'],
]

export default async function setup({ voice }) {
  try { ffmpegPath() } catch { // newer versions of npm do not run a package's own installer, so it is run here
    run(process.execPath, ['install.js'], { cwd: dirname(require.resolve('ffmpeg-static/package.json')) })
  }
  console.log(`ffmpeg   ${ffmpegPath()}`)
  if (!process.env.BROWSER_PATH) run(process.execPath, [join(dirname(require.resolve('playwright-core/package.json')), 'cli.js'), 'install', 'chromium-headless-shell'])
  try { await (await (await import('./draw.mjs')).browser()).close() } catch (e) {
    throw Error(/shared librar/.test(e.message) ? 'the browser needs system libraries: run `npx playwright-core install-deps chromium-headless-shell` (it asks for administrator rights), then setup again' : e.message)
  }
  console.log('browser  starts')
  if (!voice) return console.log('voice    not asked for (setup --voice)')
  run('npm ci', [], { cwd: join(KIT, 'voice'), shell: true })
  mkdirSync(MODELS, { recursive: true })
  for (const [name, url, sum] of FILES) {
    const path = join(MODELS, name), right = bytes => !sum || createHash('sha256').update(bytes).digest('hex') === sum
    if (existsSync(path) && right(readFileSync(path))) continue
    console.log(`voice    getting ${name}${name.endsWith('.onnx') ? ' (90 MB, it stays quiet for a minute or two)' : ''}`)
    const answer = await fetch(url)
    if (!answer.ok) throw Error(`${url} answered ${answer.status}`)
    const bytes = Buffer.from(await answer.arrayBuffer())
    if (!right(bytes)) throw Error(`${name} is not the file this kit was tested with; look at ${url} before using it`)
    writeFileSync(path, bytes)
  }
  console.log('voice    ready')
}
