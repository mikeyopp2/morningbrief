#!/usr/bin/env python3
"""Print the earliest time for tallis and tefillin (misheyakir) in Thornhill.

Usage: python3 zmanim.py [YYYY-MM-DD]     (default: today in Toronto)

Misheyakir is the moment before sunrise when the sun is 12 degrees below the
horizon (Mikey's choice; other opinions use other angles). The time is rounded
UP to the next minute so the brief never shows a time that is too early.
Uses the NOAA solar equations, so it needs no internet access.
"""
import datetime, math, sys
from zoneinfo import ZoneInfo

LAT, LON = 43.81, -79.45  # Thornhill
TZ = ZoneInfo("America/Toronto")
DEGREES_BELOW = 12.0


def sun_altitude(t):
    """Geometric altitude of the sun's centre, in degrees, at aware datetime t."""
    c = (t.timestamp() / 86400 + 2440587.5 - 2451545) / 36525
    mean_long = (280.46646 + c * (36000.76983 + 0.0003032 * c)) % 360
    m = math.radians(357.52911 + c * (35999.05029 - 0.0001537 * c))
    centre = (math.sin(m) * (1.914602 - c * (0.004817 + 0.000014 * c))
              + math.sin(2 * m) * (0.019993 - 0.000101 * c)
              + math.sin(3 * m) * 0.000289)
    node = math.radians(125.04 - 1934.136 * c)
    lam = math.radians(mean_long + centre - 0.00569 - 0.00478 * math.sin(node))
    eps = math.radians(23.439291 - 0.0130042 * c + 0.00256 * math.cos(node))
    dec = math.asin(math.sin(eps) * math.sin(lam))
    ra = math.degrees(math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam)))
    sidereal = 280.46061837 + 360.98564736629 * c * 36525
    hour_angle = math.radians(sidereal + LON - ra)
    lat = math.radians(LAT)
    return math.degrees(math.asin(math.sin(lat) * math.sin(dec)
                                  + math.cos(lat) * math.cos(dec) * math.cos(hour_angle)))


def morning_time(date, degrees_below):
    """When the rising sun reaches degrees_below under the horizon, rounded up to the minute."""
    utc = datetime.timezone.utc
    noon = datetime.datetime(date.year, date.month, date.day, 17, 18, tzinfo=utc)  # solar noon, within ~20 min
    lo, hi = noon - datetime.timedelta(hours=11, minutes=30), noon
    while hi - lo > datetime.timedelta(seconds=1):
        mid = lo + (hi - lo) / 2
        if sun_altitude(mid) < -degrees_below:
            lo = mid
        else:
            hi = mid
    if hi.second or hi.microsecond:
        hi = hi.replace(second=0, microsecond=0) + datetime.timedelta(minutes=1)
    return hi.astimezone(TZ)


if __name__ == "__main__":
    day = (datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1
           else datetime.datetime.now(TZ).date())
    t = morning_time(day, DEGREES_BELOW)
    print(f"Earliest tallis and tefillin: {t:%-I:%M}{t:%p}".replace("AM", "am") + " (12°)")
