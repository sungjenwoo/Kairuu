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
