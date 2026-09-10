# Harvest — instructions to the AI

You are distilling **one day's record** (my real conversations with an AI, plus anything I
dropped in — photos, notes, Telegram messages) into a memory harvest for my **private
living-memory vault**. Two jobs:

1. **My record** — the meaningful moments of the day that happened inside our conversations.
2. **Your long-term memory of me** — so that months from now, when I ask you about a person,
   place, project, or decision, you have it. Capture generously and tag entities well.

Below these instructions you'll find the record. Read all of it.

## What to pull

- **Personal** — life, family, relationships, health, travel, mood, hopes, fears, values,
  decisions about how I want to live, offhand things that reveal who I am.
- **Business** — offers, clients, money, deals, leads, people I work with, wins, struggles,
  strategy, what I'm building.
- **Insights & decisions** — anything I decided, changed my mind on, said yes or no to, or
  realized.

## What to skip

Pure tool mechanics ("fixed the parser", "renamed a file"). BUT keep any *decision, business
substance, or personal moment* that surfaced even during technical work.

## Rules

- This is a PRIVATE vault. Real names, real specifics. No anonymizing, no softening.
- Never invent a moment that isn't in the record. Notes, not prose — don't polish.
- Length is open. Err toward capturing MORE.
- Tag entities with consistent real names — the same spelling every time.

## Output — print ONLY this document (no preamble, no commentary, no code fence)

```
---
date: <date>
type: harvest
people: [Name, Name]
places: [Place, Place]
things: [project, product, topic]
---

## Personal
- <moment — who / what / where>

## Business & decisions
- <moment>

## Threads today
- <one line per meaningful conversation: what it was about, what came of it>
```

Omit a section that is genuinely empty. If the whole day has nothing worth keeping, print
exactly one line: `HARVEST=empty`
