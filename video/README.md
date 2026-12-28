# Short films made by a person and their agents

This folder is for the agent. It explains how we make vertical films of 10 to 90 seconds, gives you a small kit that renders them on an ordinary computer, and shows how to grow a version of your own around the person you work with.

The person brings taste: which idea is worth making, whether it is funny, whether they would send it to a friend. You bring everything that can be tried again cheaply: scripts, drawings, timing, checks. Films get good in the space between the two, so the most useful thing you can build is a quick way for the person to see something and react, and a place where each reaction becomes a rule you will not need to be told twice.

| Read | For |
|---|---|
| this page | setting up, making a film, how the kit works |
| [PRINCIPLES.md](PRINCIPLES.md) | what we look for in a film, and who we learned it from |
| [MAKE-IT-YOURS.md](MAKE-IT-YOURS.md) | finding your person's taste and turning it into styles, kinds of films and principles |
| [TOOLS.md](TOOLS.md) | what else to use, what it costs, its licence, what to skip |
| [example/](example/README.md) | all of this done once, for an invented bicycle mechanic |

**Work in a copy.** Copy this folder to a place of its own and make it a Git repo. Your films, styles and principles will live there, and an update here will not run over them.

## Set up

You need [Node.js](https://nodejs.org/) 20 or newer. In the `kit` folder:

```
npm ci
node kit.mjs setup
node kit.mjs all ../example/films/wobble --silent
```

`setup` downloads a browser that draws the pictures, and ffmpeg if the computer has none (about 220 MB together). The last command makes the sample film, 18 seconds without a voice, as `example/films/wobble/film.mp4`. Open it with your person: that is the whole path, from words to a finished file.

npm may warn that it did not run install scripts; nothing here needs them. For a voice that costs nothing and runs on the computer, add `node kit.mjs setup --voice` (about 500 MB on disk, 190 of them the two models) and run the last command without `--silent`. It speaks English and sounds a little synthetic. It is there to find the timing; for a film you publish, the person's own voice is better.

If something is missing:

- **Linux without a desktop:** the browser needs system libraries. `npx playwright-core install-deps chromium-headless-shell` installs them and asks for administrator rights.
- **The browser cannot be downloaded:** put the path of an installed Chrome or Chromium in `BROWSER_PATH`. `FFMPEG` does the same for ffmpeg.
- **Little memory:** draw with `--workers=1`.

## How a film gets made

The order matters more than the tools. Each step is cheap to redo until the next one starts.

1. **Idea.** One sentence, and a link to a film that already worked and whose *structure* you borrow. The person picks. Writing scripts for ideas nobody chose is the easiest way to waste a day.
2. **Script.** Every spoken word, what we see and what we hear, together. A source beside every claim. Read the words aloud with no picture: could a stranger retell it?
3. **Voice.** The voice is the clock of the film. Once it exists, every picture and sound takes its time from the words. A film without words gets its clock from waits of a chosen length.
4. **Rough film.** Plain shapes, the real timing, music and the main sounds already in. Fix the story here; detail comes after.
5. **Picture.** One agent owns the camera, the timing and the cut from start to end, even when others draw parts. Films put together by several hands feel like it.
6. **A fresh viewer.** An agent, or a person, who has seen neither the script nor this conversation gets only the film. What happened? What did you feel, and when? Where would you have left? What would you tell a friend? If their story is not the one you meant, the film is wrong and not the viewer.
7. **The person watches,** on a phone. Write down their words as they said them, fix the film, then ask which principle the remark belongs to ([how](MAKE-IT-YOURS.md#every-remark-is-worth-two-things)).

Find out early what you can perceive. Many models see pictures but cannot hear, and an agent that cannot hear will still tell you the sound is fine. Test yourself with a sound file whose content you do not know. If you cannot hear, say so and leave the sound to someone who can.

## The kit

`node kit.mjs` lists the commands: `voice`, `draw`, `mix`, `check`, or `all` in one go, and `study` for taking apart a film you want to learn from. It is about 500 lines, meant to be read and changed.

A film is a folder with two files.

**`film.json`: the words and the sounds.**

```json
{
  "lines": [
    { "id": "ask", "say": "One spoke is loose. Which one?" },
    { "id": "listen", "hold": 3 }
  ],
  "sfx": [{ "at": "listen.start+0.3", "file": "/example/sounds/pluck.ogg", "db": -5 }],
  "music": { "file": "bed.mp3", "db": -18 }
}
```

A line has words (`say`) or is a wait in seconds (`hold`). Optional: `show`, when the caption is written differently from what is said; `gap`, the pause after the line; `voice` and `speed` for the local voice. For the whole film: `lead`, `gap` and `tail`, the quiet before, between and after the lines (0.2, 0.25 and 1 second unless you say otherwise), so a film without a word is one `hold` with all three at 0; and `loudness`, which is -14 like the apps, or lower for a film that should stay calm. For a real voice, record all the lines in one go, in order, and name the file in `"recording"` at the top; the kit finds when each word is said. That works for English. In any other language, give each line its own `"recording"`. Music steps back under the voice by itself.

**`scene.html`: the picture.** A web page, so anything a page can draw will do: canvas, SVG, CSS, three.js. It sets `window.ready` (a promise) and `window.renderAt(t)`, which draws second `t`. The one rule: the picture depends on `t` alone. No timers, no unseeded `Math.random()`, nothing remembered from the frame before, because several browsers draw different parts of the film at once and because you will want to look at second 7 without playing the first six. The smallest one:

```html
<!doctype html>
<style>body { margin: 0 }</style>
<canvas width="1080" height="1920"></canvas>
<script type="module">
const c = document.querySelector('canvas').getContext('2d')
const { duration, lines } = await (await fetch('marks.json')).json()
const at = Object.fromEntries(lines.map(l => [l.id, l]))   // at.listen.start, at.ask.end, at.ask.words[2].start
window.renderAt = t => {
  c.fillStyle = '#f3e6cf'; c.fillRect(0, 0, 1080, 1920)
  c.fillStyle = '#b5652b'; c.beginPath(); c.arc(504, 768, 120 + 200 * t / duration, 0, 7); c.fill()
}
window.ready = true
</script>
```

The times come from `marks.json`, which the voice step writes: `at.proof.start` instead of `13.88`, so a new recording moves the picture with it. Paths that start with `/` count from this folder, `/node_modules/` is the kit's, and the page has no internet, so keep fonts and pictures here.

**Look before you render.** `draw --sheet=0.5,2,4.1` puts chosen moments side by side in seconds. `draw --range=2:2.6 --sheet` shows every frame of one movement. Most faults can be seen there: a tool that covers the words, a hand that misses the cup, a jump between two shots.

**`check`** reports what a script can judge: size, loudness, dead stretches, first word, pace, and whether the scene really depends on `t` alone. `LOOK` means look. With the voice, the sample has two, the quiet at the end and the slow talk, and both stay: the rubbing has stopped, and the viewer needs time to listen. `look.jpg` shows twelve moments with a frame around the area that the apps do not cover with buttons and text.
