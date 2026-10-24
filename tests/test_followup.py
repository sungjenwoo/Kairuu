"""T3 step 5: "tell me more" and "why?". Nothing is searched or fetched again."""

import pytest

from spike import followup, research, settings

RESULTS = [
    {"title": "Canberra - Wikipedia", "href": "https://en.wikipedia.org/wiki/Canberra", "body": "Canberra is the capital."},
    {"title": "Canberra history", "href": "https://www.nca.gov.au/canberra", "body": "Canberra was chosen in 1908."},
    {"title": "Third", "href": "https://third.example/c", "body": "Canberra was chosen in 1908 as a compromise."},
]
PAGES = {
    "https://en.wikipedia.org/wiki/Canberra": "Canberra was chosen in 1908 as a compromise between Sydney and Melbourne. " * 80,
    "https://www.nca.gov.au/canberra": "Walter Burley Griffin designed Canberra. Sydney and Melbourne were rivals.",
}


@pytest.fixture
def topic(evidence):
    return followup.Topic("What is the capital of Australia?", evidence(RESULTS, PAGES), ["Canberra is the capital of Australia."])


@pytest.mark.parametrize("said", ["Tell me more", "tell me more about it.", "Kairu, go on", "More please", "What else?"])
def test_more_phrases(said):
    assert followup.is_more(said)


@pytest.mark.parametrize("said", ["Why?", "why is that", "Kairu, how come?", "But why?"])
def test_why_phrases(said):
    assert followup.is_why(said)


@pytest.mark.parametrize("said", ["Why is the sky blue?", "Tell me about black holes", "more or less how many people live there"])
def test_new_questions_are_not_follow_ups(said):
    assert not followup.is_more(said) and not followup.is_why(said)


def test_without_a_topic_it_asks_for_a_question_first(model):
    reply = followup.expand(None)
    assert reply.spoken_text == followup.SAY_NO_TOPIC
    assert model.calls == []


def test_tell_me_more_reads_the_top_2_pages_again_and_sends_nothing(topic, model, no_search):
    model.replies = [
        "Canberra was chosen in 1908 as a compromise. Sydney and Melbourne were rivals. "
        "Walter Burley Griffin designed Canberra. It has 500,000 people. Six. Seven."
    ]
    reply = followup.expand(topic)

    prompt = model.calls[0]["user"]
    assert "What you already said: Canberra is the capital of Australia." in prompt
    assert "Walter Burley Griffin" in prompt and "third.example" not in prompt  # the top 2 only
    assert prompt.count("compromise between") > settings.PAGE_CHARS // 80  # more of each page than the first answer read
    assert "Do not repeat" in model.calls[0]["system"]
    assert model.calls[0]["max_tokens"] == 300
    # five sentences at most; the population is in no result, so that sentence is dropped
    assert reply.spoken_text == (
        "Canberra was chosen in 1908 as a compromise. Sydney and Melbourne were rivals. "
        "One source says Walter Burley Griffin designed Canberra."
    )
    assert reply.kind == "more"
    assert reply.query_sent is None and reply.pages_used == []  # nothing left the PC
    assert topic.said[-1] == reply.spoken_text  # so the next "tell me more" does not repeat it


def test_why_asks_for_the_reasons(topic, model):
    model.replies = ["Canberra was chosen in 1908 as a compromise."]
    reply = followup.expand(topic, why=True)

    assert "Explain why" in model.calls[0]["system"]
    assert reply.kind == "why"
    assert reply.spoken_text == "Canberra was chosen in 1908 as a compromise."


def test_snippets_are_used_when_no_page_could_be_read(evidence, model):
    topic = followup.Topic("q", evidence(RESULTS, {}), ["Canberra."])
    model.replies = ["Canberra was chosen in 1908."]
    followup.expand(topic)

    assert "third.example" in model.calls[0]["user"]


def test_a_model_failure_is_said_plainly(topic, monkeypatch):
    def broken(*args, **kwargs):
        raise research.ResearchError("ollama_not_running", research.SAY_NO_OLLAMA)

    monkeypatch.setattr(research, "ask_model", broken)
    reply = followup.expand(topic)
    assert reply.spoken_text == research.SAY_NO_OLLAMA and reply.error == "ollama_not_running"
