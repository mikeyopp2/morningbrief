#!/usr/bin/env python3
"""Fetch BAYT (bayt.ca) minyan times and save them to data/bayt_today.json.

Runs in GitHub Actions every morning, because bayt.ca refuses requests from
the Claude scheduled task. Only minyan/prayer times are stored (no shiurim,
no people's names) because this repo is public.
"""
import json
import re
import sys
import urllib.request
from datetime import datetime, timedelta
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Toronto")
OUT = "data/bayt_today.json"
URL = "https://www.bayt.ca/"
# Section headings on the bayt.ca home page -> keys in the JSON file.
SECTIONS = {"today's calendar": "today_times", "today’s calendar": "today_times", "friday night": "friday_night", "shabbos day": "shabbos_day"}
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-CA,en;q=0.9",
}

# Only prayer items are kept. Each label is rebuilt from these words only,
# so no names or other free text from the site can end up in the file.
PRAYER = ["Shacharis", "Mincha", "Maariv", "Kabbalas Shabbos", "Kabbalat Shabbat",
          "Candle Lighting", "Havdala", "Havdalah", "Selichos", "Minyan"]
QUALIFIERS = ["Bais Midrash", "Beis Medrash", "Young Adults and Families", "Young Adults", "Vasikin", "Neitz",
              "Teen", "Youth", "Main", "Early", "Late"]

DATE_RE = re.compile(r"\b(Sun|Mon|Tue|Wed|Thu|Fri|Sat)[a-z]*,?\s+([A-Z][a-z]+)\s+(\d{1,2}),?\s+(\d{4})")
TIME_RE = re.compile(r"\b(\d{1,2}:\d{2}\s*(?:am|pm|AM|PM)?)")


class Text(HTMLParser):
    BLOCK = {"p", "div", "li", "tr", "td", "th", "br", "h1", "h2", "h3", "h4",
             "h5", "h6", "section", "article", "ul", "ol", "table", "span", "strong", "b"}

    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        if tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip:
            self.skip -= 1
        if tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)

    def lines(self):
        raw = "".join(self.parts).replace("\xa0", " ")
        return [re.sub(r"\s+", " ", l).strip() for l in raw.split("\n") if l.strip()]


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode("utf-8", "replace")


# zmanim and other non-minyan items that happen to contain a prayer word
EXCLUDE = ["gedola", "ketana", "plag", "earliest", "latest", "zman", "shiur", "class"]


def clean_label(text):
    if any(x in text.lower() for x in EXCLUDE):
        return None
    found = [p for p in PRAYER if p.lower() in text.lower()]
    if not found:
        return None
    quals = [q for q in QUALIFIERS if q.lower() in text.lower()]
    quals = [q for q in quals if not any(q != o and q.lower() in o.lower() for o in quals)]
    found = ["Havdala" if f == "Havdalah" else "Kabbalas Shabbos" if f == "Kabbalat Shabbat" else f
             for f in found]
    found = list(dict.fromkeys(found))
    if len(found) > 1 and "Minyan" in found:
        found.remove("Minyan")
    label = "/".join(dict.fromkeys(found))
    if label == "Minyan":
        return f"{' '.join(quals)} Minyan" if quals else None
    return f"{label} ({', '.join(quals)})" if quals else label


def parse_sections(lines):
    """Split the home page text into its sections and keep prayer items only."""
    out, cur, pending, date_shown = {}, None, None, None
    for line in lines:
        key = SECTIONS.get(line.lower().strip(" :"))
        if key:
            cur, pending = key, None
            out.setdefault(cur, [])
            continue
        m = DATE_RE.search(line)
        if m and date_shown is None:
            try:
                date_shown = datetime.strptime(
                    f"{m.group(2)} {m.group(3)} {m.group(4)}", "%B %d %Y").date().isoformat()
            except ValueError:
                pass
            continue
        if cur is None:
            continue
        t = TIME_RE.search(line)
        text = TIME_RE.sub("", line).strip(" :-–·")
        if t and text:
            label = clean_label(text)
        elif t and pending:
            label = clean_label(pending)
        else:
            pending = line if not t else None
            continue
        pending = None
        if label:
            out[cur].append({"label": label, "time": t.group(1).replace(" ", "").lower()})
    return out, date_shown


def main():
    now = datetime.now(TZ)
    today = now.date()
    sat = today + timedelta(days=(5 - today.weekday()) % 7)
    result = {"fetched_at": now.isoformat(timespec="seconds"), "today": today.isoformat(),
              "shabbos_date": sat.isoformat(), "source": URL}
    try:
        status, html = fetch(URL)
        p = Text()
        p.feed(html)
        sections, shown = parse_sections(p.lines())
        result.update({"status": status, "today_date_shown": shown, **sections})
        result["ok"] = shown == today.isoformat() and bool(sections.get("today_times"))
    except Exception as e:  # record the failure; the brief reports it
        result.update({"ok": False, "error": f"{type(e).__name__}: {e}"[:200]})
    with open(OUT, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
