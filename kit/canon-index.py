#!/usr/bin/env python3
"""canon-index.py — rebuild `1-brain/virtual-me/canon-index.md`, the generated map of the
virtual me. Never hand-edited (it says so at the top). Rebuilt every night after the fold.

Sections:
  By source   — the seat doc, the ledger (ruling/decision counts), facts, every wiki page,
                every file in 1-brain/
  By day      — newest first: date · record · harvest · post · threads that day
                so any answer can be traced index -> post -> record -> the actual conversation.

Usage: python3 canon-index.py --brain <business-brain dir>
"""
import argparse
import os
import re


def count_lines(path, pat=r"^- "):
    if not os.path.exists(path):
        return 0
    return sum(1 for l in open(path, encoding="utf-8", errors="replace") if re.match(pat, l))


def first_line(path):
    try:
        for l in open(path, encoding="utf-8", errors="replace"):
            s = l.strip()
            if s and not s.startswith(("---", "#")):
                return s[:110]
    except OSError:
        pass
    return ""


def fm(path):
    meta = {}
    try:
        txt = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return meta
    if txt.startswith("---"):
        end = txt.find("\n---", 3)
        for line in txt[3:end].splitlines():
            if ":" in line and not line.startswith(" "):
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brain", required=True)
    a = ap.parse_args()
    B = os.path.abspath(a.brain)
    VM = os.path.join(B, "1-brain", "virtual-me")
    LM = os.path.join(B, "living-memory")
    out = os.path.join(VM, "canon-index.md")
    rel = lambda p: os.path.relpath(p, VM)

    L = ["# Canon index — generated, do not edit by hand",
         "",
         "Rebuilt nightly by `living-memory/bin/canon-index.py`. This is the map of the virtual me: "
         "where every durable thing lives, and one row per day so any answer can be traced back "
         "to the conversation it came from.",
         "", "## By source", ""]
    seat = os.path.join(VM, "seat.md")
    ledger = os.path.join(VM, "decisions-ledger.md")
    facts = os.path.join(VM, "facts.md")
    load = os.path.join(VM, "load.md")
    L.append(f"- [seat.md]({rel(seat)}) — who I am, curated{'' if os.path.exists(seat) else ' (not written yet)'}")
    L.append(f"- [load.md]({rel(load)}) — how to load the virtual me before answering as me")
    L.append(f"- [decisions-ledger.md]({rel(ledger)}) — {count_lines(ledger)} quote-verified rulings/decisions")
    L.append(f"- [facts.md]({rel(facts)}) — {count_lines(facts)} quote-verified facts")
    wiki = os.path.join(B, "wiki")
    if os.path.isdir(wiki):
        pages = sorted(f for f in os.listdir(wiki) if f.endswith(".md"))
        L += ["", f"### Wiki ({len(pages)} pages)", ""]
        for f in pages:
            L.append(f"- [{f[:-3]}]({rel(os.path.join(wiki, f))}) — {first_line(os.path.join(wiki, f))}")
    brain = os.path.join(B, "1-brain")
    L += ["", "### 1-brain/", ""]
    for root, dirs, files in os.walk(brain):
        dirs[:] = sorted(d for d in dirs if d != "virtual-me")
        for f in sorted(files):
            if f.endswith((".md", ".txt")) and f != "what-goes-here.md":
                p = os.path.join(root, f)
                L.append(f"- [{os.path.relpath(p, brain)}]({rel(p)})")

    L += ["", "## By day (newest first)", ""]
    days = os.path.join(LM, "days")
    posts = os.path.join(LM, "posts")
    post_by_day = {}
    if os.path.isdir(posts):
        for f in os.listdir(posts):
            if f.endswith(".md"):
                post_by_day.setdefault(f[:10], []).append(f)
    if os.path.isdir(days):
        for d in sorted(os.listdir(days), reverse=True):
            dd = os.path.join(days, d)
            if not os.path.isdir(dd):
                continue
            parts = [f"**{d}**"]
            r = os.path.join(dd, "record.md")
            if os.path.exists(r):
                parts.append(f"[record]({rel(r)})")
            h = os.path.join(dd, "harvest.md")
            if os.path.exists(h) and os.path.getsize(h) > 40:
                parts.append(f"[harvest]({rel(h)})")
            for pf in sorted(post_by_day.get(d, [])):
                parts.append(f"[post]({rel(os.path.join(posts, pf))})")
            fr = os.path.join(dd, "fold-receipt.md")
            if os.path.exists(fr):
                parts.append(f"[fold]({rel(fr)})")
            threads = []
            if os.path.exists(r):
                for line in open(r, encoding="utf-8", errors="replace"):
                    m = re.match(r'\s+- \{id: \w+, name: "(.*)", turns', line)
                    if m:
                        threads.append(m.group(1)[:50])
                    if line.startswith("# "):
                        break
            if threads:
                parts.append("threads: " + " · ".join(threads))
            L.append("- " + " · ".join(parts))
    os.makedirs(VM, exist_ok=True)
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"CANON=built FILE={out} LINES={len(L)}")


if __name__ == "__main__":
    main()
