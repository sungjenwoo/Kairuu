"""T3 step 4: fact tools. The code does the sums; the model only copies a date out of the results."""

import json
from datetime import date

import pytest

from spike import facts, research

TODAY = date(2026, 10, 24)

# ---------------------------------------------------------------- the sums


@pytest.mark.parametrize("born, on, years", [
    (date(1950, 9, 17), date(2026, 10, 24), 76),
    (date(1950, 10, 24), date(2026, 10, 24), 76),  # birthday today
    (date(1950, 10, 25), date(2026, 10, 24), 75),  # birthday tomorrow
    (date(2000, 2, 29), date(2026, 2, 28), 25),    # leap day: a year older on 1 March
    (date(2000, 2, 29), date(2026, 3, 1), 26),
])
def test_age(born, on, years):
    assert facts.age(born, on) == years


def test_days_between():
    assert facts.days_between(date(2026, 10, 24), date(2027, 1, 1)) == 69
    assert facts.days_between(date(2026, 1, 1), date(2026, 3, 15)) == 73


@pytest.mark.parametrize("value, unit, to, result", [
    (100, "km", "mi", "62.14"), (10, "mi", "km", "16.09"),
    (37, "c", "f", "98.6"), (-40, "f", "c", "-40"), (212, "f", "c", "100"),
    (70, "kg", "lb", "154.32"), (100, "lb", "kg", "45.36"),
])
def test_convert(value, unit, to, result):
    assert facts.say_number(facts.convert(value, unit, to)) == result


def test_say_number_keeps_digits():
    assert facts.say_number(1024) == "1,024"
    assert facts.say_number(14.285714) == "14.29"
    assert facts.say_number(-0.001) == "0"


def test_calculate_follows_the_usual_order():
    assert facts.calculate("2 + 3 * 4") == 14
    assert facts.calculate("(2 + 3) * 4") == 20
    assert facts.calculate("sqrt(144) - 2 ** 3") == 4


@pytest.mark.parametrize("expression", ["__import__('os')", "abs(-1)", "(1).real", "x + 1", "'a' * 3", "(-8) ** 0.5"])
def test_calculate_refuses_anything_but_arithmetic(expression):
    with pytest.raises((ValueError, SyntaxError)):
        facts.calculate(expression)


def test_calculate_refuses_huge_powers():
    with pytest.raises(OverflowError):
        facts.calculate("10 ** 1000")


# ---------------------------------------------------------------- worked out at once, nothing searched


@pytest.mark.parametrize("question, spoken", [
    ("Convert 100 kilometres to miles.", "100 kilometres is 62.14 miles."),
    ("What is 37 degrees Celsius in Fahrenheit?", "37 degrees Celsius is 98.6 degrees Fahrenheit."),
    ("what's 98.6°F in celsius", "98.6 degrees Fahrenheit is 37 degrees Celsius."),
    ("How many pounds is 70 kg?", "70 kilograms is 154.32 pounds."),
    ("how many miles in 1 km", "1 kilometre is 0.62 miles."),
    ("Kairu, how many days until 1 January 2027?", "There are 69 days until 1 January 2027."),
    ("How many days until Christmas?", "There are 62 days until 25 December 2026."),
    ("How many days until tomorrow?", "There is 1 day until 25 October 2026."),
    ("How many days between 1 January 2026 and 15 March 2026?", "There are 73 days between 1 January 2026 and 15 March 2026."),
    ("How many days since 15 August 1947?", "It has been 28,925 days since 15 August 1947."),
    ("How many days until 1 January 2020?", "1 January 2020 was 2,488 days ago."),
    ("How many days since 24 October 2026?", "24 October 2026 is today."),
    ("How old is someone born on 17 September 1950?", "Someone born on 17 September 1950 is 76 years old."),
    ("How old am I if I was born on 29 February 2000?", "You were born on 29 February 2000, so you are 26 years old."),
    ("What is 15% of 240?", "15 percent of 240 is 36."),
    ("what's 12 times 13", "12 times 13 is 156."),
    ("12 x 13", "12 times 13 is 156."),
    ("What is 100 divided by 7?", "100 divided by 7 is 14.29."),
    ("What is the square root of 144?", "The square root of 144 is 12."),
    ("What is 2 to the power of 10?", "2 to the power of 10 is 1,024."),
    ("What is 5 / 0?", facts.SAY_DIVIDE_BY_ZERO),
    ("How old am I?", facts.SAY_ASK_BIRTH_DATE),
    ("How many days until my birthday?", facts.SAY_ASK_DATE),
])
def test_direct_answers(question, spoken):
    assert facts.direct(question, TODAY) == spoken


@pytest.mark.parametrize("question", [
    "What is 2026?", "When was Python 3.13 released?", "How tall is Mount Everest in metres?",
    "What is the capital of Australia?", "How old is Narendra Modi?", "How many days until Diwali?",
    "Convert 100 kilometres to kilograms.",  # not a pair the spike converts
])
def test_direct_leaves_other_questions_alone(question):
    assert facts.direct(question, TODAY) is None


