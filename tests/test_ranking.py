"""T3 step 2: source ranking. No network."""

from datetime import date

import pytest

from spike import ranking, settings

TODAY = date(2026, 10, 24)


def result(href, body="Some text."):
    return {"title": "A page", "href": href, "body": body}


@pytest.mark.parametrize("url, tier", [
    ("https://www.usa.gov/presidents", "official"),
    ("https://pmindia.gov.in/en/", "official"),
    ("https://presidentofindia.nic.in/", "official"),
    ("https://www.mit.edu/about", "official"),
    ("https://www.who.int/news", "official"),
    ("https://en.wikipedia.org/wiki/Canberra", "reference"),
    ("https://www.britannica.com/place/Canberra", "reference"),
    ("https://www.reuters.com/world/", "news"),
    ("https://www.thehindu.com/news/", "news"),
    ("https://www.reddit.com/r/india/comments/1", "low"),
    ("https://www.quora.com/Who-is", "low"),
    ("https://forum.example.com/t/1", "low"),
    ("https://example.com/forums/topic/2", "low"),
    ("https://stackoverflow.com/questions/1", "low"),
    ("https://some-blog.example/post", "other"),
    ("https://notgov.example/page", "other"),  # "gov" must be the end of the host, after a dot
])
def test_tiers(url, tier):
    assert ranking.tier(url) == tier


def test_official_reference_and_news_go_up_forums_go_down():
    results = [
        result("https://www.quora.com/q"),
        result("https://blog.example/a"),
        result("https://www.bbc.com/news/a"),
        result("https://en.wikipedia.org/wiki/A"),
        result("https://www.india.gov.in/a"),
    ]
    order = [r["href"] for r in ranking.rank(results, today=TODAY)]

    assert order == [
        "https://www.india.gov.in/a",
        "https://www.bbc.com/news/a",  # ties keep the search engine's order
        "https://en.wikipedia.org/wiki/A",
        "https://blog.example/a",
        "https://www.quora.com/q",
    ]


def test_recent_pages_go_up_for_current_questions_only():
    old = result("https://news.example/2019/05/12/minister", "12 May 2019 — The minister is ...")
    fresh = result("https://other.example/minister", "Oct 3, 2026 · The minister is ...")
    undated = result("https://third.example/minister")

    assert ranking.rank([old, undated, fresh], current=True, today=TODAY) == [fresh, undated, old]
    assert ranking.rank([old, undated, fresh], current=False, today=TODAY) == [old, undated, fresh]


@pytest.mark.parametrize("body, expected", [
    ("3 days ago · The final ...", date(2026, 10, 21)),
    ("Oct 3, 2026 · The final ...", date(2026, 10, 3)),
    ("12 May 2019 — The final ...", date(2019, 5, 12)),
    ("The final was played on 19 July 2026 in New Jersey", None),  # a date in the story, not the page's own
])
def test_page_date_from_the_snippet(body, expected):
    assert ranking.page_date(result("https://x.example/a", body), TODAY) == expected


def test_page_date_from_the_address():
    assert ranking.page_date(result("https://x.example/2025/03/04/story"), TODAY) == date(2025, 3, 4)
    assert ranking.page_date(result("https://x.example/2025/03/story"), TODAY) == date(2025, 3, 1)


def test_the_lists_come_from_settings(monkeypatch):
    monkeypatch.setattr(settings, "NEWS_SITES", ("my-paper.example",))
    assert ranking.tier("https://www.my-paper.example/a") == "news"
    assert ranking.tier("https://www.reuters.com/a") == "other"
