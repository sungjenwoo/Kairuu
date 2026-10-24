"""T3 steps 7 and 8: the 30 questions, the marking and the model recommendation. No network, no Ollama."""

import json
from datetime import date

import pytest

from spike import facts, quality, research, settings

TODAY = date(2026, 10, 24)


def test_thirty_questions_with_five_computed_and_five_current():
    kinds = [question.kind for question in quality.QUESTIONS]
    assert len(quality.QUESTIONS) == 30
    assert kinds.count("computed") == 5 and kinds.count("current") == 5
    assert len({question.text for question in quality.QUESTIONS}) == 30


def test_computed_expectations_follow_the_date_of_the_run():
    modi = next(q for q in quality.QUESTIONS if "Modi" in q.text)
    new_year = next(q for q in quality.QUESTIONS if "1 January 2027" in q.text)

    assert quality.expected(modi, TODAY) == ("76",)
    assert quality.expected(modi, date(2026, 9, 16)) == ("75",)
    assert quality.expected(new_year, TODAY) == ("69",)


def test_the_code_gets_the_computed_questions_right_without_the_web():
    for question in quality.QUESTIONS:
        spoken = facts.direct(question.text, TODAY)
        if spoken:
            assert question.kind == "computed"
            assert quality.is_right(spoken, quality.expected(question, TODAY)), spoken


@pytest.mark.parametrize("answer, expect, right", [
    ("Canberra is the capital of Australia.", ("canberra",), True),
    ("Sydney is the capital.", ("canberra",), False),
    ("Mount Everest is 8,848.86 metres tall.", (("8848.86", "8848"),), True),
    ("There are eight planets.", (("8", "eight"),), True),
    ("There were 18 planets once.", (("8", "eight"),), False),  # 8 inside 18 does not count
    ("It is 3.8 km.", (("8",),), False),
    ("António Guterres.", ("antonio guterres",), True),
    ("Leonardo da Vinci painted it.", (("leonardo", "da vinci"),), True),
])
def test_is_right(answer, expect, right):
    assert quality.is_right(answer, expect) is right


def test_a_computed_answer_counts_only_if_the_code_worked_it_out():
    modi = next(q for q in quality.QUESTIONS if "Modi" in q.text)
    by_code = research.Answer(spoken_text="Narendra Modi is 76 years old.", kind="lookup")
    by_model = research.Answer(spoken_text="Narendra Modi is 76 years old.", kind="research")

    assert quality.mark(modi, by_code, TODAY)
    assert not quality.mark(modi, by_model, TODAY)


def run(model, right, computed_right=5, seconds=10.0, problem=None):
    """A finished ModelRun with `right` of 30 right, `computed_right` of the 5 computed among them."""
    results = []
    computed_left, other_left = computed_right, right - computed_right
    for question in quality.QUESTIONS:
        if question.kind == "computed":
            ok, computed_left = computed_left > 0, computed_left - 1
        else:
            ok, other_left = other_left > 0, other_left - 1
        results.append(quality.Result(question, "answer", ok, seconds, "research"))
    return quality.ModelRun(model, [] if problem else results, problem)


def test_the_fastest_qualifying_model_is_recommended():
    runs = [run("slow:4b", 30, seconds=40), run("fast:3b", 27, seconds=20), run("fastest:1b", 26, seconds=5)]
    model, text = quality.recommend(runs)

    assert model == "fast:3b"  # fastest:1b got only 26
    assert "Also qualified: slow:4b" in text


def test_a_model_missing_a_computed_question_does_not_qualify():
    runs = [run("a", 29, computed_right=4, seconds=5), run("b", 28, seconds=30)]
    assert quality.recommend(runs)[0] == "b"


def test_none_qualifies():
    model, text = quality.recommend([run("a", 20), run("b", 0, problem="not pulled")])
    assert model is None and text.startswith("No model qualifies yet")


def test_a_run_with_fakes_marks_answers_and_shares_each_search(model, monkeypatch):
    searches = []
    results = [
        {"title": "Canberra", "href": "https://en.wikipedia.org/wiki/Canberra", "body": "Canberra is the capital of Australia."},
        {"title": "Australia", "href": "https://www.australia.gov.au/", "body": "Canberra is the capital city."},
        {"title": "Modi", "href": "https://a.example", "body": "Narendra Modi (born 17 September 1950)."},
        {"title": "Modi", "href": "https://b.example", "body": "Modi was born on 17 September 1950."},
    ]

    def fake_search(query):
        searches.append(query)
        return results

    monkeypatch.setattr(research, "search", fake_search)
    monkeypatch.setattr(research, "read_pages", lambda results: {})
    monkeypatch.setattr(research, "warm_up", lambda model: None)
    monkeypatch.setattr(quality, "PAUSE_SECONDS", 0)
    questions = [q for q in quality.QUESTIONS if q.text in (
        "What is the capital of Australia?", "How old is Narendra Modi?", "Convert 100 kilometres to miles.")]
    birth = json.dumps({"name": "Narendra Modi", "birth_date": "1950-09-17", "death_date": ""})
    model.replies = ["Canberra is the capital of Australia.", birth, "Sydney is the capital.", birth]

    find = quality.SharedSearch()
    first = quality.run_model("one:3b", find, TODAY, questions)
    second = quality.run_model("two:4b", find, TODAY, questions)

    assert [r.right for r in first.results] == [True, True, True]
    assert [r.right for r in second.results] == [False, True, True]
    assert len(searches) == 2  # two questions needed the web; each was searched once for both models
    assert first.results[2].seconds is None  # the conversion was worked out by code

    report = quality.build_report([first, second], TODAY, list(find.cache))
    assert "| one:3b | 3 of 3 | 2 of 2 | 0 of 0 |" in report
    assert f"The default model is still `{settings.LLM_MODEL}`" in report
    assert '- two:4b: WRONG' in report


def test_a_model_that_is_not_pulled_is_reported(monkeypatch):
    monkeypatch.setattr(research, "warm_up", lambda model: "Model x is not pulled yet.")
    result = quality.run_model("x", quality.SharedSearch(), TODAY)
    assert result.problem == "Model x is not pulled yet." and result.results == []


def test_cloud_models_are_refused(monkeypatch):
    result = quality.run_model("gpt-oss:120b-cloud", quality.SharedSearch(), TODAY)
    assert "D5" in result.problem
