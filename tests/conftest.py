"""Shared fakes for the T3 tests: search results and a local model. No network, no Ollama."""

import pytest

from spike import research


@pytest.fixture
def evidence():
    """Build research.Evidence from results and pages, as a search would."""

    def make(results, pages=None, query="q"):
        return research.Evidence(query=query, results=results, pages=pages or {})

    return make


@pytest.fixture
def model(monkeypatch):
    """A fake local model. Put what it should say in .replies, in order; .calls records every prompt."""

    class FakeModel:
        def __init__(self):
            self.replies, self.calls = [], []

        def __call__(self, messages, model, max_tokens=200, schema=None):
            self.calls.append({"system": messages[0]["content"], "user": messages[1]["content"],
                               "model": model, "max_tokens": max_tokens, "schema": schema})
            if not self.replies:
                pytest.fail("the model was asked, but no reply was expected")
            return self.replies.pop(0)

    fake = FakeModel()
    monkeypatch.setattr(research, "ask_model", fake)
    return fake


@pytest.fixture
def no_search(monkeypatch):
    """Fail the test if anything is searched or fetched."""
    monkeypatch.setattr(research, "search", lambda query: pytest.fail(f"searched for {query!r}"))
    monkeypatch.setattr(research, "read_pages", lambda results: pytest.fail("fetched pages"))
