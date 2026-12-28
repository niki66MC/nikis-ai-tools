// The two local models. say(): words -> sound (Kokoro). align(): a recording and its known words -> when each word is said (wav2vec2).
import { existsSync, readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
import { KIT } from './tools.mjs'
import { MODELS } from './setup.mjs'

if (!existsSync(join(MODELS, 'align.onnx'))) throw Error('the voice is not installed: run `node kit.mjs setup --voice`, or add --silent')
const load = async name => { const path = createRequire(join(KIT, 'voice', 'package.json')).resolve(name); const m = await import(pathToFileURL(path)); return m.default ?? m }
const ort = await load('onnxruntime-node'), { phonemize } = await load('phonemizer')
const sessions = {}
const model = name => sessions[name] ??= ort.InferenceSession.create(join(MODELS, name), { intraOpNumThreads: 4, logSeverityLevel: 3 })

/** English text -> { samples, rate }. */
export async function say(text, { voice = 'am_michael', speed = 1 } = {}) {
  const parts = text.replace(/[‘’]/g, "'").match(/[^;:,.!?—…"“”()]+|[;:,.!?—…"“”()]+/g)
  const sounds = (await Promise.all(parts.map(async p => /[\p{L}\p{N}]/u.test(p) ? `${/^\s/.test(p) ? ' ' : ''}${(await phonemize(p, 'en-us')).join(' ')}` : p))).join('')
    .replace(/ʲ/g, 'j').replace(/r/g, 'ɹ').replace(/x/g, 'k').replace(/ɬ/g, 'l')
  const known = JSON.parse(readFileSync(join(MODELS, 'kokoro-tokens.json'), 'utf8')).model.vocab
  const ids = [...sounds].map(c => known[c]).filter(id => id !== undefined)
  if (ids.length > 509) throw Error(`a line is too long for the voice, split it: "${text.slice(0, 60)}…"`)
  const bytes = readFileSync(join(MODELS, `${voice}.bin`)), styles = new Float32Array(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length))
  const out = await (await model('kokoro.onnx')).run({
    input_ids: new ort.Tensor('int64', BigInt64Array.from([0, ...ids, 0].map(BigInt)), [1, ids.length + 2]),
    style: new ort.Tensor('float32', styles.slice(ids.length * 256, ids.length * 256 + 256), [1, 256]),
    speed: new ort.Tensor('float32', [speed], [1]),
  })
  return { samples: Object.values(out)[0].data, rate: 24000 }
}

const LETTERS = Object.fromEntries([..."|ETAONIHSRDLUMWCFGYPBVK'XJQZ"].map((c, i) => [c, i + 4]))
/** samples at 16 kHz and the words said in them -> [[start, end]] in seconds. A word with no letters gets the time left between its neighbours. */
export async function align(samples, words) {
  const mean = samples.reduce((a, x) => a + x, 0) / samples.length, dev = Math.sqrt(samples.reduce((a, x) => a + (x - mean) ** 2, 0) / samples.length) + 1e-7
  const { logits } = await (await model('align.onnx')).run({ input_values: new ort.Tensor('float32', samples.map(x => (x - mean) / dev), [1, samples.length]) })
  const [, T, V] = logits.dims, p = logits.data, letters = [], owner = []
  words.forEach((word, i) => {
    const mine = [...word.toUpperCase().replace(/’/g, "'").replace(/[^A-Z']/g, '').replace(/^'+|'+$/g, '')].map(c => LETTERS[c])
    if (mine.length && letters.length) { letters.push(LETTERS['|']); owner.push(-1) }
    for (const c of mine) { letters.push(c); owner.push(i) }
  })
  // best[j]: the best score of having said the first j letters. In every step the voice rests on the last letter or says the next one.
  const N = letters.length, moved = Array.from({ length: T }, () => new Uint8Array(N + 1))
  let best = new Float64Array(N + 1).fill(-Infinity); best[0] = 0
  for (let t = 0; t < T; t++) {
    const row = p.subarray(t * V, t * V + V), top = Math.max(...row), total = top + Math.log(row.reduce((a, x) => a + Math.exp(x - top), 0)), next = new Float64Array(N + 1)
    for (let j = 0; j <= N; j++) {
      const rest = best[j] + (j ? Math.max(row[0], row[letters[j - 1]]) : row[0]) - total, go = j ? best[j - 1] + row[letters[j - 1]] - total : -Infinity
      moved[t][j] = go > rest ? 1 : 0; next[j] = Math.max(rest, go)
    }
    best = next
  }
  const at = new Int32Array(N); for (let t = T - 1, j = N; t >= 0 && j; t--) if (moved[t][j]) at[--j] = t
  const step = samples.length / 16000 / T, spans = words.map((_, i) => { const mine = [...at].filter((_, j) => owner[j] === i); return mine.length ? [mine[0] * step, (mine.at(-1) + 2) * step] : null })
  spans.forEach((s, i) => { if (!s) spans[i] = [spans[i - 1]?.[1] ?? 0, spans.slice(i + 1).find(Boolean)?.[0] ?? samples.length / 16000] })
  // The model hears a letter late in its sound: a word lasts until the next one starts, unless there is a pause.
  for (let i = 0; i + 1 < spans.length; i++) spans[i][1] = spans[i + 1][0] - spans[i][1] < .16 ? spans[i + 1][0] : spans[i][1] + .06
  return spans
}
