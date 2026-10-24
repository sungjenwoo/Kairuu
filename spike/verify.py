"""T3 step 3 — The two-source check: every name, number and date the model says
must appear in at least two search results.

  in two or more results  the sentence is said as it is
  in one result only      the sentence starts "One source says"
  in no result            the sentence is dropped: the model did not get it from the results

Names, numbers and dates already in your question are not checked. A name counts as
found when every word of it is in the result ("J. K. Rowling" matches "J.K. Rowling"),
numbers ignore commas (8,848.86 = 8848.86), and dates match however they are written
(7 October 2024 = October 7, 2024).
"""

import re
import unicodedata
from dataclasses import dataclass

from spike import dates, sentences

ONE_SOURCE = "One source says"
SAY_UNCONFIRMED = "I found results, but they don't clearly confirm an answer."

_NUMBER = re.compile(r"(?<![\d.])\d+(?:,\d{2,3})*(?:\.\d+)?")
_SCORE = re.compile(r"(?<![\d.,])(\d{1,2})\s*[-–—]\s*(\d{1,2})(?![\d.,])")  # 1-0, 3–2
_WORD = re.compile(r"[a-z]+")

# Capitalised words that are not names when they start a sentence or a phrase.
_NOT_NAMES = {
    "a", "an", "the", "it", "its", "he", "she", "they", "their", "his", "her", "we", "you", "i", "this",
    "that", "these", "those", "there", "here", "in", "on", "at", "as", "by", "for", "from", "to", "of",
    "with", "and", "or", "but", "so", "if", "yes", "no", "one", "some", "most", "many", "also", "both",
    "after", "before", "during", "since", "until", "when", "while", "where", "which", "who", "what",
    "how", "why", "however", "according", "today", "now", "currently", "about", "around", "nearly",
    "not", "sources", "source", "results", "search", "is", "was", "are", "were",
}
_CONNECTORS = {"of", "the", "de", "da", "di", "du", "van", "von", "der", "den", "bin", "al", "del", "la", "le"}
_DATE_WORDS = set(dates.MONTHS) | set(dates.WEEKDAYS)
_LOWER_AFTER_PREFIX = {
    "the", "it", "its", "this", "that", "these", "those", "there", "a", "an", "in", "on", "at", "by",
    "he", "she", "they", "their", "his", "her", "as", "after", "before", "during", "since",
}


def _plain(text: str) -> str:
    """Lower case without accents: "António" -> "antonio"."""
    decomposed = unicodedata.normalize("NFKD", text.replace("’", "'"))
    return "".join(char for char in decomposed if not unicodedata.combining(char)).lower()


def _number(raw: str) -> str:
    whole, _, fraction = raw.replace(",", "").partition(".")
    whole, fraction = whole.lstrip("0") or "0", fraction.rstrip("0")
    return f"{whole}.{fraction}" if fraction else whole


def _blank(text: str, start: int, end: int) -> str:
    return text[:start] + " " * (end - start) + text[end:]


@dataclass(frozen=True)
class Fact:
    kind: str  # "date", "month", "score", "number" or "name"
    value: str | frozenset


class Evidence:
    """What one search result contains, ready to look facts up in."""

    def __init__(self, text: str):
        self.dates = {when.isoformat() for when in dates.find_dates(text)}
        self.months = {key[:7] for key in self.dates}
        self.months |= {f"{year:04d}-{month:02d}" for year, month, _, _ in dates.find_month_years(text)}
        self.scores = {f"{int(a)}-{int(b)}" for a, b in _SCORE.findall(text)}
        self.numbers = {_number(raw) for raw in _NUMBER.findall(text)}
        self.words = set(_WORD.findall(_plain(text)))
        self.lower_case_words = set(re.findall(r"\b[a-z]+\b", text))  # "see", "plants": ordinary words

    def has(self, fact: Fact) -> bool:
        if fact.kind == "date":
            return fact.value in self.dates
        if fact.kind == "month":
            return fact.value in self.months
        if fact.kind == "score":
            first, second = fact.value.split("-")
            return fact.value in self.scores or f"{second}-{first}" in self.scores
        if fact.kind == "number":
            return fact.value in self.numbers
        return fact.value <= self.words


