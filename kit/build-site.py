#!/usr/bin/env python3
"""build-site.py — your living-memory blog as a static site. Standard library, zero deps.

Reads:   living-memory/posts/*.md      (frontmatter + markdown, [[wikilinks]], #tags)
         living-memory/drops/<date>/   (photos referenced by the posts)
Writes:  living-memory/site/           index.html · posts/<slug>.html · t/<term>.html

The memory graph is the point: every post gets a "Threads & backlinks" section listing every
other post that shares a person, place, or tag — that's how days find each other.

  python3 build-site.py                 # local site: ALL posts, private included (it's your machine)
  python3 build-site.py --public-only   # for publishing: EXCLUDES visibility: private

Open it:  open living-memory/site/index.html
"""
import datetime
import html
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LM = os.environ.get("LM_DIR") or os.path.dirname(HERE)   # living-memory/
POSTS = os.path.join(LM, "posts")
DROPS = os.path.join(LM, "drops")
DIST = os.path.join(LM, "site")
SITE_TITLE = os.environ.get("LM_SITE_TITLE", "Living Memory")
IMG_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif")
VID_EXTS = (".mp4", ".mov", ".m4v", ".webm")

CSS = """
:root{--bg:#faf8f4;--fg:#1e1c19;--mut:#6b6660;--acc:#8a5a2b;--card:#fff;--line:#e6e0d6}
@media(prefers-color-scheme:dark){:root{--bg:#16140f;--fg:#ece7de;--mut:#a39c90;--acc:#d9a466;--card:#1f1c16;--line:#2e2a22}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 Georgia,'Iowan Old Style',serif}
main{max-width:760px;margin:0 auto;padding:32px 20px 80px}a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
h1{font-size:1.9em;line-height:1.2;margin:.2em 0 .4em}h2{font-size:1.2em;margin-top:1.8em;border-bottom:1px solid var(--line);padding-bottom:.2em}
.site{font-size:.9em;color:var(--mut);letter-spacing:.06em;text-transform:uppercase}.site a{color:var(--mut)}
.meta{color:var(--mut);font-size:.9em}.feed{list-style:none;padding:0}.feed li{padding:14px 0;border-bottom:1px solid var(--line)}
.feed .date{color:var(--mut);font-size:.85em;display:block}.feed .t{font-size:1.15em}.feed .p{margin:.2em 0 0;color:var(--mut);font-size:.95em}
.chips a{display:inline-block;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:2px 10px;margin:3px 4px 3px 0;font-size:.85em}
figure{margin:1.2em 0}figure img,figure video{max-width:100%;border-radius:6px}figcaption{color:var(--mut);font-size:.9em;margin-top:.3em}
.backlinks{margin-top:2em;padding:14px 18px;background:var(--card);border:1px solid var(--line);border-radius:8px}.backlinks ul{margin:.4em 0 0;padding-left:1.1em}
.shared{color:var(--mut);font-size:.85em}blockquote{border-left:3px solid var(--line);margin:1em 0;padding:.1em 1em;color:var(--mut)}
"""


def parse_front_matter(text):
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw, body = text[3:end].strip("\n"), text[end + 4:].lstrip("\n")
    meta = {}
    for line in raw.splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip()
        if v.startswith("[") and v.endswith("]"):
            meta[k] = [i.strip().strip("\"'") for i in v[1:-1].split(",") if i.strip()]
        else:
            meta[k] = v.strip("\"'")
    return meta, body


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def pretty_date(d):
    try:
        return datetime.date.fromisoformat(d).strftime("%A, %B %-d, %Y")
    except Exception:
        return d