@pytest.mark.parametrize("question, found", [
    ("How old is Narendra Modi?", ("age", "Narendra Modi")),
    ("What is Sachin Tendulkar's age?", ("age", "Sachin Tendulkar")),
    ("How old is the President of India now?", ("age", "the President of India")),
    ("How many days until Diwali?", ("until", "Diwali")),
    ("How many days since the Moon landing?", ("since", "the Moon landing")),
    ("How old is someone born on 3 March 1990?", None),  # worked out at once instead
    ("How many days until Christmas?", None),
    ("How many days until my birthday?", None),
    ("Who is the President of India?", None),
])
def test_needs_lookup(question, found):
    assert facts.needs_lookup(question, TODAY) == found


# ---------------------------------------------------------------- looked up: the model copies, the code sums

MODI = [
    {"title": "Narendra Modi - Wikipedia", "href": "https://en.wikipedia.org/wiki/Narendra_Modi",
     "body": "Narendra Damodardas Modi (born 17 September 1950) is the Prime Minister of India."},
    {"title": "PM Modi", "href": "https://www.pmindia.gov.in/en/", "body": "Born on September 17, 1950 in Vadnagar."},
    {"title": "Modi age", "href": "https://blog.example/modi", "body": "Modi is 75."},
]


def find(results):
    queries = []

    def fake(query, current=False):
        queries.append(query)
        return research.Evidence(query=query, results=results, pages={})

    fake.queries = queries
    return fake


def test_an_age_is_worked_out_from_a_birth_date_in_two_results(model):
    model.replies = [json.dumps({"name": "Narendra Modi", "birth_date": "1950-09-17", "death_date": ""})]
    search = find(MODI)

    reply = facts.lookup("How old is Narendra Modi?", confirm=False, find=search, today=TODAY)

    assert reply.spoken_text == "Narendra Modi is 76 years old, born on 17 September 1950."
    assert reply.kind == "lookup"
    assert search.queries == ["How old is Narendra Modi"]
    assert model.calls[0]["schema"]["required"] == ["name", "birth_date", "death_date"]
    assert "You never work anything out yourself" in model.calls[0]["system"]


def test_a_birth_date_in_one_result_is_said_as_one_source(model):
    model.replies = [json.dumps({"name": "Narendra Modi", "birth_date": "1950-09-17", "death_date": ""})]
    reply = facts.lookup("How old is Narendra Modi?", confirm=False, find=find(MODI[:1] + MODI[2:]), today=TODAY)

    assert reply.spoken_text == (
        "One source says Narendra Modi was born on 17 September 1950. That makes Narendra Modi 76 years old."
    )


def test_a_name_from_the_results_is_used_for_a_post(model):
    results = [
        {"title": "President of India", "href": "https://a.example", "body": "Droupadi Murmu, born 20 June 1958, is President."},
        {"title": "Murmu", "href": "https://b.example", "body": "Droupadi Murmu (born 20 June 1958)."},
    ]
    model.replies = [json.dumps({"name": "Droupadi Murmu", "birth_date": "1958-06-20", "death_date": ""})]
    reply = facts.lookup("How old is the President of India?", confirm=False, find=find(results), today=TODAY)

    assert reply.spoken_text == "Droupadi Murmu is 68 years old, born on 20 June 1958."


def test_someone_who_died_gets_their_age_at_death(model):
    results = [
        {"title": "Gandhi", "href": "https://a.example", "body": "Gandhi (2 October 1869 – 30 January 1948)."},
        {"title": "Gandhi", "href": "https://b.example", "body": "Born 2 October 1869, died 30 January 1948."},
    ]
    model.replies = [json.dumps({"name": "Mahatma Gandhi", "birth_date": "1869-10-02", "death_date": "1948-01-30"})]
    reply = facts.lookup("How old is Mahatma Gandhi?", confirm=False, find=find(results), today=TODAY)

    assert reply.spoken_text == "Mahatma Gandhi was born on 2 October 1869 and died on 30 January 1948, aged 78."


def test_a_date_the_model_made_up_is_not_used(model):
    # The model's date is in no result, so the answer is written in words from the same results instead.
    model.replies = [json.dumps({"name": "Narendra Modi", "birth_date": "1951-01-01", "death_date": ""}),
                     "Narendra Modi was born on 17 September 1950."]
    reply = facts.lookup("How old is Narendra Modi?", confirm=False, find=find(MODI), today=TODAY)

    assert reply.kind == "research"
    assert reply.spoken_text == "Narendra Modi was born on 17 September 1950."
    assert "1951" not in reply.spoken_text


def test_days_until_a_looked_up_date(model):
    results = [
        {"title": "Diwali 2026", "href": "https://a.example", "body": "Diwali 2026 falls on Sunday, 8 November 2026."},
        {"title": "Diwali date", "href": "https://b.example", "body": "This year Diwali is on November 8, 2026."},
    ]
    model.replies = [json.dumps({"event": "Diwali", "date": "2026-11-08"})]
    reply = facts.lookup("How many days until Diwali?", confirm=False, find=find(results), today=TODAY)

    assert reply.spoken_text == "There are 15 days until Diwali. It is on 8 November 2026."


def test_not_a_lookup_question_returns_none(no_search):
    assert facts.lookup("What is the capital of Australia?", confirm=False, today=TODAY) is None
