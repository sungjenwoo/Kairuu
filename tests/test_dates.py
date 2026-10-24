"""Dates in words: shared by the fact tools, the ranking and the two-source check."""

from datetime import date

import pytest

from spike import dates, sentences

TODAY = date(2026, 10, 24)


@pytest.mark.parametrize("text, expected", [
    ("born on 17 September 1950 in Vadnagar", [date(1950, 9, 17)]),
    ("released October 7, 2024.", [date(2024, 10, 7)]),
    ("on the 7th of Oct. 2024", [date(2024, 10, 7)]),
    ("Sept 17, 1950", [date(1950, 9, 17)]),
    ("dated 2024-10-07", [date(2024, 10, 7)]),
    ("from 1 January 2026 to 15 March 2026", [date(2026, 1, 1), date(2026, 3, 15)]),
    ("31 February 2026 is not a day", []),
    ("17/09/1950", []),  # day and month could be either way round
    ("He may 5 times", []),
])
def test_find_dates(text, expected):
    assert dates.find_dates(text) == expected


@pytest.mark.parametrize("phrase, expected", [
    ("25 December 2026", date(2026, 12, 25)),
    ("the 1st of January 2027", date(2027, 1, 1)),
    ("Friday, 25 December 2026", date(2026, 12, 25)),
    ("Christmas", date(2026, 12, 25)),
    ("3 March", date(2027, 3, 3)),  # already gone this year, so next year's
    ("tomorrow", date(2026, 10, 25)),
    ("Diwali", None),  # moves every year: looked up, not guessed
    ("my birthday", None),
])
def test_parse_looks_ahead_for_dates_without_a_year(phrase, expected):
    assert dates.parse(phrase, TODAY, future=True) == expected


def test_parse_without_looking_ahead_keeps_this_year():
    assert dates.parse("3 March", TODAY) == date(2026, 3, 3)


def test_say():
    assert dates.say(date(1950, 9, 7)) == "7 September 1950"


def test_sentences_keep_initials_and_titles_together():
    assert sentences.split("J. K. Rowling wrote it. Dr. Rao agreed! Did U.S. sales grow? Yes.") == [
        "J. K. Rowling wrote it.", "Dr. Rao agreed!", "Did U.S. sales grow?", "Yes.",
    ]
