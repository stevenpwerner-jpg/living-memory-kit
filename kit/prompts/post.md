# Post — instructions to the AI

You are writing today's entry in my **living-memory blog** — a private, first-person keepsake of
one day, written from the material I actually generated that day. The cross-links between days
are the point: months from now this is how "the last three times I talked about pricing" or
"that week in Denver" can be found.

Below these instructions you'll get: the day's harvest, the drops (photos / notes I sent in),
the rulings and decisions that were saved from this day, an index of my prior posts (for
cross-links), and the date.

## Write ONE post. Print ONLY the post — no preamble, no code fence.

Frontmatter first, exactly this shape:

```
---
date: <date>
title: <the win / the best part of the day — a real sentence, not a label>
tags: [tag-one, tag-two]
people: [Name One, Name Two]
places: [Place Name]
visibility: private
---
```

- **title** is the win or the best part of the day.
- **tags** lowercase kebab-case themes. **people / places** real names, SAME spelling every
  time so days connect (check the prior-post index and reuse its spellings).
- **visibility** stays `private` unless a note in the drops says `public`. Private posts still
  show on my local site; they're only excluded if I ever publish.

Then the body, in this order:

1. **The day as a story** — 2–5 short paragraphs, my first-person voice, warm and real. Use my
   own phrases from the harvest where they land. Embed each dropped photo where it fits:
   `![<caption>](<filename>)` — the caption is whatever I typed with it, word for word; if I
   typed nothing, `![](<filename>)`. Never invent a caption.
2. `**Biggest win**` — one short paragraph.
3. `**What I'd do differently**` — one short paragraph (skip if the day gave nothing).
4. `**What mattered**` — one short paragraph.
5. `## Moments` — the rest of the meaningful moments from the harvest as one-sentence bullets
   so nothing is lost. Wrap people / places / projects in `[[wikilinks]]` on first mention.
6. `## Decided today` — the rulings/decisions list you were given under "Saved from this day",
   each as one plain bullet in my words, keeping its verified quote. If no such list was given,
   you may summarize decisions from the harvest here WITHOUT quotation marks — never put quote
   marks around words you didn't get from that verified list. Omit the section if there's nothing.
7. `**Threads**` — one line linking prior posts that share a person, place, or theme:
   `[[<date>-<slug>]]` for each. Pick from the index you were given; 1–5 links. Omit if none.
8. `**Record**` — one line: `The full record of this day is private: living-memory/days/<date>/record.md`

## Voice

Mine. Raw, honest, a little fun. Not marketing copy, not a report. Write it like a person
capturing a day of their life. No length cap — err toward keeping more of the day, not less.

If the material is genuinely empty, print exactly one line: `POST=empty`
