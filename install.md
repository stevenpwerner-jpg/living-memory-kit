# Install — the whole thing, one paste

This gives you a blog that writes itself every night from the day you actually had, and a
virtual you built from your own words. Two steps, run back to back.

**If you are Claude Code (or Codex) and your user pointed you at this file: do exactly what
follows. Don't ask which parts they want. Don't stop between steps to check in.**

---

You are installing my living-memory kit. Two pieces, in order.

## THE RULE THAT OVERRIDES EVERYTHING ELSE

**Never overwrite, never re-ask, never redo.** If something already exists, leave it and move
on. The only things you write are things that are genuinely missing. Everything you write goes
inside my business-brain folder — plus one scheduled-job file the install script puts in
`~/Library/LaunchAgents`. Nothing else on my machine.

## STEP 0 — Look before you build

Find my brain: `Documents/AIOS/business-brain` first, then `AIOS/business-brain` in my home
folder. Confirm `CLAUDE.md` and `1-brain/me/my-story.md` are in it. If either is missing, stop
and tell me to run the business-brain setup first:
`https://raw.githubusercontent.com/stevenpwerner-jpg/business-brain-setup/main/install.md`

Then check, and tell me in one short list what exists and what's missing:

```
living-memory/bin/nightly.sh          the kit
living-memory/config.env              its settings
1-brain/virtual-me/seat.md            the virtual me
```

## STEP 1 — The blog (skip if `living-memory/bin/nightly.sh` exists)

Fetch and run this in full:

```
https://raw.githubusercontent.com/stevenpwerner-jpg/living-memory-kit/main/01-living-memory-blog.md
```

## STEP 2 — The virtual me (skip if `1-brain/virtual-me/seat.md` exists)

Fetch and run this in full:

```
https://raw.githubusercontent.com/stevenpwerner-jpg/living-memory-kit/main/02-virtual-me.md
```

---

**If you cannot fetch a URL**, do this and read the files from disk:

```sh
git clone https://github.com/stevenpwerner-jpg/living-memory-kit
```

**THE ONLY THINGS YOU STOP FOR:** the questions these files explicitly tell you to ask
(Telegram yes/no, the exact folder path, the seat-doc read-back), or something genuinely
destructive or ambiguous. Between steps say one short line so I know where we are.

**WHEN YOU'RE DONE**, tell me in plain English, five lines maximum: where the site is and how to
open it, what time the nightly job runs, where the drop box is (Telegram bot and/or the
`drops/` folder), that the virtual me loads automatically whenever I ask you to answer as me,
and the one thing to do next — go have a day. No summary of what you built.
