#!/usr/bin/env python3
"""collect.py — build one day's `record.md`: the verbatim daily corpus.

Reads every Claude Code session transcript (.jsonl) that touched the target day,
keeps YOUR turns and the AI's text turns verbatim (tool calls collapse to a one-line
`[tool: name]` marker), groups them by thread in time order, then appends anything
you dropped that day (Telegram messages / photos / notes in `drops/<day>/`).

The record is PRIVATE. It is never published. It is the thing every other artifact
(harvest, rulings, blog post) is derived from — and the thing every quoted ruling is
verified against, word for word.

Usage:
  python3 collect.py --day 2026-09-09 --out living-memory/days/2026-09-09/record.md
  python3 collect.py --day 2026-09-09 --projects-glob '-Users-me-Documents-AIOS*' ...

Where Claude Code keeps transcripts: ~/.claude/projects/<encoded-folder>/*.jsonl, where
<encoded-folder> is the folder you ran Claude in with every non-alphanumeric character
turned into `-`. By default we read every project under your AIOS umbrella folder
(the parent of your brain), so conversations from any brain inside AIOS count.

Read-only on the transcripts. Standard library only. Exit 0 always; prints one status line.
"""
import argparse
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone

PROJECTS_ROOT = os.path.expanduser("~/.claude/projects")
PER_MSG_CAP = 12000          # a single pasted blob longer than this is trimmed (rare)
MIN_USER_TURNS = 2           # a one-shot automation run has 1 human turn; a conversation has more
NOISE_PREFIXES = (
    "<system-reminder>", "<command-name>", "<command-message>", "Caveat:",
    "Result of calling", "<local-command-stdout>", "[Request interrupted",
    "<user-memory-input>", "Base directory for this skill:", "Launching skill:",
    "<ide_opened_file>", "<ide_selection>",
)
DROP_IMG = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".heic", ".mp4", ".mov", ".m4v", ".webm")


def encode_project_path(path):
    """/Users/me/Documents/AIOS -> -Users-me-Documents-AIOS (Claude Code's folder encoding)."""
    return re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(path))


def local_date(ts):
    if not ts:
        return None
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone().strftime("%Y-%m-%d")
    except Exception:
        return None


def local_time(ts):
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone().strftime("%H:%M")
    except Exception:
        return "??:??"


def extract(rec):
    """-> (role, text). Text blocks verbatim; tool_use -> '[tool: name]'; the rest dropped."""
    m = rec.get("message") or {}
    role = m.get("role")
    c = m.get("content")
    parts = []
    if isinstance(c, str):
        parts.append(c)
    elif isinstance(c, list):
        for b in c:
            if not isinstance(b, dict):
                continue
            t = b.get("type")
            if t == "text":
                parts.append(b.get("text", ""))
            elif t == "tool_use":
                parts.append(f"[tool: {b.get('name', '?')}]")
            # thinking / tool_result / image -> dropped
    text = "\n".join(p for p in parts if p and p.strip()).strip()
    return role, text


def is_noise(text):
    s = text.lstrip()
    return any(s.startswith(p) for p in NOISE_PREFIXES)


def collect_threads(day, projects_glob):
    day_start = datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    mtime_floor = day_start.timestamp() - 26 * 3600
    threads = []
    for pdir in sorted(glob.glob(os.path.join(PROJECTS_ROOT, projects_glob))):
        for f in glob.glob(os.path.join(pdir, "*.jsonl")):
            try:
                if os.path.getmtime(f) < mtime_floor:
                    continue
            except OSError:
                continue
            msgs, first_ts = [], None
            for line in open(f, encoding="utf-8", errors="replace"):
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                if rec.get("type") not in ("user", "assistant") or rec.get("isSidechain"):
                    continue
                if local_date(rec.get("timestamp")) != day:
                    continue
                role, text = extract(rec)
                if not text or (role == "user" and is_noise(text)):
                    continue
                if text.startswith("[tool:") and msgs and msgs[-1][1].startswith("[tool:") \
                        and msgs[-1][0] == role:
                    continue  # collapse runs of tool markers
                if len(text) > PER_MSG_CAP:
                    text = text[:PER_MSG_CAP] + " …[trimmed]"
                if first_ts is None:
                    first_ts = rec.get("timestamp")
                msgs.append((role, text, rec.get("timestamp") or ""))
            user_turns = sum(1 for r, t, _ in msgs if r == "user" and not t.startswith("[tool:"))
            if user_turns >= MIN_USER_TURNS:
                first_user = next((t for r, t, _ in msgs if r == "user"), "")
                name = re.sub(r"\s+", " ", first_user)[:70].strip() or "untitled"
                threads.append({
                    "id": os.path.basename(f)[:8], "name": name, "first_ts": first_ts or "",
                    "turns": user_turns, "msgs": msgs,
                })
    threads.sort(key=lambda t: t["first_ts"])
    return threads


