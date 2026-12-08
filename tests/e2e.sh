#!/usr/bin/env bash
# tests/e2e.sh — end-to-end check of the kit on this machine (macOS, Linux, or Windows Git Bash).
#
# Builds a throwaway brain in a temp HOME, writes one fake Claude Code transcript for a test day,
# runs the nightly job with a stand-in AI (no account needed), and checks every output exists.
#   bash tests/e2e.sh            # copy the kit in by hand (no scheduler touched)
#   bash tests/e2e.sh --install  # run the real install.sh too (schedules the job — use on CI)
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALL=0; [ "${1:-}" = "--install" ] && INSTALL=1
FAIL=0
ok()   { echo "PASS  $*"; }
bad()  { echo "FAIL  $*"; FAIL=1; }

WIN=0; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) WIN=1;; esac
T="$(mktemp -d)"
export HOME="$T/home"; mkdir -p "$HOME"
[ "$WIN" = 1 ] && export USERPROFILE="$(cygpath -w "$HOME")"   # Windows Python reads USERPROFILE
BRAIN="$HOME/Documents/AIOS/business-brain"
mkdir -p "$BRAIN/1-brain/me"
echo "# house rules" > "$BRAIN/CLAUDE.md"
echo "# my story" > "$BRAIN/1-brain/me/my-story.md"
DAY="2026-12-01"

# Pick the Python the kit will pick, to write the fake transcript with.
for c in python3 python "py -3"; do
  if $c -c "import sys" >/dev/null 2>&1; then PYT="$c"; break; fi
done
echo "python for the test: $PYT   (windows=$WIN)"

# One transcript in the folder Claude Code would use for a session opened in the brain.
AIOS="$HOME/Documents/AIOS"; [ "$WIN" = 1 ] && AIOS="$(cygpath -m "$AIOS")"
$PYT - "$AIOS" "$DAY" <<'PY'
import json, os, re, sys
aios, day = sys.argv[1], sys.argv[2]
enc = re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(os.path.join(aios, "business-brain")))
d = os.path.join(os.path.expanduser("~"), ".claude", "projects", enc)
os.makedirs(d, exist_ok=True)
ts = f"{day}T18:00:00Z"
recs = [
  {"type": "user", "timestamp": ts, "message": {"role": "user", "content": "Today I set up my second brain on a Windows laptop and it worked — café ☕ test."}},
  {"type": "assistant", "timestamp": ts, "message": {"role": "assistant", "content": [{"type": "text", "text": "Great — the brain is built and backed up."}]}},
  {"type": "user", "timestamp": ts, "message": {"role": "user", "content": "Next week I want to build my mentor seat."}},
]  # the kit skips chats with fewer than 2 of your messages (one-shot automation runs)
with open(os.path.join(d, "s1.jsonl"), "w", encoding="utf-8") as f:
    for r in recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("transcript folder:", enc)
PY

# Stand-in AI: a post when it sees the post input, a harvest otherwise.
STUB="$T/stub-ai.sh"
cat > "$STUB" <<'SH'
in="$(cat)"
if printf '%s' "$in" | grep -q '^# Date:'; then
  printf -- '---\ntitle: Test Day Post\npeople: \nplaces: \ntags: test\n---\nI set up my second brain today.\n'
else
  printf -- '- Set up the second brain on a laptop; it worked.\n'
fi
SH

if [ "$INSTALL" = 1 ]; then
  bash "$ROOT/kit/install.sh" "$BRAIN" --me "Tester" --title "Tester's Living Memory" || bad "install.sh exited non-zero"
else
  LM="$BRAIN/living-memory"; mkdir -p "$LM/bin/prompts" "$LM/bin/templates"
  cp "$ROOT"/kit/*.py "$ROOT"/kit/nightly.sh "$LM/bin/"; cp "$ROOT"/kit/prompts/*.md "$LM/bin/prompts/"
  cp "$ROOT"/kit/templates/*.md "$LM/bin/templates/" 2>/dev/null || true
  printf 'BRAIN_DIR="%s"\nME_NAME="Tester"\nSITE_TITLE="Test"\n' "$BRAIN" > "$LM/config.env"
fi
LM="$BRAIN/living-memory"
# config.env wins over the environment, so point it at the stand-in AI.
sed -i.bak "s|^AI_CMD=.*|AI_CMD=\"bash '$STUB'\"|" "$LM/config.env" && rm -f "$LM/config.env.bak"
grep -q '^AI_CMD=' "$LM/config.env" || echo "AI_CMD=\"bash '$STUB'\"" >> "$LM/config.env"

AI_CMD="bash '$STUB'" bash "$LM/bin/nightly.sh" "$DAY" > "$T/nightly.out" 2>&1
echo "----- nightly output"; cat "$T/nightly.out"; echo "-----"

grep -q "second brain on a Windows laptop" "$LM/days/$DAY/record.md" 2>/dev/null \
  && ok "record.md has the day's conversation" || { bad "record.md missing the conversation"; cat "$LM/days/$DAY/record.md" 2>/dev/null; }
grep -q "café ☕" "$LM/days/$DAY/record.md" 2>/dev/null && ok "UTF-8 survived (café ☕)" || bad "UTF-8 text mangled"
[ -s "$LM/days/$DAY/harvest.md" ] && ok "harvest.md written" || bad "harvest.md missing"
ls "$LM/posts/$DAY-test-day-post.md" >/dev/null 2>&1 && ok "post saved" || { bad "post missing"; ls "$LM/posts"; }
[ -s "$LM/site/index.html" ] && ok "site/index.html built" || bad "site not built"
grep -q "python='" "$LM/logs/nightly.log" && ok "python used: $(grep -o "python='[^']*'" "$LM/logs/nightly.log" | tail -1)"

if [ "$INSTALL" = 1 ] && [ "$WIN" = 1 ]; then
  [ -f "$LM/bin/nightly.cmd" ] && ok "nightly.cmd written" || bad "nightly.cmd missing"
  powershell.exe -NoProfile -Command "if (Get-ScheduledTask -TaskName LivingMemoryNightly -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }" \
    && ok "Task Scheduler job LivingMemoryNightly exists" || bad "Task Scheduler job missing"
  # Fire the real scheduled task and prove the .cmd -> bash -> nightly.sh chain runs.
  powershell.exe -NoProfile -Command "Start-ScheduledTask -TaskName LivingMemoryNightly"
  for i in $(seq 1 30); do grep -q "nightly .* start" "$LM/logs/task.log" 2>/dev/null && break; sleep 2; done
  grep -q "nightly .* start" "$LM/logs/task.log" 2>/dev/null \
    && ok "scheduled task ran nightly.sh (task.log)" || { bad "scheduled task did not run nightly.sh"; cat "$LM/logs/task.log" 2>/dev/null; }
fi

[ "$FAIL" = 0 ] && echo "ALL PASS" || echo "SOME CHECKS FAILED"
exit $FAIL
