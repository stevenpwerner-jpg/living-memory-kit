#!/usr/bin/env python3
"""post-save.py — take the AI's post (stdin or file), name it, save it into posts/.

  python3 post-save.py days/<day>/post.md --posts living-memory/posts --day <day> [--force]

The file becomes posts/<day>-<slug-of-title>.md. Refuses to overwrite unless --force.
"""
import argparse
import os
import re
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--posts", required=True)
    ap.add_argument("--day", required=True)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    text = open(a.src, encoding="utf-8", errors="replace").read().strip()
    if not text or text.startswith("POST=empty"):
        print(f"POST=empty DAY={a.day}")
        return
    # strip anything before the frontmatter (a stray preamble line)
    i = text.find("---")
    if i > 0:
        text = text[i:]
    m = re.search(r"^title:\s*(.+)$", text, re.M)
    title = m.group(1).strip().strip("\"'") if m else "day"
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60] or "day"
    if not re.search(r"^date:\s*", text, re.M):
        text = text.replace("---", f"---\ndate: {a.day}", 1)
    os.makedirs(a.posts, exist_ok=True)
    existing = [f for f in os.listdir(a.posts) if f.startswith(a.day + "-") and f.endswith(".md")]
    if existing and not a.force:
        print(f"POST=exists DAY={a.day} FILE={existing[0]}")
        return
    for f in existing:
        os.remove(os.path.join(a.posts, f))
    path = os.path.join(a.posts, f"{a.day}-{slug}.md")
    open(path, "w", encoding="utf-8").write(text + "\n")
    print(f"POST=written DAY={a.day} FILE={path} WORDS={len(text.split())}")


if __name__ == "__main__":
    main()
