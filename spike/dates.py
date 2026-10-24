"""Dates written in words: find them in text, read them from a question, and say them.

Used by the fact tools (the dates in your question), the source ranking (how old
a page is) and the two-source check (is this date in that result?).
Only dates with the month in words are read: "17/09/1950" could be September or
the 9th of a 17th month, so numeric dates are left alone, except 1950-09-17.
"""

import re
from datetime import date, timedelta

_MONTH_NAMES = (
    ("january", "jan"), ("february", "feb"), ("march", "mar"), ("april", "apr"), ("may",),
    ("june", "jun"), ("july", "jul"), ("august", "aug"), ("september", "sept", "sep"),
    ("october", "oct"), ("november", "nov"), ("december", "dec"),
)
MONTHS = {name: number for number, names in enumerate(_MONTH_NAMES, start=1) for name in names}
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")

_MONTH = r"(" + "|".join(sorted(MONTHS, key=len, reverse=True)) + r")\.?"
_DAY = r"(\d{1,2})(?:st|nd|rd|th)?"
_YEAR = r"(\d{4})"
_WEEKDAY = r"(?:(?:" + "|".join(WEEKDAYS) + r"),?\s+)?"

# Each pattern with the order its groups come in: d = day, m = month, y = year.
_FULL = (
    (re.compile(rf"\b{_DAY}\s+(?:of\s+)?{_MONTH},?\s+{_YEAR}\b", re.I), "dmy"),
    (re.compile(rf"\b{_MONTH}\s+{_DAY},?\s+{_YEAR}\b", re.I), "mdy"),
    (re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b"), "ymd"),
)
_NO_YEAR = (
    (re.compile(rf"\b{_DAY}\s+(?:of\s+)?{_MONTH}(?!\w)", re.I), "dm"),
    (re.compile(rf"\b{_MONTH}\s+{_DAY}(?!\w)", re.I), "md"),
)
_MONTH_YEAR = re.compile(rf"\b{_MONTH}\s+(?:of\s+)?{_YEAR}\b", re.I)

# Days that fall on the same date every year. Diwali, Easter and the like move, so they are looked up.
NAMED_DAYS = {
    "christmas": (12, 25), "christmas day": (12, 25), "christmas eve": (12, 24),
    "new year": (1, 1), "new year's day": (1, 1), "new years day": (1, 1),
    "new year's eve": (12, 31), "new years eve": (12, 31),
    "valentine's day": (2, 14), "valentines day": (2, 14), "halloween": (10, 31),
}


def _make(groups: tuple, order: str) -> date | None:
    parts = dict(zip(order, groups))
    month = parts["m"] if parts["m"].isdigit() else str(MONTHS[parts["m"].lower().rstrip(".")])
    try:
        return date(int(parts["y"]), int(month), int(parts["d"]))
    except ValueError:  # 31 February and the like
        return None


def find_all(text: str) -> list[tuple[date, int, int]]:
    """Every full date in the text, with where it starts and ends, in order."""
    found, taken = [], []
    for pattern, order in _FULL:
        for match in pattern.finditer(text):
            if any(start < match.end() and match.start() < end for start, end in taken):
                continue
            when = _make(match.groups(), order)
            if when:
                found.append((when, match.start(), match.end()))
                taken.append((match.start(), match.end()))
    return sorted(found, key=lambda item: item[1])


def find_dates(text: str) -> list[date]:
    return [when for when, _, _ in find_all(text)]


def find_month_years(text: str) -> list[tuple[int, int, int, int]]:
    """Every "October 2024": (year, month, start, end)."""
    return [
        (int(match.group(2)), MONTHS[match.group(1).lower().rstrip(".")], match.start(), match.end())
        for match in _MONTH_YEAR.finditer(text)
    ]


def parse(text: str, today: date, future: bool = False) -> date | None:
    """Read the one date a phrase means: "25 December 2026", "Christmas", "tomorrow", "3 March".

    Without a year, this year is meant; with future=True, the next one from today.
    Returns None when the phrase is not a date on its own.
    """
    phrase = re.sub(r"^(?:on|the)\s+", "", " ".join(text.lower().split())).strip(" ?.!,")
    phrase = re.sub(rf"^{_WEEKDAY}", "", phrase)
    if phrase == "today":
        return today
    if phrase == "tomorrow":
        return today + timedelta(days=1)
    if phrase == "yesterday":
        return today - timedelta(days=1)
    for pattern, order in _FULL:
        match = pattern.fullmatch(phrase)
        if match:
            return _make(match.groups(), order)
    month_day = NAMED_DAYS.get(phrase.removeprefix("this "))
    if month_day is None:
        for pattern, order in _NO_YEAR:
            match = pattern.fullmatch(phrase)
            if match:
                parts = dict(zip(order, match.groups()))
                month_day = (MONTHS[parts["m"].lower().rstrip(".")], int(parts["d"]))
                break
    if month_day is None:
        return None
    try:
        when = date(today.year, *month_day)
        if future and when < today:
            when = date(today.year + 1, *month_day)
    except ValueError:
        return None
    return when


def say(when: date) -> str:
    """17 September 1950: the way the spike speaks a date."""
    return f"{when.day} {when:%B} {when.year}"
