// Which words stand on the screen at second t. How they look is the style's business. The subtitle file is cut the same way.
//   const now = captions(marks.lines); now(t) -> null, or { id, text, words: [{ w, said }] }
const long = part => part.map(x => x.w).join(' ').length

/** One sentence in parts of at most `letters`: cut after a comma or near the middle, and not after a short word such as "the". */
function parts(words, letters) {
  if (words.length < 2 || long(words) <= letters) return [words]
  const cost = i => { const left = words.slice(0, i), end = left.at(-1).w; return Math.abs(long(left) - long(words.slice(i))) + (/[,:;—]$/.test(end) ? -20 : end.length < 4 ? 10 : 0) }
  const cut = words.map((_, i) => i).slice(1).reduce((a, b) => cost(b) < cost(a) ? b : a)
  return [...parts(words.slice(0, cut), letters), ...parts(words.slice(cut), letters)]
}

/** The lines cut into captions: [{ id, words: [{ w, start, end }] }] */
export function cut(lines, letters = 30) {
  return lines.flatMap(line => {
    const sentences = [[]]
    line.words.forEach((w, i) => { sentences.at(-1).push(w); if (/[.?!…]["”’]?$/.test(w.w) && line.words[i + 1]) sentences.push([]) })
    return line.words.length ? sentences.flatMap(s => parts(s, letters)).map(words => ({ id: line.id, words })) : []
  })
}

export function captions(lines, { letters = 30, linger = .35 } = {}) {
  const all = cut(lines, letters)
  all.forEach((c, i) => { c.from = c.words[0].start - .04; c.to = Math.min(c.words.at(-1).end + linger, all[i + 1] ? all[i + 1].words[0].start - .04 : Infinity) })
  return t => {
    const c = all.find(c => t >= c.from && t < c.to)
    return c ? { id: c.id, text: c.words.map(w => w.w).join(' '), words: c.words.map(w => ({ w: w.w, said: t >= w.start })) } : null
  }
}
