"""Kairu's hands, the lowest layer (Windows only): keys and letters (SendInput), a mouse click, and UI Automation.

Only kairu/tasks/pc.py (class Windows) imports this, and only Kairu's hands (kairu/tasks/screen.py, inside Guardian's screen.*
actions) call it there. It lives outside kairu/tasks/ and kairu/bar/ on purpose: no code in those folders may make key presses,
so nothing there could ever fill or press the bar's "yes" and PIN card (tests_kairu/test_bar.py). These hands can't reach the card:

  - every key, letter and click is sent only while the window in front belongs to the program it is meant for (in_front),
    checked again before each few letters; if anything else comes to the front, it stops;
  - kairu/tasks/screen.py refuses Kairu's own windows (the bar and the workspace are Python and Kairu's own browser profile)
    before any window is brought to the front, and tests_kairu/test_screen.py proves both.
"""

import functools
import json
import os
import subprocess
import time
from pathlib import Path

from kairu.tasks.pc import PcProblem, Window, _program_of, _user32

TYPE_CHUNK = 8
UIA_SECONDS = 15
VK = {"ctrl": 0x11, "shift": 0x10, "alt": 0x12, "win": 0x5B, "enter": 0x0D, "tab": 0x09, "escape": 0x1B, "space": 0x20,
      "backspace": 0x08, "delete": 0x2E, "insert": 0x2D, "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27, "home": 0x24,
      "end": 0x23, "pageup": 0x21, "pagedown": 0x22, "plus": 0xBB, "minus": 0xBD,
      **{f"f{number}": 0x6F + number for number in range(1, 13)},
      **{letter: ord(letter.upper()) for letter in "abcdefghijklmnopqrstuvwxyz0123456789"}}
EXTENDED = {0x2E, 0x2D, 0x26, 0x28, 0x25, 0x27, 0x24, 0x23, 0x21, 0x22}


@functools.lru_cache(maxsize=1)
def input_types():
    """SendInput's structures, made once, so every event of one call is the same type."""
    import ctypes
    from ctypes import wintypes

    class KeyInput(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                    ("dwExtraInfo", ctypes.c_size_t)]

    class MouseInput(ctypes.Structure):
        _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

    class Either(ctypes.Union):
        _fields_ = [("ki", KeyInput), ("mi", MouseInput), ("padding", ctypes.c_byte * 32)]

    class Input(ctypes.Structure):
        _anonymous_ = ("u",)
        _fields_ = [("type", wintypes.DWORD), ("u", Either)]

    return Input, KeyInput, MouseInput


def key(vk: int, up: bool, unit: int | None = None):
    """One key event: a virtual key, or (unit given) one UTF-16 letter typed as itself (KEYEVENTF_UNICODE)."""
    Input, KeyInput, _ = input_types()
    flags = (0x0002 if up else 0) | (0x0004 if unit is not None else 0) | (0x0001 if vk in EXTENDED else 0)
    return Input(type=1, ki=KeyInput(wVk=vk, wScan=unit or 0, dwFlags=flags, time=0, dwExtraInfo=0))


KAIRU_PROGRAMS = ("python", "pythonw", "py", "pyw", "kairu")  # the bar and the workspace's server are Python programs


def send(events, to: int) -> None:
    """Send these key or mouse events, only if the window `to` belongs to the program in front, and that program is not
    Kairu's own. Checked right before Windows is given the events: this is the only place Kairu makes key presses or clicks."""
    import ctypes
    if not events:
        return
    user32 = _user32()
    front = user32.GetForegroundWindow()
    if not front or pid_of(front) != pid_of(to):
        raise PcProblem("another window came to the front, so Kairu stopped")
    if _program_of(pid_of(front)) in KAIRU_PROGRAMS:
        raise PcProblem("Kairu never types or clicks in its own windows")
    Input = type(events[0])
    array = (Input * len(events))(*events)
    sender = ctypes.WinDLL("user32", use_last_error=True)
    sent = sender.SendInput(len(events), array, ctypes.sizeof(Input))
    if sent != len(events):
        raise PcProblem("Windows blocked the keys (an app run as administrator can't be typed into)")


