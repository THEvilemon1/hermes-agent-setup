#!/usr/bin/env python3
"""Morning briefing data: weather, open tasks, news candidates. Stdlib only, no secrets."""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

UA = "Mozilla/5.0 (compatible; briefing/1.0)"
TASKS = Path.home() / "notes" / "tasks.md"

# name, latitude, longitude, timezone, show until (None = always)
# Edit these: your home city, plus optional places that show only until a date (e.g. a trip).
PLACES = [
    ("Home (example: London)", 51.507, -0.128, "Europe/London", None),
    ("Trip (example: Zermatt)", 46.020, 7.749, "Europe/Zurich", date(2027, 1, 5)),
]

# section, feed URL, stories wanted, keyword filter (None = any)
FEEDS = [
    ("World & geopolitics (BBC)", "https://feeds.bbci.co.uk/news/world/rss.xml", 1, None),
    ("Israel (BBC)", "https://feeds.bbci.co.uk/news/world/middle_east/rss.xml", 1,
     r"israel|gaza|west bank|jerusalem|hezbollah|netanyahu|idf"),
    ("AI & technology (TechCrunch)", "https://techcrunch.com/category/artificial-intelligence/feed/", 2, None),
    ("Cybersecurity (Wired)", "https://www.wired.com/feed/category/security/latest/rss", 1, None),
]
CANDIDATES = 5

WMO = {0: "clear", 1: "mostly clear", 2: "partly cloudy", 3: "overcast",
       45: "fog", 48: "freezing fog", 51: "light drizzle", 53: "drizzle",
       55: "heavy drizzle", 56: "freezing drizzle", 57: "freezing drizzle",
       61: "light rain", 63: "rain", 65: "heavy rain", 66: "freezing rain",
       67: "freezing rain", 71: "light snow", 73: "snow", 75: "heavy snow",
       77: "snow grains", 80: "light showers", 81: "showers",
       82: "violent showers", 85: "snow showers", 86: "heavy snow showers",
       95: "thunderstorm", 96: "thunderstorm with hail", 99: "thunderstorm with hail"}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def weather(name, lat, lon, tz):
    url = ("https://api.open-meteo.com/v1/forecast"
           f"?latitude={lat}&longitude={lon}&timezone={tz}&forecast_days=1"
           "&daily=weather_code,temperature_2m_max,temperature_2m_min,"
           "precipitation_probability_max,precipitation_sum,snowfall_sum,"
           "wind_speed_10m_max")
    try:
        d = json.loads(fetch(url))["daily"]
        code = d["weather_code"][0]
        line = (f"{name}: {WMO.get(code, f'code {code}')}, "
                f"{d['temperature_2m_min'][0]:.0f} to {d['temperature_2m_max'][0]:.0f} C, "
                f"rain chance {d['precipitation_probability_max'][0]}%, "
                f"precipitation {d['precipitation_sum'][0]} mm, "
                f"wind up to {d['wind_speed_10m_max'][0]:.0f} km/h")
        if d["snowfall_sum"][0]:
            line += f", snowfall {d['snowfall_sum'][0]} cm"
        return line
    except Exception as e:
        return f"{name}: weather unavailable ({type(e).__name__})"


def clean(text, limit):
    text = re.sub(r"<[^>]+>", "", text or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "..."


def news(section, url, wanted, pattern):
    print(f"NEWS: {section} -- pick {wanted}")
    try:
        root = ET.fromstring(fetch(url))
        shown = 0
        for item in root.iter("item"):
            title = clean(item.findtext("title"), 150)
            desc = clean(item.findtext("description"), 160)
            link = (item.findtext("link") or "").strip().split("?")[0]
            if pattern and not re.search(pattern, f"{title} {desc}", re.I):
                continue
            print(f"- {title} | {desc} | {link}")
            shown += 1
            if shown >= CANDIDATES:
                break
        if shown == 0:
            print("- (no matching story today)")
    except Exception as e:
        print(f"- (feed unavailable: {type(e).__name__})")


today = date.today()
print(f"DATE: {today:%A %d %B %Y}")
print("WEATHER TODAY")
for name, lat, lon, tz, until in PLACES:
    if until is None or today <= until:
        print("- " + weather(name, lat, lon, tz))

print("OPEN TASKS")
try:
    lines = TASKS.read_text(encoding="utf-8").splitlines()
    open_tasks = [l.strip() for l in lines if l.strip().startswith("- [ ]")]
except FileNotFoundError:
    open_tasks = []
print("\n".join(open_tasks) if open_tasks else "- none")

for section, url, wanted, pattern in FEEDS:
    news(section, url, wanted, pattern)
