#!/usr/bin/env bash
# nightly.sh — the whole living-memory job for one day. Fail-soft at every step.
#
#   collect  -> days/<day>/record.md        (always written, even if the AI is down)
#   harvest  -> days/<day>/harvest.md       (AI)
#   fold     -> 1-brain/virtual-me/decisions-ledger.md + facts.md   (AI + quote gate)
#               only if 1-brain/virtual-me/ exists (step 02 of the kit)
#   post     -> posts/<day>-<slug>.md       (AI)
#   site     -> site/index.html             (rebuilt every run)
#   canon    -> 1-brain/virtual-me/canon-index.md   (only if virtual-me exists)
#
# Usage:  nightly.sh [YYYY-MM-DD]     default = yesterday (the day that just ended)
#         FORCE=1 nightly.sh <day>    redo the AI steps for a day that already ran
#         AI_CMD="codex exec --skip-git-repo-check -" nightly.sh   (override the AI)
#
# Idempotent: a step whose output already exists is skipped unless FORCE=1, so re-running a
# day never double-appends to the ledger.
set -uo pipefail

BIN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LM="$(dirname "$BIN")"                       # living-memory/
CONFIG="$LM/config.env"
[ -f "$CONFIG" ] && . "$CONFIG"
BRAIN_DIR="${BRAIN_DIR:-$(dirname "$LM")}"
AI_CMD="${AI_CMD:-claude -p}"
ME_NAME="${ME_NAME:-ME}"
export LM_DIR="$LM"
export LM_SITE_TITLE="${SITE_TITLE:-Living Memory}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
export PYTHONUTF8=1                          # Windows: read/write every file as UTF-8

# Windows (Git Bash): native Python can't read /c/Users/... paths, so hand it C:/Users/...
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)
    if command -v cygpath >/dev/null 2>&1; then
      BIN="$(cygpath -m "$BIN")"; LM="$(cygpath -m "$LM")"; BRAIN_DIR="$(cygpath -m "$BRAIN_DIR")"
      export LM_DIR="$LM"
    fi;;
esac

# Python: "python3" on Mac/Linux; on Windows usually "python" ("python3" is often a Store stub).
pick_py() {
  local c
  for c in python3 python "py -3"; do
    if $c -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >/dev/null 2>&1; then
      echo "$c"; return
    fi
  done
  echo python3
}
PY="${PYTHON:-$(pick_py)}"

if [ -n "${1:-}" ]; then DAY="$1"
else DAY="$(date -v-1d '+%Y-%m-%d' 2>/dev/null || date -d 'yesterday' '+%Y-%m-%d')"; fi
D="$LM/days/$DAY"; mkdir -p "$D" "$LM/posts" "$LM/logs" "$LM/drops"
LOG="$LM/logs/nightly.log"; RUN="$D/run.log"
stamp() { date '+%Y-%m-%d %H:%M:%S'; }
say()   { echo "$(stamp) $*" | tee -a "$LOG" >> "$RUN"; echo "$*"; }
VM="$BRAIN_DIR/1-brain/virtual-me"

# Run the AI with the prompt on stdin, stdout to a file. CLAUDECODE is unset so this also
# works when triggered from inside a Claude Code session. Returns non-zero on failure.
ai() {  # ai <outfile> <input files...>
  local out="$1"; shift
  cat "$@" | env -u CLAUDECODE bash -c "$AI_CMD" > "$out.tmp" 2>> "$RUN"
  local rc=$?
  if [ $rc -ne 0 ] || [ ! -s "$out.tmp" ]; then rm -f "$out.tmp"; return 1; fi
  # strip an accidental leading code fence
  sed -e '1{/^```/d;}' -e '${/^```$/d;}' "$out.tmp" > "$out"; rm -f "$out.tmp"
}

say "=== nightly $DAY start (brain=$BRAIN_DIR ai='$AI_CMD' python='$PY')"

# 1. RECORD — always
$PY "$BIN/collect.py" --day "$DAY" --out "$D/record.md" \
  --aios-dir "$(dirname "$BRAIN_DIR")" --drops "$LM/drops/$DAY" --me "$ME_NAME" \
  ${TRANSCRIPT_GLOB:+--projects-glob "$TRANSCRIPT_GLOB"} 2>>"$RUN" | tee -a "$RUN"
