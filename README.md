# Hermes Agent: my personal setup

My setup for [Hermes Agent](https://github.com/NousResearch/hermes-agent) (Nous Research), a personal AI
agent that runs 24/7 on a small Ubuntu cloud server and talks to me on Telegram, using Claude Haiku.

This repo holds only the scripts and job definitions I wrote on top of Hermes. It contains no secrets,
no chat history and no personal notes (see [What's not in this repo](#whats-not-in-this-repo)).

## The idea: free scripts collect, the AI only summarizes

Every scheduled job starts with a small script (Python standard library or bash, no API keys) that
gathers the data. Hermes then hands that output to Claude Haiku at low reasoning effort to write a short
Telegram message. When there is nothing to say, the script tells Hermes to skip the AI completely
(`{"wakeAgent": false}`) or prints nothing, so the run is free and silent.

All the scheduled jobs together cost about **$0.15 a month** in API usage.

```
script (free) ──► stdout ──► Hermes cron ──► Claude Haiku (only if needed) ──► Telegram
```

## What's included

| Script | Job | What it does |
|---|---|---|
| `scripts/morning_data.py` | `morning-briefing`, 08:00 | Weather (Open-Meteo), open tasks, and news candidates from RSS feeds. Haiku picks 5 stories and writes the briefing with links. |
| `scripts/watch_check.py` | `watch-check`, 09:00 | Checks a watch list of pages and feeds. Feeds: new entries. Pages: a text diff of the cleaned HTML. Optional `only:` / `ignore:` keyword filters. The AI wakes only when something changed. |
| `scripts/evening_tasks.sh` | `evening-check`, 18:00 | Lists open tasks. No AI at all, and no message if the list is empty. |
| `scripts/weekly_data.py` | `weekly-review`, Saturday 20:00 | Tasks done this week and tasks still open with their age. Haiku writes a short review. |
| `scripts/hermes_backup.sh` | `nightly-backup`, 03:30 | A `tar.gz` of the Hermes settings and notes that **excludes secrets** (case-insensitive), with a safety check that deletes the backup if anything secret-looking slips in. Keeps 14, warns if it grows past 50 MB. Silent on success. |

The exact `hermes cron create` commands are in [cron-jobs.md](cron-jobs.md).

## Notes files

The task list and the watch list are plain Markdown files on the server, which I edit by chatting with
Hermes on Telegram (`add task: X`, `done: X`, `watch: URL (what)`, `unwatch: X`).
Examples: [examples/tasks.example.md](examples/tasks.example.md) and
[examples/watch.example.md](examples/watch.example.md).

## Setup

1. Install Hermes Agent and connect Telegram, following the [official docs](https://hermes-agent.nousresearch.com/docs).
2. Copy `scripts/*` to `~/.hermes/scripts/` on the server.
3. Edit `PLACES` and `FEEDS` in `morning_data.py`.
4. Create `~/notes/tasks.md` and `~/notes/watch.md` (see `examples/`) with `chmod 600`.
5. Create the jobs with the commands in [cron-jobs.md](cron-jobs.md).

## Other parts of the setup

- **Google Calendar, Gmail and Drive** through the bundled Google Workspace skill, with rules saved in
  Hermes memory: create calendar events directly but ask before deleting, never send an email without
  showing me To, Subject and text and getting a "yes", Drive is read-only.
- **Server security:** firewall, SSH keys only, automatic updates, and sudo that needs a password.
- **Backups:** the nightly job above, plus a weekly copy to my PC. The restore was tested.

## What's not in this repo

- `.env` (API key, bot token), Google OAuth files: they stay on the server only.
- `state.db` (chat history), `memories/` (MEMORY.md, USER.md), and my real task and watch lists.
- The server address and my location.

## License

[MIT](LICENSE). Hermes Agent itself is a separate project by Nous Research with its own license.
