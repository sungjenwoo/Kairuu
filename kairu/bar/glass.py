"""Frosted glass (tasks.glass: frosted, the default; the owner's design "Anime 6 · Ember Glow"): Windows blurs what is
behind the pill, so its dark glass looks frosted instead of tinted.

Windows draws the blur itself (its "accent" under a window, the same as the Start menu): nothing here takes a picture of
the screen or reads what is under the glass. Only the look of Kairu's own windows changes.

    Windows 10, 11  Windows' plain blur; the pill's own dark glass, drawn over it, is the tint
    elsewhere       none: the glass stays clear, as before

Not acrylic: on the owner's laptop (Windows 11, 24 Nov 2026) acrylic under these windows drew a flat grey whatever its
tint, with no blur at all, while plain blur blurred.

Windows' blur always fills the whole window rectangle: it ignores a window's round shape, its DWM blur region and the
order they are set in (tried on the owner's laptop, Windows 11 at 125%, 24 Nov 2026). So the pill's frost is a stack of
thin strips (kairu/bar/pill.py frost_bands), and the typing bar, whose Tk widgets are opaque and whose ends are round,
stays plain dark glass. If Windows refuses any of it, the glass stays clear and everything else carries on (bar.log says
why).
"""

import sys

ACRYLIC, BLUR = 4, 3  # ACCENT_ENABLE_ACRYLICBLURBEHIND, ACCENT_ENABLE_BLURBEHIND
WINDOWS_11 = 22000  # the first Windows 11 build
WINDOWS_10 = 10240
GLASSES = ("frosted", "clear")  # tasks.glass; the first is the default


def build() -> int:
    """Windows' build number (22000 or more: Windows 11), or 0 elsewhere."""
    if sys.platform != "win32":
        return 0
    try:
        return int(sys.getwindowsversion().build)
    except (AttributeError, ValueError):
        return 0


def kind_for(build_number: int) -> int | None:
    """Which blur the pill gets on this Windows: BLUR (Windows 10 and 11) or None."""
    return BLUR if build_number >= WINDOWS_10 else None


class Accent:
    """The one Windows call frosted glass needs: Windows' blur under a window."""

    def __init__(self):
        import ctypes
        from ctypes import wintypes
        self.ctypes = ctypes
        user32 = ctypes.WinDLL("user32", use_last_error=True)

        class Policy(ctypes.Structure):  # ACCENT_POLICY
            _fields_ = [("state", ctypes.c_int), ("flags", ctypes.c_int), ("colour", ctypes.c_uint), ("animation", ctypes.c_int)]

        class Data(ctypes.Structure):  # WINDOWCOMPOSITIONATTRIBDATA
            _fields_ = [("attribute", ctypes.c_int), ("data", ctypes.c_void_p), ("size", ctypes.c_size_t)]

        self.Policy, self.Data = Policy, Data
        self._accent = getattr(user32, "SetWindowCompositionAttribute", None)  # Windows 10 and later
        if self._accent is None:
            raise OSError("this Windows has no blur behind windows")
        self._accent.restype, self._accent.argtypes = wintypes.BOOL, (ctypes.c_void_p, ctypes.POINTER(Data))

    def blur(self, hwnd, kind: int = BLUR, tint: int = 0) -> bool:
        """Windows' blur under this window: ACRYLIC (with this AABBGGRR tint) or BLUR. True if Windows took it."""
        policy = self.Policy(kind, 2 if kind == ACRYLIC else 0, tint if kind == ACRYLIC else 0, 0)  # 2: the tint is used
        data = self.Data(19, self.ctypes.cast(self.ctypes.pointer(policy), self.ctypes.c_void_p),
                         self.ctypes.sizeof(policy))  # WCA_ACCENT_POLICY
        return bool(self._accent(self.ctypes.c_void_p(hwnd), self.ctypes.byref(data)))
