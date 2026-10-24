"""T3 step 1: the query builder. No network."""

from datetime import date

import pytest

from spike import queries

TODAY = date(2026, 10, 24)


def test_the_query_is_the_question_tidied():
    assert queries.build("  what is the capital\nof   Australia?  ", TODAY) == "what is the capital of Australia"
    assert len(queries.build("x" * 500, TODAY)) == 200


@pytest.mark.parametrize("said, query", [
    ("Kairu, what is the capital of Australia?", "what is the capital of Australia"),
    ("Hey Kairu what is the capital of Australia", "what is the capital of Australia"),
    ("Can you tell me how tall Mount Everest is, please?", "how tall Mount Everest is"),
    ("Please tell me about black holes.", "black holes"),
    ("Do you know who painted the Mona Lisa?", "who painted the Mona Lisa"),
])
def test_wake_word_and_polite_filler_are_dropped(said, query):
    assert queries.build(said, TODAY) == query


@pytest.mark.parametrize("question", [
    "Who is the president of India?",          # who holds a post
    "Who is India's prime minister?",
    "How old is the CEO of Google?",
    "What is the price of gold?",              # prices
    "How much is an iPhone 17?",
    "Who won the IPL final?",                  # results
    "What was the score in the match?",
    "What is the latest version of Python?",   # latest
    "Who is currently the captain of the Indian team?",
])
def test_current_questions_get_this_year(question):
    assert queries.build(question, TODAY).endswith(" 2026")


@pytest.mark.parametrize("question", [
    "What is the capital of Australia?",
    "Who painted the Mona Lisa?",
    "Who was the first president of India?",   # history, not who holds it now
    "Who was the president of India before?",
    "What does a prime minister do?",          # about the post, not who holds it
    "Who won the 2026 FIFA World Cup?",        # already has a year
    "What is the population of New Delhi?",
])
def test_other_questions_get_no_year(question):
    assert not queries.build(question, TODAY).endswith(" 2026")


def test_the_year_is_added_within_200_characters():
    query = queries.build("who is the president of " + "x" * 300, TODAY)
    assert len(query) == 200 and query.endswith(" 2026")


def test_normalize_is_for_short_commands():
    assert queries.normalize("Kairu, Got it!") == "got it"
    assert queries.normalize("Tell me more.") == "more"
