"""How a question gets what the web says: it asks Guardian for one search, then one read of the top pages.

The brain (kairu/brain/) only thinks and answers, and never searches or fetches anything itself. When it says a
question needs fresh facts, this Orchestration part (ADR-011) runs in that same question's process and asks Guardian
to `run` research.web_search and research.web_read, follows them with `run_status`, and `end`s one that takes too
long. Those three are its only requests. Guardian decides each one by policy.yaml like any other action, and a stop
ends the question, the search and the page read together, within a second.

A search that fails is no failure of the question: Found says why, and the brain answers from what it knows, saying so.
"""

import re
import secrets
import sys
import time
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from kairu import channel
from kairu.research import quarantine
from kairu.research.store import ResearchStore

MOST_PAGES = 3
MOST_FROM_ONE_SITE = 2
SEARCH_WAIT_SECONDS = 14  # the action's own 8 s, and Python starting on a slow PC
READ_WAIT_SECONDS = 13
POLL_SECONDS = 0.1
JUST_NOW = re.compile(r"\b(?:today|tonight|yesterday|tomorrow|latest|news|headlines?|scores?|scorecard|right now|"
                      r"this (?:morning|afternoon|evening|week)|last night)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Found:
    results: list[dict] = field(default_factory=list)  # {"title", "url", "snippet"}
    pages: list[dict] = field(default_factory=list)  # {"url", "title", "text", "asked"}, or {"url", "problem"}
    problem: str = ""  # why there is nothing, as a label
    stopped: bool = False  # a stop or `end` ended the search: nothing more may go out


def log(text: str) -> None:
    print(f"research: {text}", file=sys.stderr, flush=True)


def _top_pages(results: list[dict]) -> list[str]:
    """The addresses to read: the first ones, at most two from one site, so one site cannot fill all three."""
    urls, sites = [], {}
    for item in results:
        site = urlsplit(item["url"]).hostname
        if sites.get(site, 0) < MOST_FROM_ONE_SITE and len(urls) < MOST_PAGES:
            urls.append(item["url"])
            sites[site] = sites.get(site, 0) + 1
    return urls


class Research:
    def __init__(self, data_dir, request=None, poll: float = POLL_SECONDS):
        self.data_dir, self.poll = str(data_dir), poll
        self.request = request or (lambda message: channel.request(self.data_dir, message, timeout=15))

    def look_up(self, query: str) -> Found:
        job = secrets.token_hex(8)
        store = ResearchStore(self.data_dir)
        recent = "w" if JUST_NOW.search(query) else ""
        outcome, problem = self._run("research.web_search", {"query": query, "job": job, "recent": recent},
                                     SEARCH_WAIT_SECONDS)
        if outcome == "halted":
            return Found(stopped=True)
        if outcome != "finished":
            return Found(problem=problem or "the search did not finish")
        found = store.take(job, "search") or {}
        results = found.get("results") or []
        if not results:
            return Found(problem=found.get("problem") or "the search found nothing")
        results = quarantine.rank(results, query, quarantine.asked_day(query, time.time()))
        urls = _top_pages(results)
        details = {"job": job, **{f"url{number}": url for number, url in enumerate(urls, 1)}}
        outcome, problem = self._run("research.web_read", details, READ_WAIT_SECONDS)
        if outcome == "halted":
            return Found(results, stopped=True)
        if outcome != "finished":
            log(f"the pages were not read: {problem or 'the read did not finish'}; going on with the search's own snippets")
            return Found(results)
        pages = (store.take(job, "pages") or {}).get("pages") or []
        return Found(results, [{**page, "asked": url} for page, url in zip(pages, urls)])

    def _run(self, action: str, details: dict, limit: float) -> tuple[str, str]:
        """Guardian runs it, and this waits: (its outcome, or "" with why not)."""
        try:
            started = self.request({"op": "run", "action": action, "details": details})
        except channel.ChannelError as error:
            return "", f"Guardian could not be asked ({type(error).__name__})"
        if started.get("verdict") != "ok":
            return "", f"Guardian refused {action}: {started.get('reason')}"
        run, deadline = started["run"], time.monotonic() + limit
        while time.monotonic() < deadline:
            try:
                outcome = self.request({"op": "run_status", "run": run}).get("outcome")
            except channel.ChannelError:
                outcome = None
            if outcome is not None:
                return outcome, f"{action} {outcome}"
            time.sleep(self.poll)
        try:
            self.request({"op": "end", "run": run})
        except channel.ChannelError:
            pass
        return "", f"{action} took longer than {limit:g} s"
