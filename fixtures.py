#!/usr/bin/env python3
"""World Cup 2026 fixtures. Times are US Eastern (America/New_York); the
driver converts to local time. Knockout matchups fill in as results land.

Each row: (ISO datetime in ET, team A, team B, group/stage).
"""

from datetime import datetime
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")

# (et_date_time, teamA, teamB, label)
_RAW = [
    ("2026-06-13 12:00", "Qatar", "Switzerland", "B"),
    ("2026-06-13 18:00", "Brazil", "Morocco", "C"),
    ("2026-06-13 21:00", "Haiti", "Scotland", "C"),
    ("2026-06-13 22:00", "Australia", "Turkiye", "D"),

    ("2026-06-14 12:00", "Germany", "Curacao", "E"),
    ("2026-06-14 15:00", "Netherlands", "Japan", "F"),
    ("2026-06-14 19:00", "Ivory Coast", "Ecuador", "E"),
    ("2026-06-14 22:00", "Sweden", "Tunisia", "F"),

    ("2026-06-15 12:00", "Belgium", "Egypt", "G"),
    ("2026-06-15 12:00", "Spain", "Cape Verde", "H"),
    ("2026-06-15 18:00", "Saudi Arabia", "Uruguay", "H"),
    ("2026-06-15 19:00", "Iran", "New Zealand", "G"),

    ("2026-06-16 15:00", "France", "Senegal", "I"),
    ("2026-06-16 18:00", "Iraq", "Norway", "I"),
    ("2026-06-16 21:00", "Argentina", "Algeria", "J"),
    ("2026-06-16 23:59", "Austria", "Jordan", "J"),

    ("2026-06-17 12:00", "Portugal", "DR Congo", "K"),
    ("2026-06-17 15:00", "England", "Croatia", "L"),
    ("2026-06-17 19:00", "Ghana", "Panama", "L"),
    ("2026-06-17 22:00", "Uzbekistan", "Colombia", "K"),

    ("2026-06-18 12:00", "Czechia", "South Africa", "A"),
    ("2026-06-18 15:00", "Switzerland", "Bosnia", "B"),
    ("2026-06-18 17:00", "Canada", "Qatar", "B"),
    ("2026-06-18 20:00", "Mexico", "South Korea", "A"),

    ("2026-06-19 12:00", "USA", "Australia", "D"),
    ("2026-06-19 18:00", "Scotland", "Morocco", "C"),
    ("2026-06-19 20:30", "Brazil", "Haiti", "C"),
    ("2026-06-19 23:59", "Turkiye", "Paraguay", "D"),

    ("2026-06-20 12:00", "Netherlands", "Sweden", "F"),
    ("2026-06-20 16:00", "Germany", "Ivory Coast", "E"),
    ("2026-06-20 22:00", "Ecuador", "Curacao", "E"),
    ("2026-06-20 23:59", "Tunisia", "Japan", "F"),

    ("2026-06-21 12:00", "Spain", "Saudi Arabia", "H"),
    ("2026-06-21 15:00", "Belgium", "Iran", "G"),
    ("2026-06-21 18:00", "Uruguay", "Cape Verde", "H"),
    ("2026-06-21 19:00", "New Zealand", "Egypt", "G"),

    ("2026-06-22 12:00", "Argentina", "Austria", "J"),
    ("2026-06-22 17:00", "France", "Iraq", "I"),
    ("2026-06-22 20:00", "Norway", "Senegal", "I"),
    ("2026-06-22 23:00", "Jordan", "Algeria", "J"),

    ("2026-06-23 12:00", "Portugal", "Uzbekistan", "K"),
    ("2026-06-23 16:00", "England", "Ghana", "L"),
    ("2026-06-23 19:00", "Panama", "Croatia", "L"),
    ("2026-06-23 22:00", "Colombia", "DR Congo", "K"),

    ("2026-06-24 15:00", "Switzerland", "Canada", "B"),
    ("2026-06-24 15:00", "Bosnia", "Qatar", "B"),
    ("2026-06-24 18:00", "Scotland", "Brazil", "C"),
    ("2026-06-24 18:00", "Morocco", "Haiti", "C"),
    ("2026-06-24 22:00", "Czechia", "Mexico", "A"),

    ("2026-06-25 00:00", "South Africa", "South Korea", "A"),
    ("2026-06-25 16:00", "Ecuador", "Germany", "E"),
    ("2026-06-25 16:00", "Curacao", "Ivory Coast", "E"),
    ("2026-06-25 21:00", "Japan", "Sweden", "F"),
    ("2026-06-25 21:00", "Tunisia", "Netherlands", "F"),

    ("2026-06-26 02:00", "Turkiye", "USA", "D"),
    ("2026-06-26 02:00", "Paraguay", "Australia", "D"),
    ("2026-06-26 15:00", "Norway", "France", "I"),
    ("2026-06-26 15:00", "Senegal", "Iraq", "I"),
    ("2026-06-26 19:00", "Egypt", "Iran", "G"),
    ("2026-06-26 23:00", "New Zealand", "Belgium", "G"),

    ("2026-06-27 01:00", "Cape Verde", "Saudi Arabia", "H"),
    ("2026-06-27 01:00", "Uruguay", "Spain", "H"),
    ("2026-06-27 17:00", "Panama", "England", "L"),
    ("2026-06-27 17:00", "Croatia", "Ghana", "L"),
    ("2026-06-27 19:30", "Colombia", "Portugal", "K"),
    ("2026-06-27 19:30", "DR Congo", "Uzbekistan", "K"),
    ("2026-06-28 02:00", "Algeria", "Austria", "J"),
    ("2026-06-28 02:00", "Jordan", "Argentina", "J"),
]


class Match:
    def __init__(self, kickoff, a, b, label):
        self.kickoff = kickoff      # tz-aware datetime (ET)
        self.a = a
        self.b = b
        self.label = label

    def __repr__(self):
        return f"{self.kickoff:%b %d %H:%M ET} {self.a} v {self.b} ({self.label})"


def all_matches():
    out = []
    for iso, a, b, label in _RAW:
        ko = datetime.strptime(iso, "%Y-%m-%d %H:%M").replace(tzinfo=ET)
        out.append(Match(ko, a, b, label))
    return sorted(out, key=lambda m: m.kickoff)


if __name__ == "__main__":
    for m in all_matches():
        print(m)
