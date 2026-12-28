# What to use, what it costs, what to skip

From making films with this, checked in December 2026. Prices and licences change, so open the link before you rely on a line here. "Free" says nothing about passing the files on: that is a separate right, and often the missing one.

## In the kit

| What | Does | Licence |
|---|---|---|
| [Playwright](https://playwright.dev/) with headless Chromium | draws the scene, frame by frame | Apache 2.0; Chromium BSD and others |
| [ffmpeg](https://ffmpeg.org/), through [ffmpeg-static](https://github.com/eugeneware/ffmpeg-static) | video, sound, measuring | GPL 3.0 or later; downloaded to the computer, not included here |
| [Zilla Slab](https://github.com/mozilla/zilla-slab), through [Fontsource](https://fontsource.org/) | the sample's letters | SIL Open Font License 1.1 |
| [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) | the free local voice (optional) | Apache 2.0 |
| [wav2vec2 base 960h](https://huggingface.co/facebook/wav2vec2-base-960h) | finds when each English word is said (optional) | Apache 2.0 |
| [ONNX Runtime](https://onnxruntime.ai/) | runs those two models (optional) | MIT |
| [phonemizer.js](https://github.com/xenova/phonemizer.js) | turns spelling into sounds for Kokoro (optional) | Apache 2.0, and it contains eSpeak NG, which is GPL 3.0 |
| Four sounds by [Kenney](https://kenney.nl/) | the sample's sounds | [CC0](example/sounds/LICENCE-kenney.txt) |

## Pictures

Everything here runs inside `scene.html`.

- **Canvas and SVG, by hand.** Free, and more than enough for flat styles. A small drawing library of your own, one file per style, beats a big one you use a tenth of.
- **[three.js](https://threejs.org/)** (MIT). For 3D. Install it in the kit (`npm i three`) and import `/node_modules/three/build/three.module.js`. Without a graphics card it renders on the processor: fine for simple models, slow with soft shadows and high-resolution textures.
- **[GSAP](https://gsap.com/standard-license/)** (its own licence; free, also for commercial work). Good for long chains of movement. Pause its timeline and `seek(t)` inside `renderAt`.
- **[Manim](https://www.manim.community/)** (MIT). For mathematics that has to be exact. Its look is very recognisable.
- **[Remotion](https://www.remotion.dev/docs/license)** (free for individuals and companies of up to three people, paid above that) and **[HyperFrames](https://github.com/heygen-com/hyperframes)** (Apache 2.0). Whole systems for making video from web pages. Both are capable. We wanted one small renderer we understood completely, so we use neither; take one if you would rather not own that code. A second engine beside the first is not worth it.

## Voice

- **Your own.** Free, human, and nobody else has it. A phone in a quiet room with a blanket nearby is enough to start. Record the whole script in one go, a few times, and pick a take.
- **Kokoro.** Free and local. Good for finding the timing. As the voice of a finished film it sounds synthetic.
- **[ElevenLabs](https://elevenlabs.io/pricing).** Far more human than the local voice. A commercial licence is listed from the Starter plan, $6 a month with 30,000 credits. Two things mattered more than the choice of voice: generate a conversation in one go and not line by line, and turn stability *down*. Each voice has terms of its own. Do not pass on the recordings as sound files. Keep the key outside the repo.

Never imitate a real person's voice without their permission.

**Moving mouths.** Drive them from the times of words and letters, and close the lips on m, b and p. Following loudness looks close and is wrong exactly where people look. Watch one close-up at normal speed with sound.

## Sound and music

- **[Kenney](https://kenney.nl/assets)** (CC0). Small, clean, no obligations. Can go into a public repo. On [OpenGameArt](https://opengameart.org/) and [Freesound](https://freesound.org/) the licence is per file: filter for CC0.
- **[Sonniss GDC bundles](https://sonniss.com/gameaudiogdc)** (free, [commercial use without credit](https://sonniss.com/gdc-bundle-license/)). Real recordings, many gigabytes a year. You may use them in films; you may not pass on the files or use them with AI training. Keep them out of a public repo.
- **[Incompetech](https://incompetech.com/music/royalty-free/licenses/)** (free with a credit line, or paid without). A large catalogue of music by Kevin MacLeod.
- **Generated music and effects.** Useful when you know what you want and someone listens to every result. Read what the plan allows: commercial use, advertising, passing files on.

Place a sound by the moment it is *heard*, not by where the file begins; many files start with a breath of silence. Put music in from the first rough cut, and lower than you think.

We would not bother with models that watch a video and invent its sound: most of the good ones forbid commercial use, and choosing five sounds by ear is faster. The same goes for effects written as code by an agent that cannot hear them.

## Footage and films to learn from

- **[Pexels](https://www.pexels.com/license/), [Pixabay](https://pixabay.com/service/license-summary/), [Coverr](https://coverr.co/license), [Mixkit](https://mixkit.co/license/).** Free stock. Mixkit has free and restricted clips side by side, so read the label on each. Note the link, the licence and the date for every clip. Do not suggest that someone in stock footage recommends you, and look out for logos and children.
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** (Unlicense) saves a video for study. The site's own terms and copyright still apply. Keep such files on your computer and out of the repo and your films. The [YouTube Data API](https://developers.google.com/youtube/v3) gives view counts officially, within a free quota.

## What we would skip

- **Packs of skills, templates and prompts for "viral" video.** They make everyone's film look the same. A page about your own taste does more.
- **Machines for posting many films a day.** Ten nobody finishes teach you less than one that someone sends to a friend.
- **A new tool for each problem.** Every engine, voice and library is one more thing that breaks. Add one when a film you already want to make cannot be made without it.

Treat code and files from strangers as unread until you have read them. If you want more safety, run the kit in a container without a network once `setup` is done; nothing after `setup` needs the internet.
