#!/usr/bin/env python3
"""Daily watch-list check. Wakes the AI ONLY when a watched page or feed changed.

List:  ~/notes/watch.md   one per line:  - URL | what to look for | only: a, b | ignore: c, d
       (only/ignore are optional, case-insensitive; they filter feed titles or page lines)
State: ~/.hermes/watch-state/   (first check of a new URL saves a baseline silently)
No change -> prints {"wakeAgent": false}  (Hermes skips the AI run = $0)
"""
import difflib
import hashlib
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

LIST = Path.home() / "notes" / "watch.md"
STATE = Path.home() / ".hermes" / "watch-state"
UA = "Mozilla/5.0 (compatible; watch/1.0)"
MAX_BYTES = 3_000_000
MAX_DIFF_CHARS = 6000
FAIL_ALERT_DAYS = 3
ATOM = "{http://www.w3.org/2005/Atom}"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read(MAX_BYTES)


def strip_html(s):
    s = re.sub(r"(?is)<(script|style|noscript|svg|nav|header|footer|aside)\b[^>]*>.*?</\1>", " ", s)
    s = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d|/td|/th)\b[^>]*>", "\n", s)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    lines = (re.sub(r"\s+", " ", l).strip() for l in s.splitlines())
    return [l for l in lines if l]


def feed_entries(raw):
    root = ET.fromstring(raw)
    out = []
    for e in root.iter(f"{ATOM}entry"):
        link = e.find(f"{ATOM}link")
        out.append((e.findtext(f"{ATOM}title") or "",
                    link.get("href", "") if link is not None else "",
                    e.findtext(f"{ATOM}content") or e.findtext(f"{ATOM}summary") or ""))
    for i in root.iter("item"):
        out.append((i.findtext("title") or "", i.findtext("link") or "", i.findtext("description") or ""))
    return [(t.strip(), l.strip(), c) for t, l, c in out]


def parse_list():
    items = []
    if not LIST.exists():
        return items
    for line in LIST.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("- http"):
            continue
        parts = [p.strip() for p in line[2:].split(" | ")]
        url, note, flt = parts[0], "", {"only": [], "ignore": []}
        for p in parts[1:]:
            key = p.split(":", 1)[0].strip().lower()
            if key in flt and ":" in p:
                flt[key] = [w.strip().lower() for w in p.split(":", 1)[1].split(",") if w.strip()]
            elif p:
                note = p
        items.append((url, note, flt))
    return items


def keep(text, flt):
    t = text.lower()
    if flt["only"] and not any(w in t for w in flt["only"]):
        return False
    return not any(w in t for w in flt["ignore"])


sys.stdout.reconfigure(encoding="utf-8", errors="replace")
report, writes = [], []
STATE.mkdir(parents=True, exist_ok=True)
for url, note, flt in parse_list():
    sf = STATE / (hashlib.sha256(url.encode()).hexdigest()[:16] + ".json")
    old = json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else None
    try:
        raw = fetch(url)
    except Exception as e:
        fails = (old or {}).get("fails", 0) + 1
        writes.append((sf, dict(old or {"url": url}, fails=fails)))
        if fails == FAIL_ALERT_DAYS:
            report.append(f"== {url}\nCould not be checked for {fails} days in a row ({type(e).__name__}).")
        continue

    change = ""
    if b"<rss" in raw[:3000].lower() or b"<feed" in raw[:3000].lower():
        entries = [e for e in feed_entries(raw) if keep(e[0], flt)]
        lines = [f"{t} :: {l}" for t, l, _ in entries]
        if old is not None and "lines" in old:
            new = [e for e in entries if f"{e[0]} :: {e[1]}" not in old["lines"]]
            if new:
                change = "New entries:\n" + "\n\n".join(
                    f"- {t}\n  {l}\n  {' '.join(strip_html(c))[:1500]}" for t, l, c in new[:5])
    else:
        lines = [l for l in strip_html(raw.decode("utf-8", errors="replace")) if keep(l, flt)]
        if old is not None and "lines" in old and lines != old["lines"]:
            diff = list(difflib.unified_diff(old["lines"], lines, lineterm="", n=3))[2:]
            change = "Text diff (- removed, + added):\n" + "\n".join(diff)[:MAX_DIFF_CHARS]

    writes.append((sf, {"url": url, "lines": lines, "fails": 0}))
    if change:
        report.append(f"== {url}\nWhat to look for: {note or 'any meaningful change'}\n{change}")

if report:
    print("WATCH LIST CHANGES\n\n" + "\n\n".join(report))
else:
    print('{"wakeAgent": false}')
sys.stdout.flush()
# Save new state only after the output was printed, so a crash never loses a change.
for sf, data in writes:
    sf.write_text(json.dumps(data), encoding="utf-8")