def facts_in(sentence: str, question: str = "", ordinary: set[str] = frozenset()) -> list[Fact]:
    """The names, numbers and dates in a sentence that are not already in the question.

    A lone capitalised first word is a name only if it is not in `ordinary` (words the
    results write in lower case): "Canberra is ..." is checked, "See ..." is not.
    """
    asked = Evidence(question)
    text, found = sentence, []
    for when, start, end in dates.find_all(text):
        found.append(Fact("date", when.isoformat()))
        text = _blank(text, start, end)
    for year, month, start, end in dates.find_month_years(text):
        found.append(Fact("month", f"{year:04d}-{month:02d}"))
        text = _blank(text, start, end)
    for match in _SCORE.finditer(text):
        found.append(Fact("score", f"{int(match.group(1))}-{int(match.group(2))}"))
        text = _blank(text, match.start(), match.end())
    for match in _NUMBER.finditer(text):
        found.append(Fact("number", _number(match.group())))
    found = [fact for fact in found if not asked.has(fact)]
    for words in _names(_NUMBER.sub(" ", text), ordinary):
        if words - asked.words:  # "President Droupadi Murmu", asked about the president: {droupadi, murmu}
            found.append(Fact("name", frozenset(words - asked.words)))
    return found


def _names(text: str, ordinary: set[str] = frozenset()) -> list[frozenset]:
    """Runs of capitalised words, as sets of plain words: "Leonardo da Vinci" -> {leonardo, vinci}."""
    names, run = [], []
    for index, raw in enumerate(text.split()):
        word = re.sub(r"['’]s$", "", raw.strip(".,;:!?\"'()“”‘’"))
        if word[:1].isupper() or (run and word.lower() in _CONNECTORS):
            run.append(word)
        else:
            names.append(run)
            run = []
        if index == 0 and word.lower() in ordinary:
            run = []  # an ordinary word that starts the sentence, not a name; the next words may still be one
        if raw[-1:] in ",;:!?\"()" or raw.endswith("—"):
            names.append(run)
            run = []
    names.append(run)
    result = []
    for run in names:
        words = {w for w in _WORD.findall(_plain(" ".join(run))) if len(w) > 1}
        words -= _NOT_NAMES | _CONNECTORS | _DATE_WORDS
        if words:
            result.append(frozenset(words))
    return result


def support(sentence: str, question: str, results: list[Evidence]) -> int | None:
    """How many results hold each fact in the sentence (the weakest fact counts), or None if it has none."""
    ordinary = set().union(*(result.lower_case_words for result in results))
    facts = facts_in(sentence, question, ordinary)
    if not facts:
        return None
    return min(sum(result.has(fact) for result in results) for fact in facts)


def one_source(sentence: str) -> str:
    first = sentence.split(" ", 1)[0]
    if first.lower() in _LOWER_AFTER_PREFIX:
        sentence = sentence[0].lower() + sentence[1:]
    return f"{ONE_SOURCE} {sentence}"


def check(text: str, question: str, results: list[str], exempt: tuple[str, ...] = ()) -> str:
    """The text with every sentence checked against the results (one string per result).

    Sentences starting with one of `exempt` (teach mode's "For example") are not checked.
    """
    if not text.strip():
        return text
    evidence = [Evidence(result) for result in results]
    kept = []
    for sentence in sentences.split(text):
        lowered = sentence.lower()
        if lowered.startswith(exempt) or lowered.startswith(("one source", "according to one source")):
            kept.append(sentence)
            continue
        found = support(sentence, question, evidence)
        if found is None or found >= 2:
            kept.append(sentence)
        elif found == 1:
            kept.append(one_source(sentence))
    return " ".join(kept) or SAY_UNCONFIRMED
