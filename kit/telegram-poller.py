#!/usr/bin/env python3
"""telegram-poller.py — everything you send your own Telegram bot lands in today's drops.

Photos, videos, voice notes, documents and plain text you send the bot are saved to
`living-memory/drops/<today>/` (media as files, text and captions appended to `notes.md`).
The nightly job folds that folder into the day's record. Nothing is sent anywhere except
back to you as a one-line "saved" reply.

Setup (one time):
  1. In Telegram, message @BotFather -> /newbot -> pick a name -> copy the token.
  2. Put it in living-memory/telegram.env as:   TELEGRAM_TOKEN=123456:ABC...
  3. Send your bot any message. The first chat that talks to it is locked in as yours.
  4. Run:  python3 telegram-poller.py --once   (should print what it saved)
     The install script schedules it to run every minute.

Standard library only. Long-polls the official Bot API (getUpdates). Files above Telegram's
20MB bot limit can't be fetched — you get a reply telling you so.
"""
import argparse
import datetime
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LM = os.environ.get("LM_DIR") or os.path.dirname(HERE)
ENV = os.path.join(LM, "telegram.env")
STATE = os.path.join(LM, "telegram-state.json")
DROPS = os.path.join(LM, "drops")
API = "https://api.telegram.org/bot{token}/{method}"
LIMIT = 20 * 1024 * 1024
LOG = os.path.join(LM, "logs", "telegram.log")


def log(msg):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")


def token():
    if not os.path.exists(ENV):
        sys.exit(f"no {ENV} — put TELEGRAM_TOKEN=... in it (see the docstring)")
    for line in open(ENV):
        line = line.strip()
        if line.startswith("TELEGRAM_TOKEN="):
            return line.split("=", 1)[1].strip().strip("\"'")
    sys.exit("TELEGRAM_TOKEN not found in telegram.env")


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {"offset": 0, "chat_id": None}


def save_state(s):
    json.dump(s, open(STATE, "w"))


def api(tok, method, **params):
    url = API.format(token=tok, method=method)
    data = urllib.parse.urlencode(params).encode() if params else None
    with urllib.request.urlopen(url, data=data, timeout=60) as r:
        d = json.load(r)
    if not d.get("ok"):
        raise RuntimeError(f"{method}: {d}")
    return d["result"]


def today_dir():
    d = os.path.join(DROPS, datetime.date.today().isoformat())
    os.makedirs(d, exist_ok=True)
    return d


def note(line):
    with open(os.path.join(today_dir(), "notes.md"), "a", encoding="utf-8") as fh:
        fh.write(f"- {datetime.datetime.now():%H:%M} {line}\n")


def download(tok, file_id, fallback_ext):
    fp = api(tok, "getFile", file_id=file_id)["file_path"]
    ext = os.path.splitext(fp)[1] or fallback_ext
    name = f"{datetime.datetime.now():%H%M%S}-{file_id[-6:]}{ext}"
    url = f"https://api.telegram.org/file/bot{tok}/{fp}"
    with urllib.request.urlopen(url, timeout=120) as r, open(os.path.join(today_dir(), name), "wb") as out:
        out.write(r.read())
    return name


def handle(tok, m):
    """-> one-line description of what was saved, or None."""
    cap = (m.get("caption") or "").strip()
    if m.get("photo"):
        fn = download(tok, m["photo"][-1]["file_id"], ".jpg")
        note(f"![{fn}]({fn})" + (f" — {cap}" if cap else ""))
        return f"photo {fn}"
    for kind, ext in (("video", ".mp4"), ("voice", ".ogg"), ("audio", ".mp3"),
                      ("document", ""), ("video_note", ".mp4")):
        f = m.get(kind)
        if f:
            if (f.get("file_size") or 0) > LIMIT:
                return "TOO_BIG"
            fn = download(tok, f["file_id"], ext or os.path.splitext(f.get("file_name", ""))[1] or ".bin")
            note(f"[{kind}] {fn}" + (f" — {cap}" if cap else ""))
            return f"{kind} {fn}"
    txt = (m.get("text") or "").strip()
    if txt and not txt.startswith("/"):
        note(txt)
        return "note"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true", help="one poll, then exit (default)")
    ap.add_argument("--timeout", type=int, default=20)
    a = ap.parse_args()
    tok = token()
    st = load_state()
    try:
        updates = api(tok, "getUpdates", offset=st["offset"] + 1 if st["offset"] else 0,
                      timeout=a.timeout)
    except (urllib.error.URLError, TimeoutError) as e:
        log(f"network: {e}")
        return
    saved, toobig = [], 0
    for u in updates:
        st["offset"] = max(st["offset"], u["update_id"])
        m = u.get("message") or u.get("channel_post")
        if not m:
            continue
        chat = m["chat"]["id"]
        if st["chat_id"] is None:
            st["chat_id"] = chat
            log(f"locked to chat {chat}")
        if chat != st["chat_id"]:
            continue
        try:
            r = handle(tok, m)
        except Exception as e:
            log(f"WARN {e}")
            continue
        if r == "TOO_BIG":
            toobig += 1
        elif r:
            saved.append(r)
    save_state(st)
    if saved or toobig:
        d = datetime.date.today().isoformat()
        msg = f"Saved {len(saved)} to today's memory ({d})." if saved else ""
        if toobig:
            msg += f" {toobig} file(s) over Telegram's 20MB bot limit — drop those in living-memory/drops/{d}/ directly."
        try:
            api(tok, "sendMessage", chat_id=st["chat_id"], text=msg.strip())
        except Exception as e:
            log(f"WARN reply failed: {e}")
        log(f"saved {saved} toobig={toobig}")
        print(f"TELEGRAM=saved N={len(saved)} TOOBIG={toobig} DIR={today_dir()}")
    else:
        print("TELEGRAM=idle")


if __name__ == "__main__":
    main()
