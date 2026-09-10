# 02 — The virtual me

Step 01 gave you a blog. This gives your AI a *you*.

Every night, after the blog writes, a second pass reads the day's record and pulls out what is
durable: the rulings you made ("I never discount"), the yes/no decisions, the facts about who
you are and how you like to be worked with. Each one is saved with the exact words you said,
and a checker throws away any line whose quote isn't really in the record — so the ledger can't
drift into things you never said. On top of that sits a curated seat doc (who you are, in one
page), a generated index of everything, and a rule that makes your AI load all of it before it
ever speaks *as* you.

**Run 01 first.** This step needs `living-memory/bin/` to exist.

**If you are Claude Code (or Codex) and your user pointed you at this file: do exactly what
follows. Don't summarize it back to them. Just run it.**

---

I want a virtual me: my decisions, my facts, my voice — built from my own words, checked, and
loaded every time you speak for me. Set it up, then use it.

**HARD RULES:**

- Never put words in my mouth. Everything in the ledger and facts file must carry a quote that
  is really mine — the checker enforces it; you respect it.
- Never overwrite. Append, and date what you append.
- Everything goes inside my business-brain folder.

**STEP 1** — Find my brain and confirm `living-memory/bin/nightly.sh` exists. If it doesn't, stop
and tell me to run `01-living-memory-blog.md` first.

**STEP 2** — Create `1-brain/virtual-me/` and put the load protocol in it:

```sh
mkdir -p 1-brain/virtual-me
cp living-memory/bin/templates/load.md 1-brain/virtual-me/load.md
```

From tonight on, the nightly job sees this folder and runs the fold: it appends to
`1-brain/virtual-me/decisions-ledger.md` and `facts.md` (creating them on first use) and
rebuilds `canon-index.md`.

**STEP 3** — Backfill from the days I already have. For every `living-memory/days/<date>/` that
has a `harvest.md` but no `fold-receipt.md`, run the fold for that day:

```sh
FORCE=1 bash living-memory/bin/nightly.sh <date>
```

Show me the `FOLD=verified` line for each: how many rulings, decisions, and facts were kept and
how many were dropped. Then show me `decisions-ledger.md`. If it's empty because my days so far
were quiet, say so — that's normal, it fills up as we work.

**STEP 4** — Write the seat doc, `1-brain/virtual-me/seat.md`. This is the one page that IS me.
Build it from what already exists — `1-brain/me/my-story.md`, the wiki, `decisions-ledger.md`,
`facts.md`, and anything in `1-brain/my-words/` — and from nothing else. Shape:

```
# <my name> — the seat

<one paragraph: who I am and what I'm building, in my words where you have them>

## What I say YES to
- <bullets — quote me where the ledger has it>

## What I say NO to
- <bullets — quote me>

## How I decide
- <the patterns you can actually see in my rulings — cite the ruling>

## How I talk
- <5-8 phrases or habits from my-words / the record — verbatim>

## Standing rules
- <the sharpest 10-20 rulings from the ledger, copied as-is>

## Open questions
- <things I haven't ruled on that keep coming up>

_Curated <today's date>. Re-curate monthly: "re-curate my seat" — the ledger is the long tail._
```

Quote me wherever you can and mark quotes as quotes. **Where the material is thin, leave the
section short and say so** — an honest half-page beats an invented full one. Then read the seat
back to me in the chat and ask ONE question: "What's wrong in this?" Fix what I say, append it
to the file under today's date, and move on.

**STEP 5** — Build the canon index and show me its "By day" section:

```sh
python3 living-memory/bin/canon-index.py --brain .
```

**STEP 6** — Add this block to my `CLAUDE.md` AND my `AGENTS.md`, under a heading
`## The virtual me`, exactly as written:

```
## The virtual me

`1-brain/virtual-me/` is me, in my own words, quote-checked:

- `seat.md` — who I am, curated. Read it first.
- `decisions-ledger.md` — my rulings and yes/no decisions, each with the verbatim quote it came
  from. A ruling beats your guess. A newer ruling beats an older one.
- `facts.md` — durable facts about me and how to work with me.
- `canon-index.md` — generated map of everything, with one row per day linking post → record.
- `load.md` — the loading protocol.

BEFORE you answer as me, decide like me, draft in my voice, or predict what I'd say yes or no to:
follow `load.md` step by step. Every time. If the ledger and the brain are silent on a question,
say "you haven't ruled on this" before you offer your own read.

When I make a ruling, a decision, or state a durable fact in conversation, write it to the wiki
right then — tonight's fold picks up the record either way, but the wiki is where the current
thinking lives. Never write to the ledger or facts by hand; the nightly checker owns those.
```

**STEP 7** — Prove it. Pick one real question my ledger can answer and answer it *as me*,
following `load.md` out loud (say which file each piece came from). Then tell me in ONE sentence
what to do next. No options, no explanation.
