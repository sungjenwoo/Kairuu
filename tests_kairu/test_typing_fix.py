"""The PC4 typing bug (laptop test, 17 Nov 2026, Clone project 4 in Notepad), each half pinned by a test.

1. "QQQQubani": a capital letter came out several times in place of the letters before it. Each letter went to Windows as
   a Unicode "packet" (KEYEVENTF_UNICODE), and Windows keeps only the newest packet letter for a program: when Windows 11's
   Notepad is a little behind, every packet it hasn't read yet comes out as the newest one. Now a letter the keyboard layout
   has a key for goes as that real key press (Shift too, for a capital), which carries its own key in each message, as when
   you type. Letters with no plain key (an emoji, AltGr letters, dead keys) still go as packets.
2. "\\n" stayed as a backslash and an n: the note's line breaks were written out in the order's words. In Notepad, WordPad,
   Word, OneNote and Sticky Notes (where Enter only makes a new line) a written-out "\\n" now becomes a real line break; a
   path keeps its backslashes, and anywhere else nothing changes.
"""

import sys

import pytest

from kairu import hands
from kairu.tasks import pc, screen
from tests_kairu.test_screen import JOB, desk  # noqa: F401  (the pretend PC fixture)


# --- 1. real keys for letters the layout has -------------------------------------------------------------------------

def _us_layout(unit, to):
    letter = chr(unit)
    if letter.isascii() and letter.isalpha():
        return ord(letter.upper()), letter.isupper()
    if letter in "0123456789 ":
        return (0x20 if letter == " " else ord(letter)), False
    if letter == ".":
        return 0xBE, False
    return None


@pytest.fixture
def keyboard(monkeypatch):
    sent = []
    monkeypatch.setattr(hands, "keys_released", lambda: None)
    monkeypatch.setattr(hands, "in_front", lambda handle: True)
    monkeypatch.setattr(hands, "layout_key", _us_layout)
    monkeypatch.setattr(hands, "_scan", lambda vk: vk + 1000)
    monkeypatch.setattr(hands, "key", lambda vk, up, unit=None, scan=0: (vk, up, unit, scan))
    monkeypatch.setattr(hands, "send", lambda events, to, letting_go=False: sent.append((list(events), to, letting_go)))
    monkeypatch.setattr(hands, "TYPE_GAP", 0)
    monkeypatch.setattr(pc.time, "sleep", lambda seconds: None)
    return sent


def test_a_capital_goes_as_shift_held_around_its_own_key_never_as_a_packet(keyboard):
    pc.Windows().type_text(pc.Window(7, "notepad", "Untitled - Notepad"), "1. Qubani")
    assert keyboard[3:6] == [([(0x10, False, None, 1016)], 7, False),  # Shift down, a moment (hands.SHIFT_HOLD) ...
                             ([(0x51, False, None, 1081), (0x51, True, None, 1081)], 7, False),  # ... Q ...
                             ([(0x10, True, None, 1016)], 7, True)]  # ... a moment, Shift up, always
    assert keyboard[6][0] == [(0x55, False, None, 1085), (0x55, True, None, 1085)]  # "u": no Shift
    assert len(keyboard) == 11  # 8 plain letters, one each; the capital's three
    assert all(unit is None for events, _, _ in keyboard for _, _, unit, _ in events)  # no packet at all
    assert all(to == 7 for _, to, _ in keyboard)


def test_shift_is_held_a_moment_on_each_side_of_the_letter():
    import inspect
    assert hands.SHIFT_HOLD >= 0.04 and hands.NEW_LINE_GAP >= 0.1
    body = inspect.getsource(hands.press_letter)
    assert body.count("time.sleep(SHIFT_HOLD)") == 2 and "send(events, to, letting_go=True)" in body
    assert body.index("finally:") < body.index("letting_go=True")


def test_the_letters_come_out_in_order(keyboard):
    pc.Windows().type_text(pc.Window(7, "notepad", "Untitled - Notepad"), "Qubani ka Meetha")
    typed, shift = "", False
    for events, _, _ in keyboard:
        if events[0][0] == 0x10:
            shift = not events[0][1]
            continue
        vk = events[0][0]
        typed += " " if vk == 0x20 else (chr(vk) if shift else chr(vk).lower())
    assert typed == "Qubani ka Meetha"