def keys_released(seconds: float = 2.0) -> None:
    """Wait until you have let go of Ctrl, Alt, Shift and the Windows key, so a held key never joins Kairu's keys."""
    import ctypes
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    deadline = time.monotonic() + seconds
    while any(user32.GetAsyncKeyState(vk) & 0x8000 for vk in (0x10, 0x11, 0x12, 0x5B, 0x5C)):
        if time.monotonic() > deadline:
            raise PcProblem("let go of Ctrl, Alt, Shift and the Windows key, then try again")
        time.sleep(0.05)


def pid_of(hwnd: int) -> int:
    import ctypes
    from ctypes import wintypes
    pid = wintypes.DWORD()
    _user32().GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def in_front(hwnd: int) -> bool:
    """True when the window in front belongs to the same program (process) as this one."""
    front = _user32().GetForegroundWindow()
    return bool(front) and pid_of(front) == pid_of(hwnd)


def wait_front(hwnd: int, seconds: float) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if in_front(hwnd):
            return True
        time.sleep(0.05)
    return in_front(hwnd)


def keyboard_in_browser_bar(hwnd: int) -> bool:
    """True when a Chromium browser's keyboard focus is in its own top bar (the address and search bar), not in the page.
    The page is a child window (Chrome_RenderWidgetHostHWND); the browser's own bar belongs to the top window itself."""
    import ctypes
    from ctypes import wintypes

    class GuiInfo(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("flags", wintypes.DWORD), ("hwndActive", wintypes.HWND),
                    ("hwndFocus", wintypes.HWND), ("hwndCapture", wintypes.HWND), ("hwndMenuOwner", wintypes.HWND),
                    ("hwndMoveSize", wintypes.HWND), ("hwndCaret", wintypes.HWND), ("rcCaret", wintypes.RECT)]

    user32 = _user32()
    thread = user32.GetWindowThreadProcessId(hwnd, None)
    info = GuiInfo(cbSize=ctypes.sizeof(GuiInfo))
    if not thread or not ctypes.WinDLL("user32").GetGUIThreadInfo(thread, ctypes.byref(info)) or not info.hwndFocus:
        return False
    name = ctypes.create_unicode_buffer(64)
    ctypes.WinDLL("user32").GetClassNameW(info.hwndFocus, name, 64)
    return name.value != "Chrome_RenderWidgetHostHWND" and user32.GetAncestor(info.hwndFocus, 2) == hwnd


