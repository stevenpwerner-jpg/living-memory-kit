#!/usr/bin/env python3
"""verify-quotes.py — the honesty gate for the virtual me.

Takes the AI's fold output and the day's record. Keeps ONLY the lines whose double-quoted
text is a real, whitespace/punctuation-normalized substring of the record. Everything else
is dropped and listed in the receipt. Nothing paraphrased or invented ever reaches the ledger.

Usage:
  python3 verify-quotes.py <fold.md> <record.md> --ledger <decisions-ledger.md> \
      --facts <facts.md> --receipt <fold-receipt.md> --day <YYYY-MM-DD>

Standard library only. Exit 0 on success (even if everything was dropped); exit 2 on bad args.
"""
import argparse
import os
import re
import sys

QUOTE = re.compile(r'[“"]([^"”]{4,}?)[”"]')


def norm(s):
    s = s.lower().replace("’", "'").replace("‘", "'")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def append(path, header, lines):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8") as fh:
        if new:
            fh.write(header)
        for ln in lines:
            fh.write(ln.rstrip() + "\n")


LEDGER_HEADER = """# Decisions ledger — the rulings, in my own words

Append-only. Every line ends with a verbatim quote of mine that was checked against that
day's record before it was saved. Rulings first (standing rules), then dated decisions.
Nothing here was written by hand; nothing here is paraphrased inside the quotes.

"""
FACTS_HEADER = """# Facts about me — quote-verified

Append-only. Durable facts about me, my business, my people, and how to work with me. Each
line carries the verbatim quote it came from.

"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fold")
    ap.add_argument("record")
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--receipt", required=True)
    ap.add_argument("--day", required=True)
    a = ap.parse_args()

    fold = open(a.fold, encoding="utf-8", errors="replace").read()
    record = norm(open(a.record, encoding="utf-8", errors="replace").read())

    section = None
    kept = {"RULINGS": [], "DECISIONS": [], "FACTS": []}
    dropped = []
    for raw in fold.splitlines():
        line = raw.strip()
        m = re.match(r"^##\s+(RULINGS|DECISIONS|FACTS)\b", line)
        if m:
            section = m.group(1)
            continue
        if not line.startswith("- ") or section is None:
            continue
        quotes = QUOTE.findall(line)
        if not quotes:
            dropped.append((section, line, "no quote"))
            continue
        bad = [q for q in quotes if norm(q) not in record]
        if bad:
            dropped.append((section, line, f"quote not in record: {bad[0][:80]}"))
            continue
        kept[section].append(line)

    if kept["RULINGS"] or kept["DECISIONS"]:
        block = []
        if kept["RULINGS"]:
            block += kept["RULINGS"]
        if kept["DECISIONS"]:
            block += kept["DECISIONS"]
        append(a.ledger, LEDGER_HEADER, [f"", f"<!-- {a.day} -->"] + block)
    if kept["FACTS"]:
        append(a.facts, FACTS_HEADER, [f"", f"<!-- {a.day} -->"] + kept["FACTS"])

    n_k = sum(len(v) for v in kept.values())
    rec = [f"# Fold receipt — {a.day}", "",
           f"Kept {n_k} · dropped {len(dropped)} (every kept line's quote is a verified substring "
           f"of record.md)", ""]
    for sec, lines in kept.items():
        if lines:
            rec.append(f"## Kept — {sec} → " + (a.facts if sec == "FACTS" else a.ledger))
            rec += lines + [""]
    if dropped:
        rec.append("## Dropped (not saved)")
        for sec, line, why in dropped:
            rec.append(f"- [{sec}] {why} — {line[:160]}")
    os.makedirs(os.path.dirname(os.path.abspath(a.receipt)), exist_ok=True)
    open(a.receipt, "w", encoding="utf-8").write("\n".join(rec) + "\n")
    print(f"FOLD=verified DAY={a.day} RULINGS={len(kept['RULINGS'])} "
          f"DECISIONS={len(kept['DECISIONS'])} FACTS={len(kept['FACTS'])} DROPPED={len(dropped)}")


if __name__ == "__main__":
    main()
