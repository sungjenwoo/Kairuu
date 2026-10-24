"""T3: which kind of turn it is, and what is kept between turns."""

import json
from datetime import date

from spike import dialogue, followup, research, teach

TODAY = date(2026, 10, 24)
RESULTS = [
    {"title": "Canberra", "href": "https://en.wikipedia.org/wiki/Canberra", "body": "Canberra is the capital of Australia since 1913."},
    {"title": "Australia", "href": "https://www.australia.gov.au/", "body": "The capital, Canberra, was founded in 1913."},
]


def session(results=RESULTS):
    queries = []

    def find(query, current=False):
        queries.append(query)
        return research.Evidence(query=query, results=results, pages={})

    talk = dialogue.Session(model="llama3.2:3b", confirm=False, find=find)
    talk.queries = queries
    return talk


def test_a_sum_is_worked_out_without_searching_or_the_model(no_search, model):
    reply = dialogue.respond("Convert 100 km to miles", session(), today=TODAY)
    assert reply.spoken_text == "100 kilometres is 62.14 miles."
    assert reply.kind == "computed" and reply.query_sent is None and reply.model_seconds is None


def test_an_answer_then_tell_me_more_then_why(model):
    talk = session()
    model.replies = ["Canberra is the capital of Australia.", "Canberra was founded in 1913.", "Canberra was founded in 1913."]

    first = dialogue.respond("What is the capital of Australia?", talk, today=TODAY)
    more = dialogue.respond("Tell me more", talk, today=TODAY)
    why = dialogue.respond("Why?", talk, today=TODAY)

    assert first.kind == "research" and first.spoken_text == "Canberra is the capital of Australia."
    assert (more.kind, why.kind) == ("more", "why")
    assert talk.queries == ["What is the capital of Australia"]  # one search for all three turns
    assert talk.topic.said == ["Canberra is the capital of Australia.", more.spoken_text, why.spoken_text]


def test_tell_me_more_with_nothing_asked_yet(model):
    reply = dialogue.respond("tell me more", session(), today=TODAY)
    assert reply.spoken_text == followup.SAY_NO_TOPIC


def test_a_lesson_simpler_then_got_it(model):
    talk = session()
    model.replies = [
        "Canberra is the capital of Australia. For example, it is like Delhi for India.",
        "Canberra is where Australia's leaders work. For example, like a head office.",
    ]

    first = dialogue.respond("Kairu, explain the capital of Australia", talk, today=TODAY)
    again = dialogue.respond("Say it more simply", talk, today=TODAY)
    done = dialogue.respond("Got it", talk, today=TODAY)

    assert first.kind == "teach" and first.spoken_text.endswith(teach.CHECK)
    assert again.kind == "simpler" and again.spoken_text.endswith(teach.CHECK)
    assert done.spoken_text == teach.SAY_DONE and talk.lesson is None
    assert talk.queries == ["the capital of Australia explained simply"]


def test_a_new_question_during_a_lesson_ends_it(model, no_search):
    talk = session()
    talk.lesson = teach.Lesson("gravity", research.Evidence("q", RESULTS, {}), ["Gravity pulls."])
    reply = dialogue.respond("What is 2 plus 2?", talk, today=TODAY)

    assert reply.spoken_text == "2 plus 2 is 4."
    assert talk.lesson is None


def test_say_it_more_simply_after_an_answer_starts_a_lesson(model):
    talk = session()
    model.replies = ["Canberra is the capital of Australia.", "Canberra is the main city for Australia's leaders."]
    dialogue.respond("What is the capital of Australia?", talk, today=TODAY)
    reply = dialogue.respond("say it more simply", talk, today=TODAY)

    assert reply.kind == "simpler" and talk.lesson is not None


def test_an_age_is_looked_up_and_worked_out(model):
    results = [
        {"title": "Modi", "href": "https://a.example", "body": "Narendra Modi (born 17 September 1950)."},
        {"title": "Modi", "href": "https://b.example", "body": "Born on 17 September 1950 in Vadnagar."},
    ]
    talk = session(results)
    model.replies = [json.dumps({"name": "Narendra Modi", "birth_date": "1950-09-17", "death_date": ""})]

    reply = dialogue.respond("How old is Narendra Modi?", talk, today=TODAY)

    assert reply.kind == "lookup"
    assert reply.spoken_text == "Narendra Modi is 76 years old, born on 17 September 1950."
    assert talk.topic.question == "How old is Narendra Modi?"  # so "tell me more" works after it


def test_the_wait_cue_is_given_for_slow_steps_only(model, no_search):
    waits = []
    dialogue.respond("What is 2 plus 2?", session(), on_wait=lambda: waits.append(1), today=TODAY)
    assert waits == []