def command_line_of(pid: int) -> str:
    """A process's command line (NtQueryInformationProcess, ProcessCommandLineInformation); "" if Windows does not say."""
    import ctypes
    from ctypes import wintypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
    ntdll = ctypes.WinDLL("ntdll")
    ntdll.NtQueryInformationProcess.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.ULONG,
                                                ctypes.POINTER(wintypes.ULONG))
    handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return ""
    try:
        size = wintypes.ULONG(0)
        ntdll.NtQueryInformationProcess(handle, 60, None, 0, ctypes.byref(size))
        if not size.value or size.value > 1 << 20:
            return ""
        buffer = ctypes.create_string_buffer(size.value)
        if ntdll.NtQueryInformationProcess(handle, 60, buffer, size, ctypes.byref(size)) != 0:
            return ""

        class Text(ctypes.Structure):
            _fields_ = [("Length", wintypes.USHORT), ("MaximumLength", wintypes.USHORT), ("Buffer", ctypes.c_void_p)]

        text = Text.from_buffer(buffer)
        return ctypes.wstring_at(text.Buffer, text.Length // 2) if text.Buffer else ""
    finally:
        kernel32.CloseHandle(handle)


def click_at(window: Window, x: int, y: int) -> None:
    """The last way to click: the real mouse, only at a point that is inside this window and shows this window."""
    import ctypes
    from ctypes import wintypes
    user32 = _user32()
    try:
        user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # per-monitor v2: UI Automation's points are real pixels
    except (AttributeError, OSError):
        pass
    rect = wintypes.RECT()
    user32.GetWindowRect(window.handle, ctypes.byref(rect))
    hit = user32.WindowFromPoint(wintypes.POINT(x, y))
    if not (rect.left <= x < rect.right and rect.top <= y < rect.bottom) or not hit or \
            user32.GetAncestor(hit, 2) != window.handle:  # GA_ROOT
        raise PcProblem("that button isn't where it can be clicked safely")
    if not in_front(window.handle):
        raise PcProblem("another window came to the front, so I clicked nothing")
    Input, _, MouseInput = input_types()
    user32.SetCursorPos(x, y)
    send([Input(type=0, mi=MouseInput(0, 0, 0, 0x0002, 0, 0)), Input(type=0, mi=MouseInput(0, 0, 0, 0x0004, 0, 0))], window.handle)
    time.sleep(0.15)


def uia(mode: str, window: Window, name: str = "", page: bool = False) -> dict:
    """UI Automation, through Windows' own PowerShell and a fixed script. The window and the name go in as environment
    variables, never into the script's text; the answer is JSON."""
    program = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    env = {**os.environ, "KAIRU_UIA_MODE": mode, "KAIRU_UIA_WINDOW": str(int(window.handle)), "KAIRU_UIA_NAME": name,
           "KAIRU_UIA_PAGE": "1" if page else "0"}
    try:
        done = subprocess.run([str(program), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", UIA_SCRIPT],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=UIA_SECONDS, env=env,
                              creationflags=subprocess.CREATE_NO_WINDOW)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise PcProblem(f"Windows' UI Automation did not answer ({type(error).__name__})") from None
    try:
        answer = json.loads(done.stdout.strip() or "{}")
    except ValueError:
        answer = None
    if not isinstance(answer, dict):
        raise PcProblem(f"I couldn't read {window.app}'s window")
    return answer


UIA_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false  # a page's words in any language, as UTF-8 (15 Nov 2026)
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$AE = [System.Windows.Automation.AutomationElement]
$CT = [System.Windows.Automation.ControlType]
$mode = $env:KAIRU_UIA_MODE
$want = ([string]$env:KAIRU_UIA_NAME).Trim().ToLower() -replace '\s+', ' '
function Say($value) { [Console]::Out.Write((ConvertTo-Json -InputObject $value -Compress -Depth 4)) }
try { $root = $AE::FromHandle([IntPtr][Int64]$env:KAIRU_UIA_WINDOW) } catch { Say @{}; exit 0 }
$kinds = @{}
$kinds[$CT::Button.Id] = 'button'; $kinds[$CT::SplitButton.Id] = 'button'; $kinds[$CT::CheckBox.Id] = 'button'
$kinds[$CT::RadioButton.Id] = 'button'; $kinds[$CT::Hyperlink.Id] = 'link'; $kinds[$CT::Edit.Id] = 'box'
$kinds[$CT::ComboBox.Id] = 'box'; $kinds[$CT::MenuItem.Id] = 'menu'; $kinds[$CT::TabItem.Id] = 'tab'
$kinds[$CT::ListItem.Id] = 'item'; $kinds[$CT::TreeItem.Id] = 'item'; $kinds[$CT::Text.Id] = 'text'
$clickable = @('button', 'link', 'menu', 'tab', 'item')
function Walk($start, $limit) {
  $walker = [System.Windows.Automation.TreeWalker]::ControlViewWalker
  $found = New-Object System.Collections.ArrayList
  $stack = New-Object System.Collections.Stack
  $stack.Push($start)
  $watch = [Diagnostics.Stopwatch]::StartNew()
  while ($stack.Count -gt 0 -and $found.Count -lt $limit -and $watch.ElapsedMilliseconds -lt 5000) {
    $element = $stack.Pop()
    if (-not [object]::ReferenceEquals($element, $start)) { [void]$found.Add($element) }
    $children = New-Object System.Collections.ArrayList
    try {
      $child = $walker.GetFirstChild($element)
      while ($child -ne $null) { [void]$children.Add($child); $child = $walker.GetNextSibling($child) }
    } catch { }
    for ($i = $children.Count - 1; $i -ge 0; $i--) { $stack.Push($children[$i]) }
  }
  return ,$found
}
function Info($element) {
  try {
    $c = $element.Current
    if ($c.IsOffscreen -or -not $c.IsEnabled) { return $null }
    $kind = $kinds[$c.ControlType.Id]
    if (-not $kind) { return $null }
    return @{ kind = $kind; name = (([string]$c.Name).Trim() -replace '\s+', ' '); id = [string]$c.AutomationId; help = [string]$c.HelpText }
  } catch { return $null }
}
function Clickables($start) {
  $list = New-Object System.Collections.ArrayList
  foreach ($element in (Walk $start 3000)) {
    $info = Info $element
    if ($info -and $info.name -and ($clickable -contains $info.kind)) { [void]$list.Add(@($element, $info.name)) }
  }
  return ,$list
}
if ($mode -eq 'focus') {
  try { $root.SetFocus(); Say @{ ok = $true } } catch { Say @{ ok = $false } }
  exit 0
}
if ($mode -eq 'focused') {
  try {
    $focused = $AE::FocusedElement
    $c = $focused.Current
    $inside = $false
    $walker = [System.Windows.Automation.TreeWalker]::ControlViewWalker
    $up = $focused
    for ($i = 0; $i -lt 60 -and $up -ne $null; $i++) {
      if ($up.Current.NativeWindowHandle -eq [Int32][Int64]$env:KAIRU_UIA_WINDOW) { $inside = $true; break }
      $up = $walker.GetParent($up)
    }
    $box = ($c.ControlType.Id -eq $CT::Edit.Id) -or ($c.ControlType.Id -eq $CT::ComboBox.Id)
    $words = ([string]$c.Name + ' ' + [string]$c.AutomationId + ' ' + [string]$c.HelpText).ToLower()
    Say @{ search = ($inside -and $box -and ($words -match 'search|address|url|omnibox')) }
  } catch { Say @{ search = $false } }
  exit 0
}
if ($mode -eq 'read') {
  $seen = New-Object System.Collections.ArrayList
  $texts = 0
  foreach ($element in (Walk $root 2000)) {
    $info = Info $element
    if (-not $info -or -not $info.name) { continue }
    if ($info.kind -eq 'text') { $texts++; if ($texts -gt 40) { continue } }
    $short = $info.name; if ($short.Length -gt 80) { $short = $short.Substring(0, 80) }
    [void]$seen.Add(@($info.kind, $short))
    if ($seen.Count -ge 300) { break }
  }
  Say @{ seen = $seen }
  exit 0
}
if ($mode -eq 'page' -or $mode -eq 'ask') {
  # the web page's own part of a browser window (its Document), never the browser's bars
  $doc = $null
  for ($try = 0; $try -lt 3 -and $doc -eq $null; $try++) {
    $condition = New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty, $CT::Document)
    $doc = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $condition)
    if ($doc -eq $null) { Start-Sleep -Milliseconds 400 }
  }
  if ($doc -eq $null) { Say @{ found = $false }; exit 0 }
  if ($mode -eq 'page') {
    # the words a person would read, top to bottom, on or off the screen: text and links only, as data
    $lines = New-Object System.Collections.ArrayList
    $total = 0
    foreach ($element in (Walk $doc 4000)) {
      try {
        $c = $element.Current
        $id = $c.ControlType.Id
        if ($id -ne $CT::Text.Id -and $id -ne $CT::Hyperlink.Id) { continue }
        $name = (([string]$c.Name).Trim() -replace '\s+', ' ')
        if (-not $name) { continue }
        if ($name.Length -gt 600) { $name = $name.Substring(0, 600) }
        [void]$lines.Add($name)
        $total += $name.Length
        if ($total -gt 30000) { break }
      } catch { }
    }
    Say @{ found = $true; text = $lines }
    exit 0
  }
  # 'ask': put the cursor in the page's question box. A page that asks you to sign in is yours to fill, never Kairu's
  $boxes = New-Object System.Collections.ArrayList
  foreach ($element in (Walk $doc 3000)) {
    $info = Info $element
    if (-not $info -or $info.kind -ne 'box') { continue }
    $words = ($info.name + ' ' + $info.id + ' ' + $info.help).ToLower()
    if ($words -match 'password|passcode|e-?mail|username|user name|phone number|verification code|otp') { Say @{ found = $true; signin = $true }; exit 0 }
    [void]$boxes.Add(@($element, $info.name, $words))
  }
  $pick = $null
  foreach ($box in $boxes) { if ($box[2] -match 'message|ask|prompt|reply|chat|write|talk|help|anything|question') { $pick = $box; break } }
  if ($pick -eq $null -and $boxes.Count -gt 0) { $pick = $boxes[$boxes.Count - 1] }
  if ($pick -eq $null) { Say @{ found = $true; box = $null }; exit 0 }
  try { $pick[0].SetFocus(); Say @{ found = $true; box = $(if ($pick[1]) { $pick[1] } else { 'the question box' }) } } catch { Say @{ found = $true; box = $null } }
  exit 0
}
if ($mode -eq 'search') {
  $start = $root
  if ($env:KAIRU_UIA_PAGE -eq '1') {
    $start = $null
    for ($try = 0; $try -lt 2 -and $start -eq $null; $try++) {
      $condition = New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty, $CT::Document)
      $start = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $condition)
      if ($start -eq $null) { Start-Sleep -Milliseconds 400 }
    }
    if ($start -eq $null) { Say @{ found = $null }; exit 0 }
  }
  foreach ($element in (Walk $start 3000)) {
    $info = Info $element
    if (-not $info -or $info.kind -ne 'box') { continue }
    $words = ($info.name + ' ' + $info.id + ' ' + $info.help).ToLower()
    if ($words -match 'search') {
      try { $element.SetFocus(); Say @{ found = $(if ($info.name) { $info.name } else { 'search' }) }; exit 0 } catch { }
    }
  }
  Say @{ found = $null }
  exit 0
}
if ($mode -eq 'find') {
  $best = $null
  foreach ($pair in (Clickables $root)) {
    $name = $pair[1]
    if ($name.ToLower() -eq $want) { Say @{ found = $name }; exit 0 }
    if ($name.ToLower().Contains($want) -and ($best -eq $null -or $name.Length -lt $best.Length)) { $best = $name }
  }
  Say @{ found = $best }
  exit 0
}
if ($mode -eq 'click') {
  foreach ($pair in (Clickables $root)) {
    if ($pair[1].ToLower() -ne $want) { continue }
    $element = $pair[0]
    $pattern = $null
    if ($element.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$pattern)) { $pattern.Invoke(); Say @{ clicked = 'invoke' }; exit 0 }
    if ($element.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$pattern)) { $pattern.Select(); Say @{ clicked = 'select' }; exit 0 }
    if ($element.TryGetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern, [ref]$pattern)) { $pattern.Toggle(); Say @{ clicked = 'toggle' }; exit 0 }
    if ($element.TryGetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern, [ref]$pattern)) { $pattern.Expand(); Say @{ clicked = 'expand' }; exit 0 }
    $box = $element.Current.BoundingRectangle
    if ($box.IsEmpty) { break }
    Say @{ point = @([int]($box.X + $box.Width / 2), [int]($box.Y + $box.Height / 2)) }
    exit 0
  }
  Say @{}
  exit 0
}
Say @{}
"""


