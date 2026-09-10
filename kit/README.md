# kit/ — the scripts

Installed into `<business-brain>/living-memory/bin/` by `install.sh`. Standard-library Python 3
and bash; no dependencies.

```
bash kit/install.sh <brain> --me "Name" [--ai "claude -p"] [--hour 2] [--minute 30] [--telegram]
bash <brain>/living-memory/bin/nightly.sh [YYYY-MM-DD]        # default: yesterday
FORCE=1 bash <brain>/living-memory/bin/nightly.sh 2026-09-09  # redo a day's AI steps
python3 <brain>/living-memory/bin/build-site.py [--public-only]
python3 <brain>/living-memory/bin/telegram-poller.py --once
```

`nightly.sh` order: collect → harvest → fold (only if `1-brain/virtual-me/` exists) → post →
site → canon. Each AI step is skipped if its output already exists (idempotent), and every
failure is logged and stepped past — `record.md` is always written first.

The AI is whatever `AI_CMD` says in `config.env`; the prompt goes in on stdin and the answer
comes out on stdout. `claude -p` by default; `codex exec --skip-git-repo-check -` also works.
