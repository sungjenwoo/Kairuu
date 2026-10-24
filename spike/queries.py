"""T3 step 1 — The query builder: turn a spoken question into a search query.

  1. tidy     drop "Kairu," "please", "can you tell me" and the question mark
  2. current  for questions whose answer changes (who holds a post, prices,
              results, "latest"), add this year, unless a year is already there

That is all that is added. The query is still shown to you before it leaves the PC.

Run:  python -m spike.queries "Kairu, who is the president of India?"
"""

import re
import sys
from datetime import date

_WAKE = r"(?:(?:hey|hi|ok|okay)\s+)?kairu+\b[,.!:]?\s*"
_FILLER = (
    r"(?:please\s+"
    r"|(?:can|could|would|will) you (?:please )?(?:tell me|find out|check|look up|search(?: for)?)\s+"
    r"|(?:do you know|i want to know|i'd like to know|i would like to know)\s+"
    r"|tell me (?:about )?)"
)
_LEADING = re.compile(rf"^(?:{_WAKE}|{_FILLER})", re.I)
_TRAILING = re.compile(r"(?:,?\s+please)?[\s?!.,]*$", re.I)

YEAR = re.compile(r"\b(?:19|20)\d{2}\b")

_POSTS = (
    r"president|vice[- ]president|prime minister|pm|chief minister|cm|governor|ceo|chief executive|"
    r"chairman|chairperson|chair|coach|captain|minister|mayor|king|queen|monarch|pope|"
    r"secretary[- ]general|chief justice|speaker|leader|head|director|chancellor|premier|ruler"
)
_POST = re.compile(rf"\b(?:{_POSTS})\b", re.I)
_HOLDER = re.compile(  # asks who holds it now: "who is the ...", "the president of ...", "India's prime minister"
    rf"\bwho\b|\bthe\s+(?:\w+\s+)?(?:{_POSTS})\s+of\b|['’]s\s+(?:\w+\s+)?(?:{_POSTS})\b", re.I
)
_PRICE = re.compile(r"\b(?:prices?|priced|costs?|rates?|fares?|fees?|tariffs?|worth|how much (?:is|are))\b", re.I)
_RESULT = re.compile(
    r"\b(?:results?|scores?|scored|won|wins?|winners?|beat|beats|lost|final|elections?|match|"
    r"champions?|standings|tally|toss)\b",
    re.I,
)
_LATEST = re.compile(
    r"\b(?:latest|current|currently|now|today|tonight|yesterday|recent|recently|newest|upcoming|next|"
    r"nowadays|this (?:year|month|week|season))\b",
    re.I,
)
_HISTORY = re.compile(r"\b(?:first|former|founded|invented|ancient|originally|history)\b", re.I)
_PAST = re.compile(r"\b(?:was|were)\b", re.I)


def tidy(question: str) -> str:
    """The question without the wake word, polite filler or end punctuation."""
    text, previous = " ".join(question.split()), None
    while text != previous:
        previous, text = text, _LEADING.sub("", text)
    return _TRAILING.sub("", text)


def normalize(text: str) -> str:
    """Lower case, no wake word, no end punctuation: for matching short commands like "got it"."""
    return tidy(text).lower().replace("’", "'")


def is_current(question: str) -> bool:
    """Does the answer change over time? Who holds a post, prices, results, or "latest"."""
    if _HISTORY.search(question):
        return False
    holds_post = bool(_POST.search(question) and _HOLDER.search(question) and not _PAST.search(question))
    return holds_post or any(pattern.search(question) for pattern in (_PRICE, _RESULT, _LATEST))


def build(question: str, today: date | None = None) -> str:
    """The search query for a question. At most 200 characters."""
    text = tidy(question)
    if is_current(text) and not YEAR.search(text):
        return f"{text[:195]} {(today or date.today()).year}"
    return text[:200]


if __name__ == "__main__":
    print(build(" ".join(sys.argv[1:])))
