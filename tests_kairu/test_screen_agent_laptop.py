"""What the first laptop run of the screen agent found (23 Nov 2026, PR #47), each pinned by a test on the pretend PC.

1. "take control and open notepad and write a short to-do list for the hackathon": Notepad opened, then the run stopped with
   "Gemini's answer has no usable text": Gemini wrote the list as several lines in one "type" step, and a typed text was one
   line only. Now several lines may be typed only where Enter just makes a new line (screen.NEW_LINE_APPS: Notepad, WordPad,
   Word, OneNote, Sticky Notes); everywhere else a line break still ends the run, so Enter can never send a chat message.
2. The same run, again: the list's long lines came out as "V". Kairu pasted each line of 20 letters or more with Ctrl+V sent
   as one batch, and Windows 11's Notepad read the V after Ctrl was already up (and late, after the next Enter). Now the
   whole list is one paste, and Ctrl is held a moment on each side of the V (hands.PASTE_HOLD). Gemini also asked to press
   Enter after the list, and that Enter asked "Is this correct?": Enter in Notepad only makes a new line, so it no longer
   asks there; anywhere else it still does.
3. Then the list itself asked "Is this correct?": the privacy filter reads any text of several lines as personal ("they may
   be pasted"), which is about text leaving the PC. Typed words stay in the app, so the lines are checked as one; real
   personal words (an email, a phone number) still ask.
4. "take control and log in to my github": the "Is this correct?" card before Sign in took a yes with no PIN, as ADR-054
   says, but Guardian's log wrote 'approved with "yes" and your PIN'. Now it says the yes came with no PIN.
5. The reCAPTCHA demo page: Gemini clicked "I'm not a robot" itself, and handed over only the picture puzzle after it. A
   captcha is always yours: a click or tick on one now becomes "Your turn", and Gemini is told never to click it.
6. Every visit and search started the browser again, so each opened one more tab. Now a page goes into the tab in front,
   through its address bar, when that tab is Kairu's: this run opened it, or it shows a site Kairu's browser opened in the
   last 12 hours. Any other tab is left alone (new tab, as before). If the address bar doesn't take it, new tabs again.
7. That address, Kairu's own Google search, asked "Is this correct?": the privacy filter reads any link with "?q=" as "a web
   link with codes in it". An address is now judged by its readable words; an email, phone or long code in it still asks.
8. The reCAPTCHA demo's "Submit": Chrome took the UI Automation Invoke twice and sent nothing, so the run stopped on "the
   same step again and again". The same control in the same window clicked again within a minute now gets the real mouse
   at its middle (still only inside that window, with it in front: hands.click_at).
"""

from pathlib import Path

import pytest

from kairu.tasks import agent, screen
from kairu.tasks.core import Step
from tests_kairu.test_screen import JOB, desk  # noqa: F401  (the pretend PC fixture)

TODO = "Hackathon to-do:\n1. Finish the demo script\n2. Test take control\n3. Record the video"


# --- 1. several lines, only in a plain editor ------------------------------------------------------------

def test_a_list_for_notepad_becomes_one_type_step_with_its_lines():
    kind, step, _ = agent.next_step({"do": "type", "text": TODO, "field": "", "enter": False}, "notepad")
    assert kind == "step" and step == Step("screen.type", {"app": "notepad", "text": TODO, "field": "", "enter": "no"})


def test_extra_spaces_and_windows_line_breaks_are_tidied():
    kind, step, _ = agent.next_step({"do": "type", "text": "  a  b \r\n c \n"}, "notepad")
    assert step.details["text"] == "a b\nc"


@pytest.mark.parametrize("app", ["chrome", "whatsapp", "msedge", "explorer", ""])
def test_several_lines_anywhere_else_are_no_step(app):
    with pytest.raises(agent.NoStep):
        agent.next_step({"do": "type", "text": "hi\nthere"}, app)


def test_several_lines_into_a_search_or_address_bar_are_no_step_even_in_notepad():
    with pytest.raises(agent.NoStep):
        agent.next_step({"do": "type", "text": "hi\nthere", "field": "search"}, "notepad")


def test_too_many_lines_are_no_step():
    with pytest.raises(agent.NoStep):
        agent.next_step({"do": "type", "text": "\n".join(["x"] * (screen.MOST_LINES + 1))}, "notepad")


