"""Laptop test, 23 Nov 2026: every visit and search in a take-control run opened one more browser tab. A whole run on the
pretend PC, through the real Guardian program: the first page opens a tab, the next goes into that same tab through the
address bar, and the site is remembered for the next run.
"""

from kairu.tasks import agent
from tests_kairu.program import end, program, program_with_pin, start  # noqa: F401 (fixtures)
from tests_kairu.test_day4_program import calls
from tests_kairu.test_screen_agent import (config_path, core_for, desk, fast, gemini, owner, providers, steps,  # noqa: F401
                                           work)


def test_the_second_page_of_a_run_goes_into_the_tab_the_first_one_opened(program_with_pin, owner, providers, desk, fast):
    providers.script["gemini"] = steps({"do": "visit", "url": "https://www.youtube.com"},
                                       {"do": "search", "query": "google cloud buildathon deadline"},
                                       {"do": "done", "say": "The deadline is on the page."})
    reply = core_for(program_with_pin, owner).handle("take control and find the buildathon deadline")
    assert reply.startswith("Done (Gemini's word, from the screen)") and "2 of 2 steps done" in reply
    browsed = [call for call in calls(desk) if call.startswith("browse ")]
    assert len(browsed) == 1 and browsed[0].endswith("https://www.youtube.com")  # one tab for the run, no second one
    assert "field chrome address" in calls(desk)
    assert "type chrome https://www.google.com/search?q=google+cloud+buildathon+deadline" in calls(desk)
    assert "youtube.com" in agent.kairu_sites(program_with_pin.data_dir)
    assert "google.com" in agent.kairu_sites(program_with_pin.data_dir)