def test_a_letter_with_no_plain_key_is_still_a_packet(keyboard):
    pc.Windows().type_text(pc.Window(7, "notepad", "Untitled - Notepad"), "é😀")
    assert [[unit for _, _, unit, _ in events] for events, _, _ in keyboard] == [[0xE9, 0xE9], [0xD83D, 0xD83D, 0xDE00, 0xDE00]]


def test_a_shift_is_let_go_when_the_window_changes_mid_letter(keyboard, monkeypatch):
    def refuse(events, to, letting_go=False):
        if not letting_go and events[0][0] != 0x10:
            raise pc.PcProblem("another window came to the front, so Kairu stopped")
        keyboard.append((list(events), to, letting_go))
    monkeypatch.setattr(hands, "send", refuse)
    with pytest.raises(pc.PcProblem):
        pc.Windows().type_text(pc.Window(7, "notepad", "Untitled - Notepad"), "Q")
    assert keyboard[-1] == ([(0x10, True, None, 1016)], 7, True)  # Shift let go, with letting_go


def test_a_new_line_is_still_enter(keyboard):
    pc.Windows().type_text(pc.Window(7, "notepad", "Untitled - Notepad"), "a\nb")
    assert keyboard[1][0] == [(0x0D, False, None, 0), (0x0D, True, None, 0)]


@pytest.mark.parametrize("unit", [0x09, 0x0A, 0x0D, 0x1B, 0x7F, 0xD83D, 0xDE00])
def test_control_letters_and_surrogate_halves_never_get_a_real_key(unit):
    assert hands.layout_key(unit, 1) is None


def test_no_real_key_without_a_real_window():
    assert hands.layout_key(ord("a"), 0) is None


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' keyboard layout")
def test_on_windows_a_capital_and_a_small_letter_share_one_key():
    import ctypes
    window = ctypes.WinDLL("user32").GetShellWindow() or ctypes.WinDLL("user32").GetDesktopWindow()
    capital, small = hands.layout_key(ord("Q"), window), hands.layout_key(ord("q"), window)
    if capital is None or small is None:
        pytest.skip("this keyboard layout has no plain Q key")
    assert capital[0] == small[0] and capital[1] != small[1]


# --- 2. a written-out "\n" in a plain editor ----------------------------------------------------------------------

@pytest.mark.parametrize("text, lines", [
    ("milk\\nbread\\neggs", "milk\nbread\neggs"),
    ("Bakeries:\\r\\n1. Karachi Bakery\\n2. Pista House", "Bakeries:\n1. Karachi Bakery\n2. Pista House"),
    ("no breaks here", "no breaks here"),
    ("C:\\notes\\new.txt", "C:\\notes\\new.txt"),
    ("see C:\\notes then\\nnext line", "see C:\\notes then\nnext line"),
    ("\\\\server\\notes", "\\\\server\\notes"),
])
def test_written_breaks(text, lines):
    assert screen.written_breaks(text) == lines


def test_a_written_out_new_line_is_a_real_one_in_notepad(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "notepad", "Qubani ka meetha\\nDouble ka meetha", "", "no")
    reply = desk.said()
    assert reply.ok and reply.text == "Typed 2 lines (33 characters) in Notepad."
    assert desk.typed() == {"notepad": "Qubani ka meetha\nDouble ka meetha"}


def test_a_written_out_new_line_stays_as_it_is_in_a_browser(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "chrome", "a\\nb", "", "no")
    assert desk.said().ok and desk.typed() == {"chrome": "a\\nb"}


def test_a_written_out_new_line_still_obeys_the_line_limit(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "notepad", "\\n".join(["x"] * (screen.MOST_LINES + 1)), "", "no")
    assert not desk.said().ok and desk.typed() == {}


def test_a_written_out_new_line_in_notepads_search_bar_is_not_a_break(desk):  # noqa: F811
    screen.type_text(desk.data_dir, JOB, "notepad", "a\\nb", "search", "no")
    assert desk.typed().get("notepad", "a\\nb") == "a\\nb"
