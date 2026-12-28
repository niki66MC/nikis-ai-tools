// scene.html -> pictures. The scene is a page with two things on `window`:
//   ready          true, or a promise, once fonts and pictures are loaded
//   renderAt(t)    draws second t, and only from t: the same second is always the same picture, whatever was drawn before it,
//                  because several browsers draw different parts of the film at once
// Pages see this folder as a site: /kit/..., /node_modules/... (the kit's), and everything beside the kit. The internet is closed to them.
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { extname, join, relative, sep } from 'node:path'
import { chromium } from 'playwright-core'
import { H, KIT, ROOT, W, ffmpeg, film as folder, read } from './tools.mjs'

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.woff': 'font/woff', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp' }
export const browser = () => chromium.launch({ executablePath: process.env.BROWSER_PATH || undefined, args: ['--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--disable-lcd-text', '--force-color-profile=srgb'] })

export async function open(app, path) {
  const context = await app.newContext({ viewport: { width: W, height: H } }), page = await context.newPage(), faults = []
  await context.route('**/*', route => {
    const url = new URL(route.request().url())
    if (url.host !== 'film') return route.abort()
    const name = decodeURIComponent(url.pathname), file = name.startsWith('/node_modules/') ? join(KIT, name) : join(ROOT, name)
    return existsSync(file) ? route.fulfill({ body: readFileSync(file), contentType: TYPES[extname(file).toLowerCase()] ?? 'application/octet-stream' }) : route.fulfill({ status: name === '/favicon.ico' ? 204 : 404 })
  })
  page.on('pageerror', e => faults.push(e.message))
  page.on('requestfailed', r => faults.push(`not loaded: ${r.url()}`))
  page.on('response', r => { if (r.status() === 404) faults.push(`not found: ${new URL(r.url()).pathname}`) })
  const place = relative(ROOT, path)
  if (place.startsWith('..')) throw Error(`keep films in the folder that holds the kit: ${ROOT}`)
  await page.goto(`http://film/${place.split(sep).map(encodeURIComponent).join('/')}/scene.html`)
  await page.waitForFunction(async () => { await window.ready; await document.fonts.ready; return !!window.ready && !!window.renderAt }, null, { timeout: 30000 })
    .catch(() => { throw Error(`the scene never became ready. ${faults.join('; ') || 'Does it set window.ready and window.renderAt?'}`) })
  return { page, faults }
}
/** One frame as a picture file's bytes. */
export async function photo(page, t, type = 'jpeg') {
  await page.evaluate(t => window.renderAt(t), t)
  return page.screenshot(type === 'png' ? { type } : { type, quality: 95 })
}

export default async function draw(target, o = {}) {
  const path = folder(target), spec = read(path, 'film.json'), fps = +(o.fps ?? spec.fps ?? 30)
  if (!existsSync(join(path, 'marks.json'))) throw Error('there are no times yet: run the voice step first (with --silent if there is no voice)')
  const [from, to] = o.range ? String(o.range).split(':').map(Number) : [0, read(path, 'marks.json').duration]
  const times = typeof o.sheet === 'string' ? o.sheet.split(',').map(Number) : Array.from({ length: Math.max(1, Math.round((to - from) * fps)) }, (_, i) => from + i / fps)
  const app = await browser(), dir = mkdtempSync(join(tmpdir(), 'film-')), began = Date.now(), faults = new Set(); let next = 0
  try {
    await Promise.all(Array.from({ length: Math.min(+(o.workers ?? 2), times.length) }, async () => {
      const { page, faults: mine } = await open(app, path)
      while (next < times.length) {
        const i = next++; writeFileSync(join(dir, `${String(i).padStart(5, '0')}.jpg`), await photo(page, times[i]))
        if (i && i % (fps * 5) === 0) console.log(`${i} of ${times.length} frames`)
      }
      mine.forEach(f => faults.add(f))
    }))
    if (faults.size) throw Error(`the page complained: ${[...faults].join('; ')}`)
    const frames = join(dir, '%05d.jpg')
    if (o.sheet) {
      const cols = Math.min(6, times.length), out = join(path, 'sheet.jpg')
      await ffmpeg(['-v', 'error', '-i', frames, '-vf', `scale=360:-2,tile=${cols}x${Math.ceil(times.length / cols)}:padding=6:color=0x777777`, '-frames:v', '1', '-q:v', '3', out])
      return console.log(out)
    }
    const out = join(path, 'picture.mp4')
    await ffmpeg(['-v', 'error', '-framerate', String(fps), '-i', frames, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-maxrate', '15M', '-bufsize', '9M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out])
    console.log(`${out}: ${times.length} frames, ${Math.round((Date.now() - began) / times.length)} ms each`)
  } finally { await app.close(); rmSync(dir, { recursive: true, force: true }) }
}
