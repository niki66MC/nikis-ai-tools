#!/usr/bin/env node
// One door to the kit. A film is a folder with film.json (words and sounds) and scene.html (the picture).
const help = `
node kit.mjs setup [--voice]           get a browser and ffmpeg; --voice adds the free local voice (about 500 MB)
node kit.mjs voice <film> [--silent]   film.json -> voice.wav + marks.json: when every line and word is said
                                       --silent: no voice, the times are guessed from the length of the words
node kit.mjs draw  <film> [options]    scene.html -> picture.mp4
     --sheet=0.5,1,2                   only these seconds, side by side in sheet.jpg (look here first, it takes seconds)
     --range=2:2.6 --sheet             every frame between two seconds in sheet.jpg, to judge a movement
     --range=0:3 | --fps=12            a part, or a rough one, in picture.mp4
     --workers=2                       browsers drawing at once; each takes a few hundred MB of memory
node kit.mjs mix   <film>              picture + voice + sounds + music -> film.mp4, captions.srt
node kit.mjs check <film>              look.jpg and a list of what a script can judge
node kit.mjs all   <film> [--silent]   voice, draw, mix, check
node kit.mjs study <video> <folder>    pictures of a video you want to learn from: whole.jpg, first3.jpg, shots.jpg, facts.txt
`
const [step, target, ...rest] = process.argv.slice(2)
const words = [target, ...rest].filter(Boolean)
const options = Object.fromEntries(words.filter(a => a.startsWith('--')).map(a => { const [k, v] = a.slice(2).split('='); return [k, v ?? true] }))
const steps = {
  setup: async () => (await import('./src/setup.mjs')).default(options),
  voice: async () => (await import('./src/voice.mjs')).default(target, options),
  draw: async () => (await import('./src/draw.mjs')).default(target, options),
  mix: async () => (await import('./src/mix.mjs')).default(target),
  check: async () => (await import('./src/check.mjs')).default(target),
  study: async () => (await import('./src/study.mjs')).default(target, rest[0]),
  all: async () => { for (const s of ['voice', 'draw', 'mix', 'check']) { console.log(`\n${s}`); await steps[s]() } },
}
if (!steps[step] || (step !== 'setup' && !target)) { console.log(help); process.exit(step ? 1 : 0) }
try { await steps[step]() } catch (e) { console.error(`\n${step} stopped: ${e.message}`); process.exit(1) }
