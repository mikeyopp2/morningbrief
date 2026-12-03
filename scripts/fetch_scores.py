#!/usr/bin/env python3
"""Fetch last night's final scores (NHL, NBA, NFL, MLB) from ESPN's public
scoreboard JSON and save them to data/scores.json for the morning brief.

"Last night" = yesterday in Toronto; on Sunday it covers Friday and Saturday
(there is no Saturday brief). Only finished games are kept.
"""
import json
import sys
import urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Toronto")
OUT = "data/scores.json"
LEAGUES = {
    "NHL": "hockey/nhl",
    "NBA": "basketball/nba",
    "NFL": "football/nfl",
    "MLB": "baseball/mlb",
}
URL = "https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={ymd}"
HEADERS = {"User-Agent": "Mozilla/5.0 (morningbrief scores)", "Accept": "application/json"}
TORONTO = {"TOR"}  # Leafs, Raptors, Blue Jays all use TOR on ESPN


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def suffix(detail):
    """'Final/OT' -> 'OT', 'Final/SO' -> 'SO', 'Final/10' -> 'F/10', 'Final' -> ''."""
    d = (detail or "").strip()
    if "/" not in d:
        return ""
    tail = d.split("/", 1)[1].strip()
    if tail.upper() in ("OT", "SO") or tail.upper().endswith("OT"):
        return tail.upper()
    return f"F/{tail}" if tail.isdigit() else tail


def games_for(path, day):
    data = fetch(URL.format(path=path, ymd=day.strftime("%Y%m%d")))
    out = []
    for ev in data.get("events", []):
        comp = (ev.get("competitions") or [{}])[0]
        status = comp.get("status") or ev.get("status") or {}
        if not status.get("type", {}).get("completed"):
            continue
        teams = comp.get("competitors", [])
        if len(teams) != 2:
            continue
        try:
            teams = sorted(teams, key=lambda c: (not c.get("winner", False), -int(c.get("score", 0))))
        except ValueError:
            continue
        w, l = teams
        g = {
            "winner": w["team"]["abbreviation"], "winner_score": int(w["score"]),
            "loser": l["team"]["abbreviation"], "loser_score": int(l["score"]),
            "suffix": suffix(status.get("type", {}).get("shortDetail")),
            "date": day.isoformat(),
        }
        g["toronto"] = bool({g["winner"], g["loser"]} & TORONTO)
        g["line"] = (f'{g["winner"]} {g["winner_score"]}, {g["loser"]} {g["loser_score"]}'
                     + (f' ({g["suffix"]})' if g["suffix"] else ""))
        out.append(g)
    # Toronto games first, as the brief wants
    return sorted(out, key=lambda g: not g["toronto"])


def main():
    now = datetime.now(TZ)
    today = now.date()
    days = [today - timedelta(days=2), today - timedelta(days=1)] if today.weekday() == 6 \
        else [today - timedelta(days=1)]
    result = {"fetched_at": now.isoformat(timespec="seconds"), "today": today.isoformat(),
              "dates": [d.isoformat() for d in days], "leagues": {}, "errors": {}}
    for name, path in LEAGUES.items():
        games, errs = [], []
        for d in days:
            try:
                games += games_for(path, d)
            except Exception as e:  # recorded so the brief can say "<League> scores unavailable"
                errs.append(f"{d}: {type(e).__name__}: {e}"[:200])
        result["leagues"][name] = games
        if errs:
            result["errors"][name] = errs
    result["ok"] = not result["errors"]
    with open(OUT, "w") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
