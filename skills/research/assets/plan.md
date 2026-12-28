<!-- plan.md of one research run; also the shared brief every front reads. Fixed (check_research.py parses them): the ## headings, '### F<k> – <title>' per front, the 'done-when:' line. Free: everything else, in the question's language. Remove this note when you fill the file. -->
# Research: <short title>
Status: planning | approved | delivered · Next: <what to do next, for a reader who remembers nothing>

## Question
<the question as asked, then in one line what the answer is for – the decision or text it feeds>
Out of scope: <what this research will not answer>

## Sub-questions
1. <a part the answer needs>
2. <...>

## Fronts
### F1 – <title>
Answers: <sub-question numbers>
Sources to start from: <files, sites, datasets>
done-when: <what must be found out – a goal, not a number of searches>

### F2 – <title>
Answers: ...
done-when: ...

## Glossary
- **<term>**: <the one meaning every front uses, with unit or base where it matters>

## Environment
<what recon found reachable and not: local files, which sites fetched raw, which were blocked, tools missing>

## Evidence rules
- Labels: measured (the source's own number, read as-is from its table or text) · estimate (a number we computed, or one the source marks as modelled, projected or imputed) · hypothesis (an inference no source states).
- Confidence, with the reason: high (read or computed directly from a primary table, or two independent sources agree) · medium (one secondary source, or a number the source modelled) · low (an inference, old data, or sources that conflict).
- Every number names its table, row/column and version or fetch date.
- Conflicting sources: keep both in Contradictions, say which evidence is stronger and why – primary data or peer-reviewed > official report > news > unsourced page; independent sources that agree beat one – never pick silently.
- Two errors that kept coming back: naming what contributed most in one frame when another reasonable one (total or per person) ranks it differently, and calling a series steady from its endpoints. Check the other frame and every year in the data, or narrow the claim.
- Local data: cite it where it is (path relative to the research folder); never copy it into `sources/`. A local PDF or document is a paper: its text copy goes to `sources/F<k>/`.
- Web and paper sources: save the text, not the raw file, to `sources/F<k>/` – `curl` plus HTML-to-text for a page (or keep the raw `.html`; the checker strips its tags), `pdftotext` for a PDF (`-layout` only for its tables) – and quote only from that copy. List each saved copy with its original URL or DOI under the findings' `## Sources`.
- Where only WebFetch reaches a page, it returns a model's rendering, not the text: ask for the passage word for word and save it as `<name>.webfetch.md`. Use such a page only when nothing else covers the claim, and say so in the confidence reason.
- A source no tool reaches is a Gap, never a reason to use memory: note it, continue with what is reachable.