if grep -q '^_Nothing recorded this day._' "$D/record.md"; then
  say "EMPTY day — nothing to harvest; rebuilding site only"
  $PY "$BIN/build-site.py" | tee -a "$RUN"
  [ -d "$VM" ] && $PY "$BIN/canon-index.py" --brain "$BRAIN_DIR" | tee -a "$RUN"
  say "=== nightly $DAY done (empty)"; exit 0
fi

# 2. HARVEST
if [ -s "$D/harvest.md" ] && [ "${FORCE:-0}" != "1" ]; then say "harvest exists — skip"
elif ai "$D/harvest.md" "$BIN/prompts/harvest.md" "$D/record.md"; then
  if grep -q '^HARVEST=empty' "$D/harvest.md"; then say "harvest: AI found nothing durable"
  else say "harvest written ($(wc -w < "$D/harvest.md" | tr -d ' ') words)"; fi
else say "WARN harvest failed (AI call) — record.md is safe; continuing"; fi

# 3. FOLD → ledger + facts (only once the virtual-me exists; quote-verified)
if [ -d "$VM" ] && [ -s "$D/harvest.md" ] && ! grep -q '^HARVEST=empty' "$D/harvest.md"; then
  if [ -f "$D/fold-receipt.md" ] && [ "${FORCE:-0}" != "1" ]; then say "fold exists — skip"
  elif ai "$D/fold.md" "$BIN/prompts/fold.md" "$D/harvest.md" "$D/record.md"; then
    $PY "$BIN/verify-quotes.py" "$D/fold.md" "$D/record.md" \
      --ledger "$VM/decisions-ledger.md" --facts "$VM/facts.md" \
      --receipt "$D/fold-receipt.md" --day "$DAY" | tee -a "$RUN"
  else say "WARN fold failed (AI call) — nothing appended"; fi
fi

# 4. POST
EXISTING="$(ls "$LM/posts/$DAY-"*.md 2>/dev/null | head -1)"
if [ -n "$EXISTING" ] && [ "${FORCE:-0}" != "1" ]; then say "post exists — skip ($EXISTING)"
elif [ -s "$D/harvest.md" ] && ! grep -q '^HARVEST=empty' "$D/harvest.md"; then
  {
    echo; echo "# Date: $DAY"; echo
    echo "# Harvest"; cat "$D/harvest.md"; echo
    if [ -f "$LM/drops/$DAY/notes.md" ]; then echo "# Drops (photos and notes I sent in)"; cat "$LM/drops/$DAY/notes.md"; echo; fi
    ls "$LM/drops/$DAY" 2>/dev/null | grep -iE '\.(jpe?g|png|webp|gif|mp4|mov|m4v|webm)$' | sed 's/^/photo file: /'
    if [ -f "$D/fold-receipt.md" ]; then echo; echo "# Saved from this day (rulings / decisions / facts — verified)"; sed -n '/^## Kept/,/^## Dropped/p' "$D/fold-receipt.md" | grep '^- '; fi
    echo; echo "# Prior posts index (slug | title | people | places | tags)"
    $PY - "$LM/posts" "$DAY" <<'PY'
import os, re, sys
posts, day = sys.argv[1], sys.argv[2]
def fm(p):
    t = open(p, encoding="utf-8", errors="replace").read()
    if not t.startswith("---"): return {}
    end = t.find("\n---", 3); m = {}
    for l in t[3:end].splitlines():
        if ":" in l: k, v = l.split(":", 1); m[k.strip()] = v.strip()
    return m
for f in sorted(os.listdir(posts), reverse=True)[:80]:
    if f.endswith(".md") and not f.startswith(day):
        m = fm(os.path.join(posts, f))
        print(f"{f[:-3]} | {m.get('title','')} | {m.get('people','')} | {m.get('places','')} | {m.get('tags','')}")
PY
  } > "$D/.post-input.md"
  if ai "$D/post.md" "$BIN/prompts/post.md" "$D/.post-input.md"; then
    $PY "$BIN/post-save.py" "$D/post.md" --posts "$LM/posts" --day "$DAY" ${FORCE:+--force} | tee -a "$RUN"
  else say "WARN post failed (AI call) — no post tonight; harvest + record are safe"; fi
  rm -f "$D/.post-input.md"
else say "no harvest — no post"; fi

# 5. SITE + 6. CANON
$PY "$BIN/build-site.py" | tee -a "$RUN"
[ -d "$VM" ] && $PY "$BIN/canon-index.py" --brain "$BRAIN_DIR" | tee -a "$RUN"
say "=== nightly $DAY done"
