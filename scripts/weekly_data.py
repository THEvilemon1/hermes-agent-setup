#!/usr/bin/env python3
"""Weekly review data: tasks done in the last 7 days + open tasks with their age.
Nothing at all to report -> {"wakeAgent": false} (no AI run, $0)."""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

TASKS = Path.home() / "notes" / "tasks.md"
today = date.today()
week_start = today - timedelta(days=6)


def parse(s):
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


done, still_open = [], []
lines = TASKS.read_text(encoding="utf-8").splitlines() if TASKS.exists() else []
for raw in lines:
    l = raw.strip()
    dates = {k: parse(v) for k, v in re.findall(r"\((added|done) (\d{4}-\d{2}-\d{2})\)", l)}
    text = re.sub(r"^- \[[ xX]\]\s*", "", l)
    if re.match(r"- \[[xX]\]", l):
        if dates.get("done") and dates["done"] >= week_start:
            done.append(text)
    elif l.startswith("- [ ]"):
        added = dates.get("added")
        still_open.append(f"{text} -- open {(today - added).days} days" if added else text)

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if not done and not still_open:
    print('{"wakeAgent": false}')
else:
    print(f"WEEK: {week_start:%a %d %b} to {today:%a %d %b %Y}")
    print(f"DONE THIS WEEK ({len(done)}):")
    print("\n".join(f"- {t}" for t in done) or "- none")
    print(f"STILL OPEN ({len(still_open)}):")
    print("\n".join(f"- {t}" for t in still_open) or "- none")
