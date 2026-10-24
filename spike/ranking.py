"""T3 step 2 — Source ranking: put the most trustworthy search results first.

  official sites (.gov, .gov.in, .edu ...)   +3
  Wikipedia, Britannica, major news          +2
  every other site                            0
  forums, question sites, content farms      -3

For current questions, a page dated in the last 12 months gets +2 and an older
one -2; an undated page is left alone. Results with the same score keep the
search engine's order. The site lists are in spike/settings.py.
"""

import re
from datetime import date, timedelta
from urllib.parse import urlparse

from spike import dates, settings

SCORES = {"official": 3, "reference": 2, "news": 2, "other": 0, "low": -3}
RECENT_BONUS = 2
OLD_PENALTY = 2

_URL_DATE = re.compile(r"/((?:19|20)\d{2})[/-](0?[1-9]|1[0-2])(?:[/-](0?[1-9]|[12]\d|3[01]))?(?=[/-]|$)")
_AGO = re.compile(r"\b(\d+)\s+(minute|hour|day|week|month|year)s?\s+ago\b", re.I)
_AGO_DAYS = {"minute": 0, "hour": 0, "day": 1, "week": 7, "month": 30, "year": 365}


def _matches(host: str, sites: tuple[str, ...]) -> bool:
    return any(host == site or host.endswith("." + site) for site in sites)


def tier(url: str) -> str:
    """"official", "reference", "news", "other" or "low"."""
    parts = urlparse(url)
    host = (parts.hostname or "").lower().removeprefix("www.")
    path = parts.path.lower()
    if (
        _matches(host, settings.LOW_QUALITY_SITES)
        or host.startswith(settings.LOW_QUALITY_HOST_STARTS)
        or any(marker in path for marker in settings.LOW_QUALITY_PATHS)
    ):
        return "low"
    if _matches(host, settings.OFFICIAL_SITES):
        return "official"
    if _matches(host, settings.REFERENCE_SITES):
        return "reference"
    if _matches(host, settings.NEWS_SITES):
        return "news"
    return "other"


def page_date(result: dict, today: date) -> date | None:
    """When the page was written, if it says: a date in its address, or at the start of its snippet."""
    match = _URL_DATE.search(urlparse(result.get("href", "")).path)
    if match:
        year, month, day = match.groups()
        try:
            return date(int(year), int(month), int(day or 1))
        except ValueError:
            pass
    start = result.get("body", "")[:30]  # search snippets begin with the page's date, when they have one
    ago = _AGO.search(start)
    if ago:
        return today - timedelta(days=int(ago.group(1)) * _AGO_DAYS[ago.group(2).lower()])
    found = dates.find_dates(start)
    return found[0] if found else None


def score(result: dict, current: bool, today: date) -> int:
    points = SCORES[tier(result.get("href", ""))]
    if current:
        written = page_date(result, today)
        if written:
            points += RECENT_BONUS if (today - written).days <= settings.RECENT_DAYS else -OLD_PENALTY
    return points


def rank(results: list[dict], current: bool = False, today: date | None = None) -> list[dict]:
    """The results, best first. Python's sort is stable, so ties keep the search engine's order."""
    today = today or date.today()
    return sorted(results, key=lambda result: score(result, current, today), reverse=True)
