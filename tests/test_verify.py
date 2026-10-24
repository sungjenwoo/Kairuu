"""T3 step 3: the two-source check. No network, no model."""

import pytest

from spike import verify

RESULTS = [
    "Droupadi Murmu is the 15th President of India. She took office on 25 July 2022.",
    "President Droupadi Murmu was sworn in on July 25, 2022 in New Delhi.",
    "Murmu was born on 20 June 1958 in Odisha.",
]
QUESTION = "Who is the President of India?"


def test_facts_in_two_results_are_said_as_they_are():
    text = "Droupadi Murmu is the President of India. She took office on 25 July 2022."
    assert verify.check(text, QUESTION, RESULTS) == text


def test_a_fact_in_one_result_is_said_as_one_source():
    text = "Droupadi Murmu is the President of India. She was born on 20 June 1958."
    assert verify.check(text, QUESTION, RESULTS) == (
        "Droupadi Murmu is the President of India. One source says she was born on 20 June 1958."
    )


def test_a_fact_in_no_result_is_dropped():
    text = "Droupadi Murmu is the President of India. Her term ends in 2031."
    assert verify.check(text, QUESTION, RESULTS) == "Droupadi Murmu is the President of India."


def test_when_nothing_is_confirmed_it_says_so():
    assert verify.check("Ram Nath Kovind is the President.", QUESTION, RESULTS) == verify.SAY_UNCONFIRMED


def test_sentences_without_facts_are_kept():
    text = "The results don't say."
    assert verify.check(text, QUESTION, RESULTS) == text


def test_names_and_numbers_from_the_question_are_not_checked():
    # "President" and "India" come from the question; "15th" is a fact, in one result only
    facts = verify.facts_in("Droupadi Murmu is the 15th President of India.", QUESTION)
    assert facts == [verify.Fact("number", "15"), verify.Fact("name", frozenset({"droupadi", "murmu"}))]


@pytest.mark.parametrize("said, source", [
    ("Mount Everest is 8,848.86 metres tall.", "Mount Everest: 8848.86 m."),             # commas
    ("It was released on 7 October 2024.", "Released October 7, 2024."),               # date formats
    ("It was released in October 2024.", "Released October 7, 2024."),                 # month and year
    ("J. K. Rowling wrote them.", "Written by J.K. Rowling."),                         # initials
    ("António Guterres leads it.", "Antonio Guterres is Secretary-General."),          # accents
    ("Spain won 1–0.", "Spain beat Argentina 1-0 after extra time."),                  # scores, dashes
])
def test_facts_match_however_they_are_written(said, source):
    assert verify.check(said, "", [source, source]) == said


def test_an_ordinary_first_word_is_not_a_name_but_a_real_name_is():
    results = ["Plants make food from sunlight. Canberra is a city.", "Plants need water, see below. Canberra again."]
    assert verify.check("Plants need sunlight.", "", results) == "Plants need sunlight."
    assert verify.check("Sydney is the capital.", "", results) == verify.SAY_UNCONFIRMED
    assert verify.check("Canberra is the capital.", "", results) == "Canberra is the capital."


def test_examples_can_be_exempt():
    text = "Gravity pulls things down. For example, a ball named Bob falls 3 metres."
    results = ["Gravity pulls things down.", "Gravity pulls objects down to Earth."]
    assert verify.check(text, "gravity", results, exempt=("for example",)) == text
    assert verify.check(text, "gravity", results) == "Gravity pulls things down."
