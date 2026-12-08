# 01 — The living-memory blog

Every night, while you sleep, your AI reads the day you actually had — every conversation you
had with it, every photo and note you sent in — and writes it up as one entry in a private
blog on your own machine. Every entry links to every earlier day that shares a person, a place,
or a theme. Six months from now you have the story of your year, and your AI has a memory of
you it can actually search.

**You need a business brain first** (business-brain-setup, steps 01 and 02). This installs
inside it.

**If you are Claude Code (or Codex) and your user pointed you at this file: do exactly what
follows. Don't summarize it back to them. Just run it.**

---

I want a blog that writes itself every night from my day. Set it up.

**HARD RULES:**

- Show me each command BEFORE you run it, with one plain sentence on what it does.
- Everything you write goes inside my business-brain folder, plus one scheduled-job file in
  `~/Library/LaunchAgents`. Nothing else on my machine changes.
- Never overwrite anything that's already there. If the kit is already installed, refresh the
  scripts in `living-memory/bin/` and leave everything else alone.
- Nothing about me gets uploaded anywhere. The nightly job calls the same AI I'm talking to now,
  on this machine. If a step would send my files to any other service, stop and tell me.
- If a step fails, STOP and tell me plainly what happened. Don't try three more things.

**STEP 1** — Find my brain (`AIOS/business-brain`; check `Documents/AIOS/business-brain` first).
Tell me the exact path and confirm `CLAUDE.md` is in it. If you can't find it, stop and ask —
do not create one.

**STEP 2** — Get the kit and install it into my brain. Clone into a temporary folder, then run
the installer with my brain's path, my first name, and the AI you are:

```sh
git clone https://github.com/stevenpwerner-jpg/living-memory-kit /tmp/living-memory-kit
bash /tmp/living-memory-kit/kit/install.sh "<my brain path>" --me "<my first name>" --title "<my first name>'s Living Memory"
```

If you are Codex rather than Claude Code, add `--ai "codex exec --skip-git-repo-check -"`.

The installer copies the scripts to `living-memory/bin/`, writes `living-memory/config.env`,
creates `drops/ days/ posts/ site/ logs/`, and schedules the nightly job at **2:30am** via
launchd on a Mac, or **Task Scheduler** on Windows (on Linux it prints the cron line instead).
Show me its output.

**On Windows:** run both commands above in **Git Bash** (it comes with Git for Windows). The kit
finds Python on its own (`python3`, `python` or `py -3`) and fixes Windows paths itself. Then check
two things in Git Bash before you go on: `python --version` works, and `claude --version` works.
If `claude` isn't found, install Claude for the command line and sign in once, because the
nightly job calls it.

**STEP 3** — Ask me ONE question and wait: **"Do you use Telegram?"**

- **Yes** → walk me through it, one step at a time, waiting for me each time:
  1. In Telegram, message **@BotFather**, send `/newbot`, pick any name, and copy the token it
     gives you.
  2. Paste the token to you. You write it to `living-memory/telegram.env` as
     `TELEGRAM_TOKEN=<token>` (that file is git-ignored; never print it back to me).
  3. I send my new bot any message — a photo or "hi". Then you run
     `python3 living-memory/bin/telegram-poller.py --once` and show me it saved something to
     `living-memory/drops/<today>/`. If it didn't, check the token and try once more.
  4. Re-run the installer with `--telegram` added to the same command from Step 2 so the poller
     runs every minute. From now on anything I send that bot — photos, voice notes, a line of
     text — is in that night's entry.
- **No** → tell me in two lines: I can drop photos and notes into `living-memory/drops/<today>/`
  any time (a `notes.md` file there is read as my notes), and if I ever want the Telegram
  version, say "set up my Telegram drop box" and you'll do it then.

Both paths end in the same folder. Neither is required — the blog runs on my conversations alone.

**STEP 4** — Prove it works, on yesterday's real day. Run:

```sh
bash living-memory/bin/nightly.sh
```

It writes yesterday's `days/<date>/record.md` (always), then `harvest.md`, then the post, then
rebuilds the site. It takes a few minutes because it calls the AI two or three times. Show me
the last lines of the output. If yesterday had no conversations, run it for the most recent day
that did (`bash living-memory/bin/nightly.sh 2026-09-08`) — a day with nothing in it is not a
failure.

Then open the site:

```sh
open living-memory/site/index.html
```

(`xdg-open` on Linux, `start` on Windows.) Tell me the title of the post it wrote.

**STEP 5** — Add this block to my `CLAUDE.md` AND my `AGENTS.md` (create `AGENTS.md` as a copy
of `CLAUDE.md` if it doesn't exist), under a heading `## Living memory`, exactly as written:

```
## Living memory

Every night a job writes yesterday's entry in my living-memory blog from our conversations and
whatever I dropped in. Files:

- `living-memory/days/<date>/record.md` — the verbatim record of that day. PRIVATE. Never
  publish it, never paste it anywhere, never quote it to anyone but me.
- `living-memory/posts/` — the daily entries. `living-memory/site/index.html` — the blog.
- `living-memory/drops/<date>/` — my drop box (Telegram bot and/or files I put there).

When I ask "what happened on <date>", "when did I last talk about X", or "who was at Y" —
search `living-memory/` first. The posts cross-link by person, place, and theme, and each
links its record. Trace it: post → record → the actual conversation.

To re-run a day: `FORCE=1 bash living-memory/bin/nightly.sh <date>`.
```

**STEP 6** — Tell me in ONE sentence what to do next. No options, no explanation.

---

## Optional — publish it (only if I ask)

The site in `living-memory/site/` is a plain folder of HTML. It builds with **every** post by
default, private ones included, because it's on my machine. To publish, build the public
version and push that folder to a host **I own**:

```sh
python3 living-memory/bin/build-site.py --public-only      # excludes visibility: private
```

- **GitHub Pages:** make a repo of your own, copy `living-memory/site/` into it, push, and turn
  on Pages in the repo settings (Settings → Pages → branch `main`, folder `/`).
- **Cloudflare Pages:** `npx wrangler pages deploy living-memory/site --project-name <name>`
  after `npx wrangler login` with your own account.

A post is public only if its frontmatter says `visibility: public` or `friends`. The nightly
writer defaults every post to `private`. The record is never in the site at all.
