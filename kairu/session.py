"""Hearing that you sign out, or that Windows shuts down or restarts, so Guardian can end cleanly.

Windows tells programs about the end of a session through their windows (WM_QUERYENDSESSION, then
WM_ENDSESSION); a program without a window is simply ended. So Guardian keeps one hidden window
(never shown, never in the taskbar) in a thread of its own, titled "Kairu Guardian <process id>".

When WM_ENDSESSION says the session really ends, on_end("sign-out") or on_end("shutdown or
restart") runs before the window answers: Windows waits for the answer, then ends the program.
Nothing else counts: a window "close" request is ignored, and "End task" or a crash never reaches
the window, so they are not clean exits.

Windows only; there is no such signal on Linux.
"""

import ctypes
import functools
import sys
import threading
from typing import Callable

WM_CLOSE, WM_QUERYENDSESSION, WM_ENDSESSION, WM_QUIT = 0x0010, 0x0011, 0x0016, 0x0012
ENDSESSION_LOGOFF = 0x80000000
CLASS_NAME = "KairuGuardianSession"


def title(pid: int) -> str:
    return f"Kairu Guardian {pid}"


class SessionEnd:
    def __init__(self, pid: int, on_end: Callable[[str], None]):
        self.pid, self.on_end = pid, on_end
        self.error = ""
        self._ready = threading.Event()
        self._thread: threading.Thread | None = None
        self._thread_id = 0

    def start(self) -> bool:
        """Start listening. False (with the reason in .error) where it cannot."""
        if sys.platform != "win32":
            self.error = "Windows only"
            return False
        self._thread = threading.Thread(target=self._listen, name="kairu-session-end", daemon=True)
        self._thread.start()
        if not self._ready.wait(5):
            self.error = "the session window did not start"
        return not self.error

    def close(self) -> None:
        if self._thread and self._thread.is_alive() and self._thread_id:
            _user32().PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
            self._thread.join(2)

    def _window_procedure(self, window, message, wparam, lparam):
        if message == WM_QUERYENDSESSION:
            return 1  # Guardian never holds up a sign-out or shutdown
        if message == WM_ENDSESSION:
            if wparam:  # the session really ends (not cancelled by another program)
                try:
                    self.on_end("sign-out" if lparam & ENDSESSION_LOGOFF else "shutdown or restart")
                except Exception as error:  # Windows ends the program anyway; say what went wrong
                    print(f"guardian: ending at the end of the session failed: {error}", file=sys.stderr, flush=True)
            return 0
        if message == WM_CLOSE:
            return 0  # not a reason to end: only the end of the session is
        return _user32().DefWindowProcW(window, message, wparam, lparam)

    def _listen(self) -> None:
        from ctypes import wintypes
        user32, kernel32 = _user32(), ctypes.WinDLL("kernel32", use_last_error=True)
        procedure_type, window_class_type = _types()
        self._thread_id = kernel32.GetCurrentThreadId()
        procedure = procedure_type(self._window_procedure)  # kept alive by this frame for the thread's life
        kernel32.GetModuleHandleW.restype = wintypes.HMODULE
        instance = kernel32.GetModuleHandleW(None)
        window_class = window_class_type(cbSize=ctypes.sizeof(window_class_type), lpfnWndProc=procedure,
                                         hInstance=instance, lpszClassName=CLASS_NAME)
        user32.RegisterClassExW(ctypes.byref(window_class))  # fails harmlessly if this program registered it before
        window = user32.CreateWindowExW(0, CLASS_NAME, title(self.pid), 0, 0, 0, 0, 0, None, None, instance, None)
        if not window:
            self.error = f"the session window could not be made (Windows error {ctypes.get_last_error()})"
            self._ready.set()
            return
        self._ready.set()
        message = wintypes.MSG()
        try:
            while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
                user32.TranslateMessage(ctypes.byref(message))
                user32.DispatchMessageW(ctypes.byref(message))
        finally:
            user32.DestroyWindow(window)


_LRESULT = ctypes.c_ssize_t


@functools.cache
def _types():
    """The window procedure's type and WNDCLASSEXW (Windows only, so made on first use)."""
    from ctypes import wintypes
    procedure = ctypes.WINFUNCTYPE(_LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

    class WindowClass(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.UINT), ("style", wintypes.UINT), ("lpfnWndProc", procedure),
                    ("cbClsExtra", ctypes.c_int), ("cbWndExtra", ctypes.c_int), ("hInstance", wintypes.HINSTANCE),
                    ("hIcon", wintypes.HICON), ("hCursor", wintypes.HANDLE), ("hbrBackground", wintypes.HBRUSH),
                    ("lpszMenuName", wintypes.LPCWSTR), ("lpszClassName", wintypes.LPCWSTR), ("hIconSm", wintypes.HICON)]

    return procedure, WindowClass


def _user32():
    from ctypes import wintypes
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.DefWindowProcW.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    user32.DefWindowProcW.restype = _LRESULT
    user32.RegisterClassExW.argtypes = (ctypes.c_void_p,)
    user32.RegisterClassExW.restype = wintypes.ATOM
    user32.CreateWindowExW.argtypes = (wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_int,
                                       ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.HWND, wintypes.HMENU,
                                       wintypes.HINSTANCE, ctypes.c_void_p)
    user32.CreateWindowExW.restype = wintypes.HWND
    user32.GetMessageW.argtypes = (ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT)
    user32.GetMessageW.restype = wintypes.BOOL
    user32.TranslateMessage.argtypes = (ctypes.POINTER(wintypes.MSG),)
    user32.DispatchMessageW.argtypes = (ctypes.POINTER(wintypes.MSG),)
    user32.DispatchMessageW.restype = _LRESULT
    user32.DestroyWindow.argtypes = (wintypes.HWND,)
    user32.PostThreadMessageW.argtypes = (wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    return user32
