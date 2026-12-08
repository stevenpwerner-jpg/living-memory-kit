# Living Memory Kit

A blog that writes itself every night from the day you actually had — and, on top of it, a
**virtual you**: a corpus of your own words, your yes-and-no decisions, and the facts about you,
built one day at a time and quote-checked so nothing in it is invented.

**Each file is written for your AI to read and follow.** You don't copy and paste the whole thing.
You point Claude at the link and it does the rest.

**You need a business brain first** — the folder from
[business-brain-setup](https://github.com/stevenpwerner-jpg/business-brain-setup) (steps 01 and 02
at minimum). This kit installs *inside* that folder.

---

## How to use these

### Option 1 — paste the link (fastest)

In Claude Code, paste one line:

```
Read https://raw.githubusercontent.com/stevenpwerner-jpg/living-memory-kit/main/install.md and do exactly what it says.
```

That runs both steps back to back. To run one step on its own, swap `install.md` for the
step's filename.

### Option 2 — clone it once (most reliable)

```sh
git clone https://github.com/stevenpwerner-jpg/living-memory-kit
```

Then tell Claude:

```
Read install.md in the living-memory-kit folder and do exactly what it says.
```

---

## The steps

| | File | What it does | When |
|---|---|---|---|
| **01** | [`01-living-memory-blog.md`](01-living-memory-blog.md) | The nightly blog: every day's conversations + photos + notes → a private post, cross-linked to every related day, on a site on your own machine | **Start here** |
| **02** | [`02-virtual-me.md`](02-virtual-me.md) | The virtual you: a decisions ledger (quote-verified), a facts file, a seat doc, a canon index, and the rule that makes your AI load all of it before it speaks as you | Right after 01 |

`install.md` runs both. 01 works on its own; 02 needs 01.

---

## What runs every night

```
your Claude Code conversations that day   ─┐
photos / notes you sent your Telegram bot  ├─►  record.md   (verbatim, private, never published)
anything you dropped in drops/<day>/      ─┘        │
                                                    ▼
                                               harvest.md   (the moments, entity-tagged)
                                                    │
                          ┌─────────────────────────┼──────────────────────────┐
                          ▼                         ▼                          ▼
                 decisions-ledger.md           the day's post              canon-index.md
                 facts.md   (02 only;          cross-linked to every       (02 only; the map
                 every quote checked           prior day that shares       of the virtual you)
                 against record.md)            a person / place / theme
                                                    │
                                                    ▼
                                          living-memory/site/index.html
```

If the AI call fails on any night, `record.md` is still written. Nothing is lost; the derived
files catch up the next time it runs (`FORCE=1 living-memory/bin/nightly.sh <date>`).

---

## Private first

- `record.md` is private. It is never published, and it is the only thing the ledger's quotes
  are verified against.
- The site builds on your own computer (`living-memory/site/`). Publishing is a separate,
  optional, one-command step in `01`, to *your own* GitHub Pages or Cloudflare Pages account.
  Nothing ever goes to anyone else's account.
- Telegram is optional. If you have it, your own bot (made with BotFather, token on your machine)
  is a drop box. If you don't, the `drops/<day>/` folder is the same drop box.

---

## What's in `kit/`

| File | Job |
|---|---|
| `collect.py` | reads that day's Claude Code transcripts + drops → `record.md` |
| `prompts/harvest.md` · `fold.md` · `post.md` | the three instructions the AI follows each night |
| `verify-quotes.py` | the honesty gate — keeps only ledger lines whose quote is really in the record |
| `post-save.py` | names and saves the post |
| `build-site.py` | the static site with backlinks (stdlib, zero dependencies) |
| `canon-index.py` | rebuilds the canon index |
| `telegram-poller.py` | your bot → `drops/<today>/` |
| `nightly.sh` | runs the whole thing, fail-soft, idempotent |
| `install.sh` | copies the kit into your brain and schedules the nightly job (launchd) |
| `launchd/` | the two job templates |
| `templates/load.md` | the "load the virtual me" protocol |

Standard library Python + bash. No pip, no npm, no accounts.

---

## Windows / Linux

**Windows** works out of the box from **Git Bash** (comes with Git for Windows). `install.sh`
writes `living-memory/bin/nightly.cmd` and registers a Task Scheduler job, **LivingMemoryNightly**,
that runs it daily (and as soon as the computer is next on, if it was off). The scripts pick
whichever Python works (`python3`, `python`, or `py -3`; override with `PYTHON=...`) and convert
Git Bash paths (`/c/Users/...`) to the `C:/Users/...` form Windows Python reads. The nightly job
calls `claude -p`, so Claude for the command line must be installed and signed in.
Tested on GitHub's `windows-latest` runner — see `.github/workflows/windows-test.yml`.

**Linux:** `install.sh` prints the cron line to add. Claude Code's transcripts live in
`~/.claude/projects/` on every platform.

---

Built for the sprint. MIT licensed — use it however you like.
