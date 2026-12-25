#!/usr/bin/env python3
"""Builds <year>.ics: astronomical dawn (sun 18 degrees below the horizon) for every day.

  dawn.py build LAT LON     write the calendar for a place
  dawn.py event             rebuild from the location sent by the iPhone shortcut
                            (run by .github/workflows/update.yml)

Python standard library only. Coordinates are rounded to 0.1 degree and are never
written to the calendar, the commit message or this repository.
"""
import datetime as dt
import json
import math
import os
import re
import sys
from pathlib import Path

YEAR = 2027
REPO = Path(__file__).resolve().parent
OUT = REPO / f"{YEAR}.ics"
UTC = dt.timezone.utc


def dawn(day, lat, lon, depression=18.0):
    """UTC time in the morning of local date `day`, or None if it never gets that dark."""
    noon = dt.datetime(day.year, day.month, day.day, 12, tzinfo=UTC) - dt.timedelta(hours=lon / 15)
    t = noon - dt.timedelta(hours=6)
    for _ in range(8):
        n = (t - dt.datetime(2000, 1, 1, 12, tzinfo=UTC)).total_seconds() / 86400
        c = n / 36525
        g = math.radians((357.52911 + 35999.05029 * c) % 360)
        L = (280.46646 + 36000.76983 * c + 0.0003032 * c * c) % 360
        lam = math.radians(L + (1.914602 - 0.004817 * c) * math.sin(g)
                           + 0.019993 * math.sin(2 * g) + 0.000289 * math.sin(3 * g) - 0.00569)
        eps = math.radians(23.439291 - 0.0130042 * c)
        dec = math.asin(math.sin(eps) * math.sin(lam))
        ra = math.degrees(math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam)))
        eot = (L - 0.0057183 - ra + 180) % 360 - 180  # degrees
        p = math.radians(lat)
        x = (math.sin(math.radians(-depression)) - math.sin(p) * math.sin(dec)) / (math.cos(p) * math.cos(dec))
        if not -1 <= x <= 1:
            return None
        new = noon - dt.timedelta(minutes=4 * (eot + math.degrees(math.acos(x))))
        if abs((new - t).total_seconds()) < 0.5:
            return new
        t = new
    return t


def build(lat, lon):
    lat, lon = round(lat, 1), round(lon, 1)
    now = dt.datetime.now(UTC)
    seq = int(now.timestamp()) // 60
    f = "%Y%m%dT%H%M%SZ"
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Astronomical Dawn//EN",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH", f"X-WR-CALNAME:Astronomical Dawn {YEAR}",
             "REFRESH-INTERVAL;VALUE=DURATION:PT1H", "X-PUBLISHED-TTL:PT1H"]
    day, count = dt.date(YEAR, 1, 1), 0
    while day.year == YEAR:
        t = dawn(day, lat, lon)
        if t:
            t = (t + dt.timedelta(seconds=30)).replace(second=0, microsecond=0)
            lines += ["BEGIN:VEVENT", f"UID:astronomical-dawn-{day:%Y%m%d}@bhatiatarush",
                      f"DTSTAMP:{now.strftime(f)}", f"SEQUENCE:{seq}",
                      f"DTSTART:{t.strftime(f)}", f"DTEND:{(t + dt.timedelta(minutes=5)).strftime(f)}",
                      "SUMMARY:Astronomical Dawn", "TRANSP:TRANSPARENT",
                      "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Astronomical Dawn",
                      "TRIGGER:PT0S", "END:VALARM", "END:VEVENT"]
            count += 1
        day += dt.timedelta(days=1)
    lines.append("END:VCALENDAR")
    OUT.write_bytes(("\r\n".join(lines) + "\r\n").encode())
    return count


def times():
    return re.findall(rb"^DTSTART:.*$", OUT.read_bytes(), re.M) if OUT.exists() else []


def from_event():
    """Rebuild from the location the iPhone sent. This log is public: never print the location."""
    try:
        inputs = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())["inputs"]
        lat, lon = (float(str(inputs[k]).strip().replace(",", ".")) for k in ("latitude", "longitude"))
        ok = -90 <= lat <= 90 and -180 <= lon <= 180
    except (KeyError, TypeError, ValueError):
        ok = False
    if not ok:
        sys.exit("The latitude or longitude sent was missing or not a valid number.")
    before, old = times(), OUT.read_bytes() if OUT.exists() else b""
    count = build(lat, lon)
    if before and times() == before:
        OUT.write_bytes(old)
        print("Same location, nothing to update")
    else:
        print(count, "days updated")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "build":
        print(build(float(sys.argv[2]), float(sys.argv[3])), "days written to", OUT.name)
    elif sys.argv[1:] == ["event"]:
        from_event()
    else:
        sys.exit(__doc__)
