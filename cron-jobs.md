# Cron jobs

The exact commands used to create the scheduled jobs. Run them on the server, after copying the
scripts into `~/.hermes/scripts/`. Change `--timezone` to yours.

The default model for jobs is set once in `~/.hermes/config.yaml`:

```yaml
cron:
  model: claude-haiku-5-5
  catch_up_missed: true
```

## Morning briefing (08:00 daily)

```bash
hermes cron create "0 8 * * *" 'Write my morning briefing using ONLY the script data provided. Do not use any tools and do not search the web. Plain Telegram text, about 200 words max, no intro or sign-off.
Line 1: Good morning + the date.
WEATHER: one short line per place (temperatures, rain chance, snow if any).
TASKS: open tasks as a short list, or "No open tasks".
NEWS: for each NEWS section, pick the requested number of most important stories. One line each: short headline - one sentence on why it matters - link. Never repeat a story across sections. Skip a section if it has no story.' \
  --name morning-briefing \
  --script morning_data.py \
  --deliver telegram \
  --reasoning-effort low \
  --timezone Asia/Jerusalem \
  --grace-minutes 120 \
  --no-wrap-response
```

## Watch list (09:00 daily, AI runs only when something changed)

```bash
hermes cron create "0 9 * * *" 'The script data lists watched pages or feeds that changed since the last check. Do not use any tools. For each item: first line = page name and link; then 1-3 short lines on what changed that matters for its "What to look for" (for a release: version and the 3 most important changes; for prices: model, old price -> new price). Ignore cosmetic or wording-only changes. If nothing meaningful changed in any item, reply exactly: Watch list: no meaningful changes today. Max 150 words.' \
  --name watch-check \
  --script watch_check.py \
  --deliver telegram \
  --reasoning-effort low \
  --timezone Asia/Jerusalem \
  --grace-minutes 360 \
  --no-wrap-response
```

## Evening task check (18:00 daily, no AI)

```bash
hermes cron create "0 18 * * *" \
  --no-agent \
  --script evening_tasks.sh \
  --deliver telegram \
  --name evening-check \
  --timezone Asia/Jerusalem \
  --grace-minutes 120 \
  --no-wrap-response
```

## Weekly review (Saturday 20:00)

```bash
hermes cron create "0 20 * * 6" 'Write my weekly review using ONLY the script data provided. Do not use any tools. Plain Telegram text, max 150 words, friendly but brief, no sign-off.
DONE: how many tasks I finished + short list (or "nothing logged this week").
STILL OPEN: short list; flag anything open 14+ days.
NEXT WEEK: suggest 1-3 priorities from the open tasks.
If a task looks stale, ask in one line whether I want to drop it.' \
  --name weekly-review \
  --script weekly_data.py \
  --deliver telegram \
  --reasoning-effort low \
  --timezone Asia/Jerusalem \
  --grace-minutes 180 \
  --no-wrap-response
```

## Nightly backup (03:30 daily, no AI, silent on success)

```bash
hermes cron create "30 3 * * *" --no-agent --script hermes_backup.sh --deliver telegram --name nightly-backup --timezone Asia/Jerusalem --grace-minutes 720 --no-wrap-response
```

## Managing jobs

```bash
hermes cron list
hermes cron run <name>              # run now (note: a manual run wakes the AI)
hermes cron pause <name>
hermes cron resume <name>
hermes cron edit <name> --schedule "0 9,21 * * *"
```