def load_posts(public_only):
    posts, excluded = [], 0
    if not os.path.isdir(POSTS):
        return posts, excluded
    for fn in sorted(os.listdir(POSTS)):
        if not fn.endswith(".md"):
            continue
        meta, body = parse_front_matter(open(os.path.join(POSTS, fn), encoding="utf-8").read())
        vis = (meta.get("visibility") or "private").lower()
        if public_only and vis == "private":
            excluded += 1
            continue
        slug = fn[:-3]
        posts.append({
            "slug": slug, "date": meta.get("date") or slug[:10], "vis": vis,
            "title": meta.get("title") or slug,
            "tags": list(meta.get("tags", [])) + sorted(set(re.findall(r"(?:^|\s)#([a-z0-9][a-z0-9-]*)", body))),
            "people": list(meta.get("people", [])), "places": list(meta.get("places", [])),
            "wikilinks": re.findall(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", body), "body": body,
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts, excluded


def post_terms(p, post_slugs):
    terms = {}
    for label in p["tags"] + p["people"] + p["places"]:
        terms[slugify(label)] = label
    for label in p["wikilinks"]:
        if slugify(label) not in post_slugs:
            terms.setdefault(slugify(label), label)
    return terms


def render_inline(text, post_slugs, image_map):
    out = html.escape(text, quote=False)

    def img(m):
        alt, src = m.group(1), m.group(2)
        fn = os.path.basename(src)
        real = image_map.get(fn)
        if not real:
            return f"<em>[missing: {html.escape(fn)}]</em>"
        cap = f"<figcaption>{alt}</figcaption>" if alt.strip() else ""
        if fn.lower().endswith(VID_EXTS):
            return f'<figure><video controls src="{real}"></video>{cap}</figure>'
        return f'<figure><img src="{real}" alt="{alt}">{cap}</figure>'
    out = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", img, out)
    out = re.sub(r"(?<!!)\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', out)

    def wl(m):
        label = m.group(1).split("|")[0]
        s = slugify(label)
        if s in post_slugs:
            return f'<a href="{s}.html">{label}</a>'
        return f'<a href="../t/{s}.html">{label}</a>'
    out = re.sub(r"\[\[([^\]]+)\]\]", wl, out)
    out = re.sub(r"(?:(?<=\s)|^)#([a-z0-9][a-z0-9-]*)", r'<a href="../t/\1.html">#\1</a>', out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", out)
    return out


def render_body(body, post_slugs, image_map):
    blocks, buf, in_list = [], [], False

    def flush():
        nonlocal buf
        if buf:
            blocks.append("<p>" + render_inline(" ".join(buf), post_slugs, image_map) + "</p>")
            buf = []
    for line in body.splitlines():
        s = line.rstrip()
        if not s.strip():
            flush()
            if in_list:
                blocks.append("</ul>"); in_list = False
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", s)
        if m:
            flush()
            if in_list:
                blocks.append("</ul>"); in_list = False
            lvl = min(len(m.group(1)) + 1, 4)
            blocks.append(f"<h{lvl}>{render_inline(m.group(2), post_slugs, image_map)}</h{lvl}>")
            continue
        if re.match(r"^\s*[-*]\s+", s):
            flush()
            if not in_list:
                blocks.append("<ul>"); in_list = True
            blocks.append("<li>" + render_inline(re.sub(r"^\s*[-*]\s+", "", s), post_slugs, image_map) + "</li>")
            continue
        if s.startswith(">"):
            flush()
            blocks.append("<blockquote>" + render_inline(s.lstrip("> "), post_slugs, image_map) + "</blockquote>")
            continue
        if re.match(r"^!\[[^\]]*\]\([^)]+\)\s*$", s):
            flush()
            blocks.append(render_inline(s, post_slugs, image_map))
            continue
        buf.append(s)
    flush()
    if in_list:
        blocks.append("</ul>")
    return "\n".join(blocks)


def shell(title, rel, inner):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><style>{CSS}</style></head><body><main>'
            f'<div class="site"><a href="{rel}index.html">{html.escape(SITE_TITLE)}</a></div>'
            f'{inner}</main></body></html>')


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(content)


def preview_of(p):
    for line in p["body"].splitlines():
        s = line.strip()
        if s and not s.startswith(("#", "!", "**", "-", ">")):
            s = re.sub(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", r"\1", s)
            return (s[:180] + "…") if len(s) > 180 else s
    return ""


def main():
    public_only = "--public-only" in sys.argv
    posts, excluded = load_posts(public_only)
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, "posts"))
    os.makedirs(os.path.join(DIST, "t"))
    os.makedirs(os.path.join(DIST, "media"))
    post_slugs = {p["slug"] for p in posts}
    terms = {}
    for p in posts:
        p["_terms"] = post_terms(p, post_slugs)
        for s, label in p["_terms"].items():
            terms.setdefault(s, {"label": label, "posts": []})["posts"].append(p)

    for p in posts:
        # copy that day's media next to the site
        image_map = {}
        day_dir = os.path.join(DROPS, p["date"])
        if os.path.isdir(day_dir):
            for fn in os.listdir(day_dir):
                if fn.lower().endswith(IMG_EXTS + VID_EXTS):
                    dst = os.path.join(DIST, "media", p["date"] + "-" + fn)
                    shutil.copy2(os.path.join(day_dir, fn), dst)
                    image_map[fn] = "../media/" + p["date"] + "-" + fn
        body_html = render_body(p["body"], post_slugs, image_map)
        related = []
        for q in posts:
            if q is p:
                continue
            shared = set(p["_terms"]) & set(q["_terms"])
            if shared:
                related.append((q, sorted({p["_terms"][s] for s in shared})))
        bl = ""
        if related:
            items = "".join(f'<li><a href="{q["slug"]}.html">{html.escape(q["title"])}</a> '
                            f'<span class="shared">— shared: {html.escape(", ".join(labels))}</span></li>'
                            for q, labels in related)
            bl = f'<div class="backlinks"><h2>Threads &amp; backlinks</h2><ul>{items}</ul></div>'
        chips = ""
        if p["_terms"]:
            chips = '<div class="chips">' + "".join(
                f'<a href="../t/{s}.html">{html.escape(l)}</a>'
                for s, l in sorted(p["_terms"].items(), key=lambda x: x[1].lower())) + "</div>"
        inner = (f'<div class="meta">{pretty_date(p["date"])} · {p["vis"]}</div>'
                 f'<h1>{html.escape(p["title"])}</h1>{body_html}{chips}{bl}')
        write(os.path.join(DIST, "posts", p["slug"] + ".html"), shell(p["title"], "../", inner))

    for s, t in terms.items():
        items = "".join(f'<li><span class="date">{pretty_date(p["date"])}</span>'
                        f'<a class="t" href="../posts/{p["slug"]}.html">{html.escape(p["title"])}</a></li>'
                        for p in t["posts"])
        write(os.path.join(DIST, "t", s + ".html"),
              shell(t["label"], "../", f'<h1>{html.escape(t["label"])}</h1><ul class="feed">{items}</ul>'))

    feed = "".join(f'<li><span class="date">{pretty_date(p["date"])}</span>'
                   f'<a class="t" href="posts/{p["slug"]}.html">{html.escape(p["title"])}</a>'
                   f'<p class="p">{html.escape(preview_of(p))}</p></li>' for p in posts)
    cloud = '<div class="chips">' + "".join(
        f'<a href="t/{s}.html">{html.escape(t["label"])} ({len(t["posts"])})</a>'
        for s, t in sorted(terms.items(), key=lambda x: -len(x[1]["posts"]))) + "</div>"
    home = (f'<h1>{html.escape(SITE_TITLE)}</h1><ul class="feed">{feed or "<li>No entries yet — tonight’s job writes the first one.</li>"}</ul>'
            f'<h2>Threads</h2>{cloud}')
    write(os.path.join(DIST, "index.html"), shell(SITE_TITLE, "", home))
    print(f"SITE=built POSTS={len(posts)} TERMS={len(terms)} EXCLUDED_PRIVATE={excluded} DIR={DIST}")


if __name__ == "__main__":
    main()
