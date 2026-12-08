#!/usr/bin/env bash
# install.sh — put the living-memory kit inside your brain and schedule the nightly job.
#
#   bash kit/install.sh <path-to-business-brain> [--ai "claude -p"] [--me "Your Name"]
#                       [--hour 2] [--minute 30] [--telegram] [--title "Steve's Living Memory"]
#
# What it does (all inside your brain folder, nothing else on your machine is touched except
# one launchd job file in ~/Library/LaunchAgents on a Mac, or one Task Scheduler job on Windows):
#   <brain>/living-memory/bin/        the scripts + prompts (a copy — safe to update later)
#   <brain>/living-memory/config.env  where your brain is, which AI to call, your name
#   <brain>/living-memory/drops/ days/ posts/ site/ logs/
#   ~/Library/LaunchAgents/com.living-memory.nightly.plist   (macOS — runs nightly)
#   ~/Library/LaunchAgents/com.living-memory.telegram.plist  (only with --telegram — every minute)
# Re-running is safe: it refreshes bin/ and never overwrites config.env, drops, posts, or days.
set -euo pipefail
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BRAIN="${1:-}"; shift || true
[ -n "$BRAIN" ] && [ -d "$BRAIN" ] || { echo "usage: install.sh <path-to-business-brain> [options]"; exit 2; }
BRAIN="$(cd "$BRAIN" && pwd)"
AI="claude -p"; ME="ME"; HOUR=2; MIN=30; TG=0; TITLE="Living Memory"
while [ $# -gt 0 ]; do
  case "$1" in
    --ai) AI="$2"; shift 2;; --me) ME="$2"; shift 2;; --hour) HOUR="$2"; shift 2;;
    --minute) MIN="$2"; shift 2;; --telegram) TG=1; shift;; --title) TITLE="$2"; shift 2;;
    *) echo "unknown option $1"; exit 2;;
  esac
done
LM="$BRAIN/living-memory"
mkdir -p "$LM/bin/prompts" "$LM/drops" "$LM/days" "$LM/posts" "$LM/site" "$LM/logs"
cp "$KIT"/*.py "$KIT"/nightly.sh "$LM/bin/"
cp "$KIT"/prompts/*.md "$LM/bin/prompts/"
mkdir -p "$LM/bin/templates" && cp "$KIT"/templates/*.md "$LM/bin/templates/" 2>/dev/null || true
chmod +x "$LM/bin/"*.sh "$LM/bin/"*.py
if [ ! -f "$LM/config.env" ]; then
  cat > "$LM/config.env" <<EOF
# living-memory config — edit freely. Sourced by bin/nightly.sh.
BRAIN_DIR="$BRAIN"
AI_CMD="$AI"            # the headless AI. Claude: "claude -p"   Codex: "codex exec --skip-git-repo-check -"
ME_NAME="$ME"            # your speaker label in record.md
SITE_TITLE="$TITLE"
# TRANSCRIPT_GLOB=""     # advanced: override which ~/.claude/projects/* folders are read
EOF
fi
[ -f "$LM/.gitignore" ] || printf 'telegram.env\ntelegram-state.json\nsite/\nlogs/\n__pycache__/\n' > "$LM/.gitignore"
echo "kit installed -> $LM"

if [ "$(uname)" = "Darwin" ]; then
  LA="$HOME/Library/LaunchAgents"; mkdir -p "$LA"
  P="$LA/com.living-memory.nightly.plist"
  sed -e "s|__NIGHTLY__|$LM/bin/nightly.sh|g" -e "s|__LOGS__|$LM/logs|g" \
      -e "s|__HOUR__|$HOUR|g" -e "s|__MINUTE__|$MIN|g" "$KIT/launchd/com.living-memory.nightly.plist" > "$P"
  launchctl bootout "gui/$(id -u)" "$P" 2>/dev/null || true
  launchctl bootstrap "gui/$(id -u)" "$P"
  echo "nightly job scheduled: every day at $(printf '%02d:%02d' "$HOUR" "$MIN") -> $P"
  if [ "$TG" = "1" ]; then
    T="$LA/com.living-memory.telegram.plist"
    sed -e "s|__POLLER__|$LM/bin/telegram-poller.py|g" -e "s|__LOGS__|$LM/logs|g" \
        "$KIT/launchd/com.living-memory.telegram.plist" > "$T"
    launchctl bootout "gui/$(id -u)" "$T" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$T"
    echo "telegram poller scheduled: every 60s -> $T   (needs $LM/telegram.env with TELEGRAM_TOKEN=...)"
  fi
elif case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) true;; *) false;; esac; then
  # Windows (Git Bash): a tiny .cmd wrapper + a Task Scheduler job. StartWhenAvailable = if the
  # computer was off or asleep at the set time, it runs as soon as it's next on.
  BASH_WIN="$(cygpath -w "$(command -v bash)")"
  CMD="$LM/bin/nightly.cmd"
  printf '@echo off\r\n"%s" -l "%s" >> "%s\\task.log" 2>&1\r\n' \
    "$BASH_WIN" "$(cygpath -m "$LM/bin/nightly.sh")" "$(cygpath -w "$LM/logs")" > "$CMD"
  AT="$(printf '%02d:%02d' "$HOUR" "$MIN")"
  if powershell.exe -NoProfile -NonInteractive -Command "\$a = New-ScheduledTaskAction -Execute '$(cygpath -w "$CMD")'; \$t = New-ScheduledTaskTrigger -Daily -At '$AT'; \$s = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries; Register-ScheduledTask -TaskName 'LivingMemoryNightly' -Action \$a -Trigger \$t -Settings \$s -Force | Out-Null"; then
    echo "nightly job scheduled: every day at $AT -> Task Scheduler 'LivingMemoryNightly' ($CMD)"
  else
    echo "WARN could not create the Task Scheduler job. Open Task Scheduler -> Create Basic Task -> Daily $AT -> Start a program: $(cygpath -w "$CMD")"
  fi
  if [ "$TG" = "1" ]; then echo "telegram poller: not scheduled on Windows yet — run it by hand: python '$LM/bin/telegram-poller.py' --once"; fi
else
  echo "Not macOS — schedule it yourself (see README 'Windows / Linux'):"
  echo "  cron:  $MIN $HOUR * * * /bin/bash '$LM/bin/nightly.sh' >> '$LM/logs/cron.log' 2>&1"
  [ "$TG" = "1" ] && echo "  cron:  * * * * * /usr/bin/python3 '$LM/bin/telegram-poller.py' >> '$LM/logs/telegram-cron.log' 2>&1"
fi
