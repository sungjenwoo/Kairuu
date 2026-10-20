"""Keyboard checks that do not block, for stopping speech with Esc.

Uses msvcrt, which ships with Python on Windows. It reads keys from the
console window you run the spike in (PowerShell, Windows Terminal or the
VS Code terminal). It does not see keys typed into other windows.
"""

import msvcrt

ESC = "\x1b"


def esc_pressed() -> bool:
    """True if Esc was pressed since the last check. Other keys are thrown away."""
    pressed = False
    while msvcrt.kbhit():
        if msvcrt.getwch() == ESC:
            pressed = True
    return pressed


def clear() -> None:
    """Forget any keys pressed so far, so an old Esc does not stop the next answer."""
    while msvcrt.kbhit():
        msvcrt.getwch()