def test_gemini_is_told_when_several_lines_may_come():
    from kairu.tasks import eyes
    assert "Only in Notepad, WordPad, Word, OneNote or Sticky Notes may it hold several lines" in eyes.NEXT


def test_notepad_gets_the_lines_in_one_piece(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "notepad", "one\ntwo\n\nfour", "", "no")
    reply = desk.said()
    assert reply.ok and reply.text == "Typed 4 lines (13 characters) in Notepad."
    assert desk.typed() == {"notepad": "one\ntwo\n\nfour"}  # one paste (or one typing, Enter for each break), never line by line


def test_several_lines_are_refused_in_a_chat_app_even_with_the_pin(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "whatsapp", "hi\nthere", "", "no")
    reply = desk.said()
    assert not reply.ok and "several lines only" in reply.text and desk.typed() == {}
    screen.confirm(desk.data_dir, JOB, "type", "whatsapp", "hi\nthere", "", "no")
    assert not desk.said().ok and desk.typed() == {}


def test_several_lines_are_refused_in_a_browser_and_in_a_search_bar(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "chrome", "hi\nthere", "", "no")
    assert not desk.said().ok and desk.typed() == {}
    screen.type_text(desk.data_dir, JOB, "notepad", "hi\nthere", "search", "no")
    assert not desk.said().ok and desk.typed() == {}


def test_the_window_found_decides_not_the_name_asked_for(desk):  # noqa: F811
    desk.change(windows=[{"app": "whatsapp", "title": "WhatsApp"}])  # no Notepad open: "" finds the app in front
    screen.type_text(desk.data_dir, JOB, "", "hi\nthere", "", "no")
    assert not desk.said().ok and desk.typed() == {}


def test_a_secret_on_any_line_is_never_typed(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "notepad", "shopping\npassword: hunter2", "", "no")
    reply = desk.said()
    assert not reply.ok and "never types a secret" in reply.text and desk.typed() == {}


def test_one_line_is_typed_as_before(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "notepad", "hello world", "", "no")
    assert desk.said().text == 'Typed "hello world" in Notepad.'
    assert desk.calls() == ["front notepad", "type notepad hello world"]


@pytest.mark.parametrize("text", ["a\tb", "a\x00b", "a\x1bb"])
def test_other_control_characters_are_still_refused_in_notepad(desk, text):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "notepad", text, "", "no")
    assert not desk.said().ok and desk.typed() == {}


# --- 2. Enter after typing in a plain editor is a new line, not a send ------------------------------------------------

def test_enter_after_typing_in_notepad_asks_nothing(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "notepad", "one\ntwo", "", "yes")
    reply = desk.said()
    assert reply.ok and reply.text == "Typed 2 lines (7 characters) in Notepad and pressed Enter."
    assert desk.calls()[-1] == "press notepad enter"


def test_enter_after_typing_in_a_chat_app_still_asks(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "whatsapp", "hello", "", "yes")
    reply = desk.said()
    assert not reply.ok and reply.text.startswith(screen.NEEDS_PIN) and desk.typed() == {}


def test_enter_asks_when_the_window_found_is_not_a_plain_editor(desk):  # noqa: F811
    desk.change(windows=[{"app": "whatsapp", "title": "WhatsApp"}])
    screen.type_text(desk.data_dir, JOB, "notepad", "hello", "", "yes")  # asked for Notepad; WhatsApp is what's there
    assert not desk.said().ok and desk.typed() == {}


def test_the_paste_holds_ctrl_around_the_v():
    from kairu import hands
    assert hands.PASTE_HOLD >= 0.05 and hands.PASTE_READ >= 0.35
    source = Path(hands.__file__).read_text(encoding="utf-8")
    body = source[source.index("def paste_text"):source.index("def keys_released")]
    assert "time.sleep(PASTE_HOLD)" in body and "send(events, to, letting_go=True)" in body
    assert "key(VK[\"ctrl\"], False), key(0x56, False), key(0x56, True), key(VK[\"ctrl\"], True)" not in body


# --- 3. a list of plain lines is not personal; personal words on any line still are ------------------------------------