def collect_drops(drops_dir):
    """notes.md text + the list of media files dropped that day."""
    if not os.path.isdir(drops_dir):
        return "", []
    notes = ""
    np = os.path.join(drops_dir, "notes.md")
    if os.path.exists(np):
        notes = open(np, encoding="utf-8", errors="replace").read().strip()
    media = sorted(f for f in os.listdir(drops_dir) if f.lower().endswith(DROP_IMG))
    # loose .md/.txt files besides notes.md count as notes too
    extra = []
    for f in sorted(os.listdir(drops_dir)):
        if f != "notes.md" and f.lower().endswith((".md", ".txt")):
            extra.append(f"### {f}\n" + open(os.path.join(drops_dir, f), encoding="utf-8",
                                                errors="replace").read().strip())
    if extra:
        notes = (notes + "\n\n" + "\n\n".join(extra)).strip()
    return notes, media


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--projects-glob", default="", help="glob under ~/.claude/projects")
    ap.add_argument("--aios-dir", default="", help="AIOS umbrella folder; derives the glob")
    ap.add_argument("--drops", default="", help="drops/<day> folder (Telegram / photos / notes)")
    ap.add_argument("--me", default="ME", help="your name as it appears as a speaker label")
    a = ap.parse_args()

    pg = a.projects_glob or (encode_project_path(a.aios_dir) + "*" if a.aios_dir else "*")
    threads = collect_threads(a.day, pg)
    notes, media = collect_drops(a.drops)

    words = 0
    out = ["---", f"date: {a.day}", "type: record", "private: true",
           "threads:"]
    for t in threads:
        safe = t["name"].replace('"', "'")
        out.append(f'  - {{id: {t["id"]}, name: "{safe}", turns: {t["turns"]}}}')
    out.append(f"drops: {len(media)}")
    out.append("---")
    out.append(f"# Record — {a.day}")
    out.append("")
    out.append("Private. Verbatim. Never published. Every quote in the decisions ledger is checked "
               "against this file.")
    out.append("")
    if threads:
        out.append(f"## Conversations ({len(threads)} thread{'s' if len(threads) != 1 else ''})")
        for t in threads:
            out.append("")
            out.append(f"### {t['name']} — {local_time(t['first_ts'])} · thread {t['id']}")
            for role, text, ts in t["msgs"]:
                who = a.me.upper() if role == "user" else "AI"
                out.append("")
                out.append(f"**{who}:** {text}" if not text.startswith("[tool:") else text)
                words += len(text.split())
    if notes or media:
        out.append("")
        out.append("## Drops (Telegram / photos / notes)")
        if media:
            out.append("")
            out.append("Media: " + ", ".join(media))
        if notes:
            out.append("")
            out.append(notes)
            words += len(notes.split())
    if not threads and not notes and not media:
        out.append("_Nothing recorded this day._")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    status = "written" if (threads or notes or media) else "empty"
    print(f"RECORD={status} DAY={a.day} THREADS={len(threads)} DROPS={len(media)} "
          f"WORDS={words} FILE={a.out} GLOB={pg}")


if __name__ == "__main__":
    main()
