# Build your own version

The kit is the small part. What makes films by one person look like *theirs* is a record of their taste that agents can work from: a few looks, a few kinds of films, and a page of principles. This is how to build that record with your person. The [example](example/README.md) shows it done.

## Find what they like

People describe their taste badly and recognise it at once. So bring things to react to.

- Ask for five to ten short films they sent to a friend or watched twice. Films *they* loved, not films that are supposed to be good.
- Look at each one properly. `node kit.mjs study <video> <folder>` gives you the opening, the shots and the cuts as pictures. Listen to it too, or ask someone who can hear.
- For each, ask one question about a concrete moment: "You laughed at 0:07. Was it the face, or that nobody says anything?" The answer is worth more than "I like humour".
- Ask for one or two they cannot stand. Dislikes are sharper than likes.

Looking for more of the same? A film that did far better than the usual film *of the same account* has an idea that carried it; a big account's ordinary film tells you little. We count from about three times the account's median, over at least eight films. An idea that worked for several accounts is a better bet than one lucky hit. Take the structure: what is promised, what is held back, when it turns. The words, footage, music and story stay theirs.

## Turn it into three things

**Styles.** A style is a look with its own drawing code and one page of rules: colours and what each one *means*, the font, how things move, what the camera may do, how sound behaves, what never appears. Write the reason beside the rule, so an agent can handle a case you did not foresee. To choose one, draw the *same* moment from a real script in three looks that truly differ, and let the person pick from pictures. Start with one style. The second comes when a film cannot live in the first.

**Kinds.** A kind is a promise that repeats: "a fault you can find yourself", "a true story you will retell". For each, write what the viewer gets, what must be there, and three or four questions that tell a good one from a weak one. A kind earns its page after one film that worked, not before.

**Principles.** Start from ours, or from an empty page. Keep what your person agrees with, drop what they do not care about, and put their own reasons in. One page. If it grows, two principles are probably the same one.

## Every remark is worth two things

A remark on a film fixes that film. It is also evidence of something wider. Keep both.

1. Write it down in their words, with the film and the second.
2. Fix the film.
3. Ask what is behind it. "The music is annoying" may mean this track, music under talking, or that the scene did not need any. If you are not sure, say what you understood and let them correct you. A rule guessed from a single remark is often wrong.
4. Sharpen the principle it belongs to. Add a new one only when none fits. What is true only for this film stays in the film's folder.
5. When a new remark contradicts an old rule, the new one wins and the old line goes.

Your person's yes means yes to what they saw. It does not mean yes to publishing.

## Keep what you can use again

After each film, move the good parts out of its folder: a character, a table, a camera move, a sound that landed. The second film in a style should take a fraction of the work of the first. When a shared part has to change, add a new version beside it, or your old films will change too.

A layout that holds up:

```
principles.md        the page
kinds/<kind>.md      what this kind promises, and its questions
styles/<style>/      STYLE.md, look.js, fonts, reusable parts
films/<film>/        film.json, scene.html, SCRIPT.md with sources and credits
remarks.md           what the person said, by film and date (keep it private)
kit/                 this kit, changed as you need
```

## If you run several agents

Give each one the film, the principles page and the style page, and not the whole history. A writer, one maker who owns the film from start to end, and a fresh viewer are enough. More hands on the same film mostly produce more to join. The viewer must be fresh every time: someone who knows what the film is supposed to say will see it there.

Watch the cost. Rendering is free; long agent sessions are not. Settle the script and the rough cut before anyone draws details, and stop polishing when a round of review finds about as much as the one before.