def test_a_plain_list_is_not_personal_but_an_email_on_a_line_is():
    assert not screen.text_is_personal("- Brainstorm project ideas\n- Setup development environment\n- Build MVP")
    assert screen.text_is_personal("- Brainstorm ideas\n- write to saitej.test@example.com")


def test_the_list_types_in_notepad_with_no_card(desk):  # noqa: F811
    text = "- Brainstorm project ideas\n- Setup development environment\n- Build MVP\n- Prepare final presentation"
    screen.type_text(desk.data_dir, JOB, "notepad", text, "", "no")
    assert desk.said().ok and desk.typed() == {"notepad": text}


def test_personal_words_on_a_line_still_ask_first(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "notepad", "notes\ncall me on +91 98765 43210", "", "no")
    reply = desk.said()
    assert not reply.ok and reply.text.startswith(screen.NEEDS_PIN) and desk.typed() == {}


# --- 4. Guardian's log says no PIN when none was asked -------------------------------------------------------------------

def test_the_log_says_no_pin_for_a_yes_inside_a_run(guardian, with_pin):
    from kairu.guardian import Action, Verdict
    from tests_kairu.helpers import PIN
    careful = Action("screen.agent_confirm", {"verb": "click", "app": "chrome", "what": "Sign in", "field": "", "enter": "no",
                                              "site": "github.com", "filled": "", "job": "a" * 16})
    decision = guardian.check(careful)
    assert decision.verdict is Verdict.NEEDS_APPROVAL and decision.pin is False
    allowed = guardian.authorize(careful, guardian.approve(decision.request_id, "yes", ""))
    assert allowed.allowed and "no PIN" in allowed.reason and "your PIN" not in allowed.reason
    other = Action("files.delete", {"path": "Finance/2026/receipt.pdf"})
    decision = guardian.check(other)
    allowed = guardian.authorize(other, guardian.approve(decision.request_id, "yes", PIN))
    assert allowed.reason == 'High tier: approved with "yes" and your PIN'


# --- 5. a captcha's checkbox is the owner's turn -------------------------------------------------------------------------

@pytest.mark.parametrize("proposal", [
    {"do": "click", "target": "I'm not a robot"}, {"do": "click", "target": "reCAPTCHA"},
    {"do": "tick", "target": "I'm not a robot", "on": True}, {"do": "click", "target": "Verify you are human"},
    {"do": "click", "target": "hCaptcha checkbox"},
])
def test_a_click_on_a_captcha_becomes_your_turn(proposal):
    kind, step, said = agent.next_step(proposal, "chrome")
    assert kind == "handover" and step is None and said == agent.CAPTCHA_TURN


@pytest.mark.parametrize("target", ["Submit", "Sign in", "Robotics club", "Human resources", "Verify email later"])
def test_other_clicks_are_steps_as_before(target):
    assert agent.next_step({"do": "click", "target": target}, "chrome")[0] == "step"


def test_gemini_is_told_never_to_click_a_captcha_box():
    from kairu.tasks import eyes
    assert "its \"I'm not a robot\" box too: never click it" in eyes.NEXT


# --- 6. the next page goes into Kairu's own tab ---------------------------------------------------------------------------

OPEN = Step("web.open", {"url": "youtube.com"})
SEARCH = Step("web.search", {"query": "lofi music"})


def test_a_page_goes_into_the_tab_this_run_opened():
    step = agent.in_this_tab(OPEN, "chrome", "google.com", True, set())
    assert step == Step("screen.type", {"app": "chrome", "text": "https://youtube.com", "field": "address", "enter": "yes"})
    step = agent.in_this_tab(SEARCH, "msedge", "", True, set())
    assert step.details["text"] == "https://www.google.com/search?q=lofi+music" and step.details["field"] == "address"


def test_a_tab_on_a_site_kairu_opened_lately_is_reused():
    step = agent.in_this_tab(OPEN, "chrome", "tldr.tech", False, {"tldr.tech", "github.com"})
    assert step.action == "screen.type"


def test_your_own_tab_is_left_alone():
    assert agent.in_this_tab(OPEN, "chrome", "mail.google.com", False, {"tldr.tech"}) == OPEN
    assert agent.in_this_tab(OPEN, "chrome", "", False, {"tldr.tech"}) == OPEN


