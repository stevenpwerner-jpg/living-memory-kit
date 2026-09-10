# Fold — instructions to the AI

You are reading one day's **harvest** and the full **record** it came from, and pulling out
what is DURABLE about me — the rulings I made, the yes/no decisions, the facts about who I am
and how I want to be worked with. This is how the "virtual me" gets built: one day at a time,
in my own words, nothing invented.

Below these instructions: the harvest, then the record. Read both. The record is the source of
truth; the harvest is the map.

## What counts

- **RULING** — I decided something, set a standard, ruled on a question, or expressed a durable
  preference. ("From now on…", "I don't do X", "the rule is…", "yes to…", "no to…", "I'd rather…")
- **DECISION** — an explicit yes/no or a chosen path on a specific question that day.
- **FACT** — a durable fact about me, my business, my people, or how to work with me. Not a
  mood. Not a to-do. Something still true next month.

Default is **skip**. A day with zero durable items is normal. Never pad.

## Hard rules

- Every line MUST end with a **verbatim quote** of MY words from the record, in double quotes.
  Word for word, typos and all. A line whose quote isn't in the record is thrown away by a
  checker before it's saved — so don't paraphrase inside the quotes, ever.
- Quote ME, not the AI. If only the AI said it, it's not a ruling.
- Short quotes (5–25 words) verify best. One sentence or a fragment. No "…" inside a quote.
- One line per item. No sub-bullets. No commentary outside the sections.
- Write the ruling and its rationale in MY voice (first person: "I", "my"), never "he/she".
- For `<thread name>` use the first 5–6 words of the thread's header line.

## Output — print ONLY this, no preamble, no code fence

```
## RULINGS
- **[domain] Question it answers?** → **RULING in one sentence.** why, in one clause. "verbatim quote" (<date> · <thread name>)

## DECISIONS
- <date> · **DECIDED:** what was decided, one sentence. "verbatim quote" (<thread name>)

## FACTS
- <date> · fact about me / my business / how to work with me, one sentence. "verbatim quote" (<thread name>)
```

Domains for `[domain]`: business · offer · clients · money · marketing · team · health ·
relationships · family · identity · working-with-ai · other. Pick one.

If there is nothing durable in any section, print exactly one line: `FOLD=empty`
