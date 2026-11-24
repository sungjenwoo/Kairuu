"""Laptop check for the PC4 typing fix (23 Nov 2026): types into a real Notepad tab, reads it back, and writes what came
out to data/claude-typing-check.txt. Hands off the keyboard and mouse while it runs (about 30 s).

Round 1 types the old way (every letter a Unicode packet), to see the bug; round 2 types with the fix (real keys);
round 3 sends Clone-style words with a written-out "\\n" through screen._type (confirmed, as Guardian would after a yes)."""

import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kairu import hands  # noqa: E402
from kairu.tasks import pc, screen  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "data" / "claude-typing-check.txt"
lines = []


def say(text):
    lines.append(text)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def notepad(system):
    for window in system.windows():
        if window.app == "notepad":
            return window
    return None


def fresh_tab(system):
    window = notepad(system)
    if not window:
        subprocess.Popen(["notepad.exe"])
        for _ in range(40):
            time.sleep(0.25)
            window = notepad(system)
            if window:
                break
    system.bring_to_front(window)
    time.sleep(0.8)
    system.press(window, "ctrl+n")
    time.sleep(1.2)
    return notepad(system) or window


def text_of(system, window):
    return "\n".join(system.read_text(window))


PIECES = ["1. Qubani ka\n", "Milk\nBread\nEggs\n", "Osmania Tea\n", "A B C D E F\n", "Dosa\nIdli\nVada\n"]  # each under 20


def document(system, window, count):
    return "\n".join(system.read_text(window)[:count])  # read_text also gives the tab's title and the status bar after it


def main():
    system = pc.Windows()
    say(f"python {sys.version.split()[0]}; layout_key('Q') on the desktop: "
        f"{hands.layout_key(ord('Q'), __import__('ctypes').WinDLL('user32').GetShellWindow())}")
    real_layout_key, real_gap = hands.layout_key, hands.NEW_LINE_GAP
    want = "".join(PIECES * 3).rstrip("\n")
    for name, old in (("round 1, old way (packets, 35 ms after Enter)", True), ("round 2, the fix (real keys)", False)):
        hands.layout_key = (lambda unit, to: None) if old else real_layout_key
        hands.NEW_LINE_GAP = hands.TYPE_GAP if old else real_gap
        window = fresh_tab(system)
        try:
            for piece in PIECES * 3:
                system.type_text(window, piece)
            time.sleep(0.8)
            got = document(system, window, want.count("\n") + 1)
            wrong = [f"{w!r}->{g!r}" for w, g in zip(want.split("\n"), got.split("\n")) if w != g]
            say(f"{name}: {'SAME' if got == want else 'DIFFERENT'} {len(wrong)} wrong lines {wrong}")
        except Exception as problem:  # noqa: BLE001
            say(f"{name}: stopped: {problem!r}")
    hands.layout_key, hands.NEW_LINE_GAP = real_layout_key, real_gap
    for name, words in (("round 3a, written-out \\n, pasted", "Qubani ka meetha\\nDouble ka meetha"),
                        ("round 3b, written-out \\n, typed", "Milk\\nBread\\nEggs")):
        window = fresh_tab(system)
        try:
            reply = screen._type(system, "notepad", words, "", "no", True)
            time.sleep(0.8)
            want3 = words.replace("\\n", "\n")
            got = document(system, window, want3.count("\n") + 1)
            say(f"{name}: {'SAME' if got == want3 else 'DIFFERENT'} ({reply}) shows {got!r}")
        except Exception as problem:  # noqa: BLE001
            say(f"{name}: stopped: {problem!r}")
    say("done")


if __name__ == "__main__":
    OUT.write_text("", encoding="utf-8")
    try:
        main()
    except Exception as problem:  # noqa: BLE001
        say(f"check stopped: {problem!r}")