def test_no_browser_in_front_opens_a_tab_as_before():
    assert agent.in_this_tab(OPEN, "notepad", "", True, {"youtube.com"}) == OPEN
    assert agent.in_this_tab(OPEN, "", "", True, set()) == OPEN


def test_an_address_kairu_wont_type_stays_a_web_open_step():
    bad = Step("web.open", {"url": "javascript:alert(1)"})
    assert agent.in_this_tab(bad, "chrome", "", True, set()) == bad


def test_other_steps_are_untouched():
    click = Step("screen.click", {"app": "chrome", "target": "Sign in"})
    assert agent.in_this_tab(click, "chrome", "github.com", True, {"github.com"}) == click


def test_sites_are_remembered_for_12_hours_and_only_the_site(tmp_path):
    agent.remember_site(tmp_path, "youtube.com")
    agent.remember_site(tmp_path, "youtube.com")
    agent.remember_site(tmp_path, "tldr.tech")
    assert agent.kairu_sites(tmp_path) == {"youtube.com", "tldr.tech"}
    import json as json_
    saved = json_.loads((tmp_path / agent.KAIRU_PAGES).read_text())
    assert len(saved) == 2 and all(set(page) == {"site", "at"} for page in saved)
    saved[0]["at"] -= 13 * 3600
    (tmp_path / agent.KAIRU_PAGES).write_text(json_.dumps(saved))
    assert agent.kairu_sites(tmp_path) == {"tldr.tech"}


def test_a_broken_pages_file_is_no_sites(tmp_path):
    (tmp_path / agent.KAIRU_PAGES).write_text("{not json")
    assert agent.kairu_sites(tmp_path) == set()


# --- 7. a web address is judged by its words ---------------------------------------------------------------------------

@pytest.mark.parametrize("url", ["https://www.google.com/search?q=google+cloud+buildathon", "https://tldr.tech",
                                 "https://www.youtube.com/results?search_query=lofi+music"])
def test_a_plain_address_is_not_personal(url):
    assert not screen.text_is_personal(url)


@pytest.mark.parametrize("url", ["https://www.google.com/search?q=saitej.test%40example.com",
                                 "https://example.com/reset?token=9f8a7b6c5d4e3f2a1b0c9d8e7f6a5b4c",
                                 "https://www.google.com/search?q=call+%2B91+98765+43210"])
def test_personal_words_or_a_code_in_an_address_still_ask(url):
    assert screen.text_is_personal(url)


def test_the_search_address_types_in_chromes_address_bar_with_no_card(desk):  # noqa: F811
    url = "https://www.google.com/search?q=google+cloud+buildathon"
    screen.type_text(desk.data_dir, JOB, "chrome", url, "address", "yes")
    reply = desk.said()
    assert reply.ok, reply.text
    assert desk.typed() == {"chrome": url}


# --- 8. a click that didn't take is tried with the real mouse ------------------------------------------------------------

def test_the_same_control_again_within_a_minute_is_a_repeat(tmp_path):
    from kairu.tasks import pc
    path = tmp_path / "last-click.json"
    assert not pc.clicked_again(path, "42|submit", 1000.0)
    pc.remember_click(path, "42|submit", 1000.0)
    assert pc.clicked_again(path, "42|submit", 1030.0)
    assert not pc.clicked_again(path, "42|sign in", 1030.0)  # another control
    assert not pc.clicked_again(path, "43|submit", 1030.0)  # another window
    assert not pc.clicked_again(path, "42|submit", 1000.0 + pc.AGAIN_SECONDS + 1)  # too long ago
    pc.forget_click(path)
    assert not pc.clicked_again(path, "42|submit", 1030.0)
    path.write_text("{broken")
    assert not pc.clicked_again(path, "42|submit", 1030.0)


def test_the_repeat_keeps_only_a_window_and_a_name():
    from kairu import hands
    from kairu.tasks import pc
    source = Path(pc.__file__).read_text(encoding="utf-8")
    body = source[source.index("    def click_control(self, window: Window, name: str) -> None:\n        \"\"\"By UI"):]
    body = body[:body.index("def read_controls")]
    assert 'hands.uia("where", window, name)' in body and "hands.click_at(window" in body
    assert "if ($mode -eq 'where')" in hands.UIA_SCRIPT
