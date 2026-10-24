"""T3 step 6: teach mode."""

import pytest

from spike import research, teach

RESULTS = [
    {"title": "Photosynthesis for kids", "href": "https://kids.example/photo",
     "body": "Plants use sunlight, water and carbon dioxide to make sugar. They give off oxygen."},
    {"title": "Photosynthesis - Britannica", "href": "https://www.britannica.com/science/photosynthesis",
     "body": "Photosynthesis is how plants turn sunlight into food. Oxygen is released."},
]
LESSON = (
    "Plants make their own food. They use sunlight, water and carbon dioxide. "
    "They make sugar. They give off oxygen. For example, a plant on your windowsill grows toward the light. "
    "Isn't that neat?"
)


def search(results):
    queries = []

    def fake(query, current=False):
        queries.append(query)
        return research.Evidence(query=query, results=results, pages={})

    fake.queries = queries
    return fake


@pytest.mark.parametrize("said, topic", [
    ("Kairu, explain photosynthesis.", "photosynthesis"),
    ("teach me about volcanoes", "volcanoes"),
    ("Can you explain gravity to me?", "gravity"),
    ("Please teach me fractions", "fractions"),
    ("Explain why the sky is blue", "why the sky is blue"),
])
def test_topic_of(said, topic):
    assert teach.topic_of(said) == topic


@pytest.mark.parametrize("said", ["What is photosynthesis?", "Tell me more", "Who explained gravity?"])
def test_other_questions_are_not_lessons(said):
    assert teach.topic_of(said) is None


@pytest.mark.parametrize("said", ["Yes", "yes!", "Got it.", "Kairu, got it", "That makes sense"])
def test_yes_or_got_it_ends_the_lesson(said):
    assert teach.is_done(said)


def test_simpler_phrases():
    assert teach.wants_simpler("Say it more simply")
    assert teach.wants_simpler("Can you say it more simply?")
    assert teach.wants_simpler("Simpler, please")
    assert teach.wants_simpler("No", in_lesson=True)
    assert teach.wants_simpler("I don't get it")
    assert not teach.wants_simpler("No", in_lesson=False)
    assert not teach.is_done("Yes, and why do leaves fall?")


def test_a_lesson_is_short_simple_and_ends_with_a_check(model):
    model.replies = [LESSON]
    find = search(RESULTS)

    reply, lesson = teach.start("photosynthesis", confirm=False, find=find)

    assert find.queries == ["photosynthesis explained simply"]
    assert "One idea per sentence" in model.calls[0]["system"]
    assert 'starts with "For example"' in model.calls[0]["system"]
    # the model's own question is dropped, the example is kept unchecked, and the check is asked at the end
    assert reply.spoken_text == (
        "Plants make their own food. They use sunlight, water and carbon dioxide. They make sugar. "
        "They give off oxygen. For example, a plant on your windowsill grows toward the light. Does that make sense?"
    )
    assert reply.kind == "teach"
    assert lesson.said == [reply.spoken_text.removesuffix(" " + teach.CHECK)]


def test_at_most_five_sentences(model):
    model.replies = ["Plants grow. Plants need sunlight. Plants need water. Plants make sugar. Plants give oxygen. Plants are green."]
    reply, _ = teach.start("photosynthesis", confirm=False, find=search(RESULTS))
    assert reply.spoken_text.count(".") == 5 and reply.spoken_text.endswith(teach.CHECK)


def test_say_it_more_simply_uses_the_same_results(model, no_search, evidence):
    lesson = teach.Lesson("photosynthesis", evidence(RESULTS), ["Plants make their own food."])
    model.replies = ["Plants make food from sunlight. For example, a sunflower turns to face the sun."]

    reply = teach.simpler(lesson)

    assert "more simply" in model.calls[0]["system"]
    assert "What you said before: Plants make their own food." in model.calls[0]["user"]
    assert reply.spoken_text.endswith(teach.CHECK)
    assert reply.kind == "simpler" and reply.query_sent is None
    assert len(lesson.said) == 2


def test_a_declined_search_starts_no_lesson(monkeypatch, model):
    monkeypatch.setattr(research.consent, "confirm", lambda question: False)
    reply, lesson = teach.start("photosynthesis")
    assert lesson is None and reply.error == "search_declined"
