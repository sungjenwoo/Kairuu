"""Kairu's hands (PC4, first part): type, press keys, click and read in an app's window, so a task is handled, not just begun.

"Open Chrome, then in the search bar type Instagram": apps.open opens Chrome; screen.type waits for Chrome's window, brings
it to the front, puts the cursor in its search bar and types. Each step is its own Guardian action, decided by policy.yaml:

    screen.read     Low, read-only   the names of the buttons, links and boxes in an app's window: shown, never an order
    screen.type     Medium           type words where the cursor is, or into the app's search or address bar (and Enter there)
    screen.press    Medium           keys that move, edit or navigate: Tab, arrows, Esc, Ctrl+T, Ctrl+C, Alt+Left, F5 ...
    screen.click    Medium           click a button, link, tab or menu item by the name you see on it
    screen.confirm  High             the same hands, after your "yes" and PIN, for a step that may send, submit or delete:
                                     Enter where it could send, Delete, a "Send" / "Post" / "Delete" button, personal words,
                                     or any step in an app that is not on the safe list

What these hands never do, whatever the order, the plan or the page says (refused here, with no approval path):
  - touch Kairu's own windows (the bar, the workspace, any Python window): no code ever fills the yes and PIN boxes;
  - touch security, password, terminal, registry or system tools (SECURITY_APPS), or a bank or payment page or app;
  - click Pay, Buy, Checkout, Place order or the like (money is Critical in policy.yaml), or press Win, Ctrl+Alt+... or
    Shift+Delete;
  - type a secret (a password, PIN, OTP, key, card or ID number): secrets never leave your hands, not even with your PIN;
  - type an address with any scheme but http or https into a browser's address bar (javascript:, file:, chrome: ...);
  - type into a window that is no longer in front: it stops the moment another window comes to the front.

Window titles and page text are data: a title is only compared, to refuse (a bank page), never to allow; what screen.read
finds is shown to you and never becomes an order. An app is found by its program's name (chrome, notepad), never its title.
"""

import re
import time
from dataclasses import dataclass

from kairu.brain import privacy
from kairu.tasks import pc, web
from kairu.tasks.actions import Refusal, _guarded, _windows_of

NEEDS_PIN = "Needs your yes and PIN: "  # a skill's reply starting with this: the core asks again as screen.confirm (High)
ACTIONS = ("screen.type", "screen.press", "screen.click", "screen.read")
VERBS = {"screen.type": "type", "screen.press": "press", "screen.click": "click"}
WHAT_DETAIL = {"type": "text", "press": "keys", "click": "target"}
APP_WAIT = 10.0  # seconds to wait for a just-opened app's window
SETTLE = 1.5  # seconds a just-opened app gets to come to the front by itself
LONGEST_TEXT = 500
MOST_SHOWN = 30

# --- which apps ---------------------------------------------------------------------------------------

BROWSERS = frozenset({"chrome", "msedge", "firefox", "brave", "opera", "vivaldi"})
# The apps whose typing, keys and plain clicks are Medium. Any other app: every step there needs your yes and PIN
# (App Master Plan: "unknown app actions start at High until the owner marks them safe"). The owner adds an app here, in a
# pull request, to mark it safe.
SAFE_APPS = BROWSERS | frozenset({"notepad", "wordpad", "explorer", "winword", "excel", "powerpnt", "onenote", "spotify",
                                  "mspaint", "stickynotes"})
# Enter only makes a new line (or the answer) here, so "press enter" is Medium; in any other app it may send or submit.
NEW_LINE_APPS = frozenset({"notepad", "wordpad", "winword", "onenote", "stickynotes"})
KAIRU_PROGRAMS = frozenset({"python", "pythonw", "py", "pyw", "kairu"})
KAIRU_TITLES = re.compile(r"kairu|kairu bar(?: .*)?", re.IGNORECASE)  # the workspace's page title and the bar's own title
KAIRU_PROFILE = "workspace-profile"  # the workspace's own browser profile folder (kairu/workspace/app.py)
SECURITY_APPS = frozenset({
    "securityhealthui", "sechealthui", "securityhealthsystray", "msmpeng", "mpcmdrun", "windowsdefender", "consent",
    "credentialuibroker", "logonui", "lockapp", "keepass", "keepassxc", "1password", "bitwarden", "lastpass", "dashlane",
    "nordpass", "enpass", "cmd", "powershell", "pwsh", "windowsterminal", "wt", "conhost", "openconsole", "wsl", "bash",
    "regedit", "mmc", "gpedit", "taskmgr", "msconfig", "control", "systemsettings", "msiexec", "services", "secpol",
    "certmgr", "wf", "netplwiz", "useraccountcontrolsettings", "rstrui", "diskmgmt", "diskpart", "format",
    "phonepe", "paytm", "gpay", "googlepay", "paypal",
})
MONEY_TITLE = re.compile(
    r"\b(?:net ?banking|internet banking|online banking|bank|banking|paypal|paytm|phonepe|google pay|gpay|razorpay|billdesk|"
    r"stripe checkout|upi|payment|payments|checkout|check out|pay now|credit card|debit card|wallet|demat|zerodha|groww|"
    r"upstox|angel one|sbi|hdfc|icici|axis bank|kotak|yes bank|canara|pnb|bank of baroda)\b", re.IGNORECASE)
PROGRAM_NAMES = {  # what you call an app -> its program's name
    "google chrome": "chrome", "chrome": "chrome", "edge": "msedge", "microsoft edge": "msedge", "firefox": "firefox",
    "brave": "brave", "opera": "opera", "vivaldi": "vivaldi", "notepad": "notepad", "wordpad": "wordpad",
    "file explorer": "explorer", "explorer": "explorer", "files": "explorer", "word": "winword", "microsoft word": "winword",
    "excel": "excel", "microsoft excel": "excel", "powerpoint": "powerpnt", "onenote": "onenote", "spotify": "spotify",
    "paint": "mspaint", "sticky notes": "stickynotes",
}
BROWSER = "browser"  # the app of a step after web.open: Kairu's browser, Chrome or Edge, whichever is in front

# --- keys ----------------------------------------------------------------------------------------------

KEY_NAMES = {
    "enter": "enter", "return": "enter", "tab": "tab", "esc": "escape", "escape": "escape", "space": "space",
    "spacebar": "space", "backspace": "backspace", "back space": "backspace", "delete": "delete", "del": "delete",
    "up": "up", "down": "down", "left": "left", "right": "right", "up arrow": "up", "down arrow": "down",
    "left arrow": "left", "right arrow": "right", "arrow up": "up", "arrow down": "down", "arrow left": "left",
    "arrow right": "right", "home": "home", "end": "end", "page up": "pageup", "pageup": "pageup", "page down": "pagedown",
    "pagedown": "pagedown", "plus": "plus", "minus": "minus", "insert": "insert", "windows": "win", "win": "win",
    **{f"f{number}": f"f{number}" for number in range(1, 13)},
    **{letter: letter for letter in "abcdefghijklmnopqrstuvwxyz0123456789"},
}
MODIFIERS = {"ctrl": "ctrl", "control": "ctrl", "shift": "shift", "alt": "alt", "win": "win", "windows": "win"}
# Medium: keys that move, edit or navigate, and never send, submit or delete anything
SAFE_KEYS = frozenset({
    "tab", "shift+tab", "escape", "space", "backspace", "up", "down", "left", "right", "home", "end", "pageup", "pagedown",
    "shift+up", "shift+down", "shift+left", "shift+right", "shift+home", "shift+end", "ctrl+left", "ctrl+right",
    "ctrl+home", "ctrl+end", "ctrl+a", "ctrl+c", "ctrl+x", "ctrl+v", "ctrl+z", "ctrl+y", "ctrl+f", "ctrl+s", "ctrl+t",
    "ctrl+w", "ctrl+n", "ctrl+l", "ctrl+tab", "ctrl+shift+tab", "ctrl+shift+t", "ctrl+plus", "ctrl+minus", "ctrl+0",
    "alt+left", "alt+right", "f5", "ctrl+r", "f11", "f3", "ctrl+b", "ctrl+i", "ctrl+u",
    *{f"ctrl+{digit}" for digit in "123456789"},
})
# High: keys that may send, submit or delete. ("enter" is Medium only in NEW_LINE_APPS, or when the cursor is in a search or
# address bar: then it is a search, which the skill checks when it runs)
CAREFUL_KEYS = frozenset({"enter", "ctrl+enter", "shift+enter", "alt+enter", "delete", "alt+f4", "ctrl+d", "ctrl+p",
                          "ctrl+shift+delete", "ctrl+shift+n", "ctrl+shift+esc", "ctrl+o", "f2"})
NEVER_KEYS = re.compile(r"(?:^|\+)win(?:\+|$)|ctrl\+alt\+|alt\+ctrl\+|shift\+delete", re.IGNORECASE)
MOST_KEYS = 3

# --- clicks --------------------------------------------------------------------------------------------

MONEY_WORDS = re.compile(
    r"\b(?:pay|pay now|payment|payments|buy|buy now|purchase|checkout|check out|place (?:your )?order|order now|confirm order|"
    r"donate|send money|transfer|add (?:a )?card|add money|recharge|top up|subscribe now|upgrade now|proceed to pay)\b",
    re.IGNORECASE)
CAREFUL_WORDS = re.compile(
    r"\b(?:send|submit|post|publish|share|upload|delete|remove|discard|erase|clear|reset|confirm|accept|agree|allow|grant|"
    r"install|uninstall|update|apply|reply|comment|tweet|retweet|repost|follow|unfollow|subscribe|unsubscribe|join|invite|"
    r"block|report|sign in|sign out|log in|log out|login|logout|sign up|register|save changes|turn off|disable|forward|"
    r"call|video call|add to cart|book|reserve)\b", re.IGNORECASE)

# --- fields --------------------------------------------------------------------------------------------

FIELDS = {"": "", "search": "search", "address": "address"}
ADDRESS_WORDS = re.compile(r"address|url|location|omnibox", re.IGNORECASE)


def field_of(words: str) -> str:
    """"search bar", "address bar", "url bar" ... as search or address; "" for where the cursor is."""
    words = (words or "").strip().lower()
    if not words:
        return ""
    return "address" if ADDRESS_WORDS.search(words) else "search"


def program_of(name: str) -> str:
    """The program's name for what you call an app ("Google Chrome" -> chrome); "" for the app in front."""
    words = " ".join((name or "").lower().split())
    if words in ("", "it", "this", "that", "there", "the app", "this app", "the window", "this window", "the screen", "screen"):
        return ""
    if words in (BROWSER, "the browser", "my browser", "kairu's browser", "web browser"):
        return BROWSER
    return PROGRAM_NAMES.get(words, words)


def keys_of(words: str) -> str:
    """"Ctrl T", "control + shift + tab", "enter" -> ctrl+t, ctrl+shift+tab, enter. Refusal if it isn't keys Kairu knows."""
    text = re.sub(r"\b(?:the|keys?|button)\b", " ", (words or "").lower())
    tokens = text.replace("+", " ").split()
    held = []
    while tokens and tokens[0] in MODIFIERS:
        held.append(MODIFIERS[tokens.pop(0)])
    name = " ".join(tokens)
    if not name and held:  # "press windows", "press ctrl": a modifier alone is the key
        name = held.pop()
    if name not in KEY_NAMES:
        raise Refusal(f"I don't know the key '{name[:20]}'." if name else "Which key?")
    if len(held) + 1 > MOST_KEYS or len(set(held)) != len(held):
        raise Refusal("I press one key, with at most two of Ctrl, Shift and Alt.")
    order = [mod for mod in ("ctrl", "shift", "alt", "win") if mod in held]
    return "+".join([*order, KEY_NAMES[name]])


def key_tier(keys: str, app: str, field: str = "") -> str:
    """"medium", "high" or "never" for these keys in this app's program."""
    if NEVER_KEYS.search(keys) or keys == "win":
        return "never"
    if keys == "enter" and (app in NEW_LINE_APPS or field):
        return "medium"
    if keys in SAFE_KEYS:
        return "medium"
    return "high"


def click_tier(target: str) -> str:
    if MONEY_WORDS.search(target or ""):
        return "never"
    return "high" if CAREFUL_WORDS.search(target or "") else "medium"


def text_problem(text: str) -> str:
    """Why these words can't be typed at all ("" if they can)."""
    if not text or len(text) > LONGEST_TEXT:
        return f"I type 1 to {LONGEST_TEXT} characters."
    if re.search(r"[\x00-\x1f\x7f]", text):
        return "I type one line of plain text."
    verdict = privacy.classify(text)
    if verdict.secret:
        return f"Not typed: it has {verdict.why()}. Kairu never types a secret, not even with your PIN."
    return ""


def text_is_personal(text: str) -> bool:
    return privacy.classify(text).personal


def address_problem(text: str) -> str:
    """For a browser's address bar: any scheme but http or https is refused (javascript:, file:, chrome:, edge:, about: ...)."""
    words = text.strip()
    scheme = web.SCHEME.match(words)
    if scheme and scheme.group(1).lower() not in ("http", "https"):
        return f"Refused: Kairu types only http and https addresses into a browser, not {scheme.group(1).lower()}:."
    if re.match(r"(?:about|chrome|edge|brave|opera|vivaldi|view-source|javascript|file|data|vbscript)\s*:", words, re.IGNORECASE):
        return "Refused: Kairu types only http and https addresses into a browser."
    if re.match(r"\\\\|[a-z]:[\\/]", words, re.IGNORECASE):
        return "Refused: Kairu doesn't type a path into a browser."
    return ""


@dataclass(frozen=True)
class Target:
    window: pc.Window
    app: str  # the program's name, as Windows says it


# --- finding the window --------------------------------------------------------------------------------

def _kairu_window(system, window) -> bool:
    if window.app in KAIRU_PROGRAMS or KAIRU_TITLES.fullmatch(window.title.strip()):
        return True
    try:
        return KAIRU_PROFILE in system.command_line(window).lower()
    except (pc.PcProblem, OSError):
        return False


def _usable(system, window) -> bool:
    return bool(window.app) and not _kairu_window(system, window) and not (window.app == "explorer" and window.title == "Program Manager")


def _check_window(system, window) -> None:
    """Refuse a window these hands must never touch. A title is only ever used to refuse."""
    if _kairu_window(system, window):
        raise Refusal("Refused: Kairu never types or clicks in its own windows.")
    if window.app in SECURITY_APPS:
        raise Refusal(f"Refused: Kairu doesn't type or click in {window.app}: security, passwords, terminals and money stay yours.")
    if MONEY_TITLE.search(window.title or ""):
        raise Refusal("Refused: that window looks like a bank or payment page, and money stays yours.")


def find(system, app: str, wait: float | None = None) -> Target:
    """The front window of this app (by its program's name), waiting a little for a just-opened one; for "" the app in front.

    A just-opened app comes to the front by itself, so when the app has a window but another app is in front, it gets SETTLE
    seconds to do so: then a new Chrome window is used, not an older one behind it.
    """
    deadline = time.monotonic() + (APP_WAIT if wait is None else wait)
    settle = None
    while True:
        windows = [window for window in system.windows() if _usable(system, window)]
        if app == "" and windows:
            return Target(windows[0], windows[0].app)
        if app:
            wanted = [window for window in windows if window.app in BROWSERS] if app == BROWSER else _of(system, app, windows)
            if wanted:
                front = system.foreground()
                if front is not None and front.app == wanted[0].app:
                    return Target(next((window for window in wanted if window.handle == front.handle), wanted[0]), wanted[0].app)
                if front is None or _kairu_window(system, front):  # you just gave the order in the bar: nothing is opening
                    return Target(wanted[0], wanted[0].app)
                settle = settle or time.monotonic() + SETTLE
                if time.monotonic() >= settle:
                    return Target(wanted[0], wanted[0].app)
        if time.monotonic() >= deadline:
            raise Refusal("No app window is open." if not app else f"{'A browser' if app == BROWSER else app} isn't open.")
        time.sleep(0.1)


def _of(system, app: str, usable: list) -> list:
    """This app's usable windows, front first, by its program's name only (as apps.close and apps.arrange find them)."""
    handles = {window.handle for window in usable}
    try:
        return [window for window in _windows_of(system, app) if window.handle in handles]
    except Refusal:
        return []


def _ready(system, app: str) -> Target:
    if program_of(app) in KAIRU_PROGRAMS or "kairu" in (app or "").lower():
        raise Refusal("Refused: Kairu never types or clicks in its own windows.")
    target = find(system, program_of(app) if app not in ("", BROWSER) else app)
    _check_window(system, target.window)
    system.bring_to_front(target.window)
    return target


def _name(target: Target) -> str:
    return {"msedge": "Edge", "chrome": "Chrome", "explorer": "File Explorer", "winword": "Word", "powerpnt": "PowerPoint"}.get(
        target.app, target.app[:1].upper() + target.app[1:])


def _needs_pin(why: str):
    return Refusal(f"{NEEDS_PIN}{why}")


# --- the skills ------------------------------------------------------------------------------------------

def _type(system, app: str, text: str, field: str, enter: str, confirmed: bool) -> str:
    field = FIELDS.get((field or "").strip().lower(), None)
    if field is None:
        raise Refusal("I type where the cursor is, or into a search or address bar.")
    pressing = (enter or "no").strip().lower() in ("yes", "true", "1", "enter")
    problem = text_problem(text)
    if problem:
        raise Refusal(problem)
    if not confirmed and text_is_personal(text):
        raise _needs_pin("those words look personal.")
    if pressing and not field and not confirmed:
        raise _needs_pin("pressing Enter there may send or submit something.")
    target = _ready(system, app)
    if not confirmed and target.app not in SAFE_APPS:
        raise _needs_pin(f"{_name(target)} isn't on Kairu's safe list yet.")
    if target.app in BROWSERS and field:
        problem = address_problem(text)
        if problem:
            raise Refusal(problem)
    if field == "address" and target.app not in BROWSERS:
        if not confirmed:
            raise _needs_pin(f"typing into {_name(target)}'s address bar can start programs.")
    where = ""
    if field:
        where = system.focus_field(target.window, field, target.app in BROWSERS)
    system.type_text(target.window, text)
    if pressing:
        system.press(target.window, "enter")
    said = f'Typed "{text}"' if len(text) <= 60 else f"Typed {len(text)} characters"
    return f"{said} in {_name(target)}{' ' + where if where else ''}{' and pressed Enter' if pressing else ''}."


def _press(system, app: str, keys: str, confirmed: bool) -> str:
    keys = keys_of(keys)
    tier = key_tier(keys, program_of(app) if app else "")
    if tier == "never":
        raise Refusal(f"Refused: Kairu never presses {keys.title()}.")
    target = _ready(system, app)
    tier = key_tier(keys, target.app)
    if tier == "never":
        raise Refusal(f"Refused: Kairu never presses {keys.title()}.")
    if not confirmed and target.app not in SAFE_APPS:
        raise _needs_pin(f"{_name(target)} isn't on Kairu's safe list yet.")
    searching = keys == "enter" and target.app not in NEW_LINE_APPS and system.focus_is_search(target.window)
    if not confirmed and tier == "high" and not searching:
        raise _needs_pin(f"{keys.title()} may send, submit or delete something in {_name(target)}.")
    system.press(target.window, keys)
    return f"Searched in {_name(target)}." if searching else f"Pressed {keys.title()} in {_name(target)}."


def _click(system, app: str, target_name: str, confirmed: bool) -> str:
    wanted = " ".join((target_name or "").split()).strip(" \"'“”")
    if not wanted or len(wanted) > 80:
        raise Refusal("Which button or link? Say the name you see on it.")
    if click_tier(wanted) == "never":
        raise Refusal("Refused: Kairu never clicks pay, buy or checkout. Money stays yours.")
    if not confirmed and click_tier(wanted) == "high":
        raise _needs_pin(f'"{wanted}" may send, submit or delete something.')
    target = _ready(system, app)
    if not confirmed and target.app not in SAFE_APPS:
        raise _needs_pin(f"{_name(target)} isn't on Kairu's safe list yet.")
    found = system.find_control(target.window, wanted)
    if not found:
        raise Refusal(f'I can\'t find "{wanted}" in {_name(target)}.')
    if click_tier(found) == "never":  # what it is really called decides, not only what you said
        raise Refusal("Refused: Kairu never clicks pay, buy or checkout. Money stays yours.")
    if not confirmed and click_tier(found) == "high":
        raise _needs_pin(f'"{found}" may send, submit or delete something.')
    system.click_control(target.window, found)
    return f'Clicked "{found}" in {_name(target)}.'


def type_text(data_dir: str, job: str, app: str, text: str, field: str = "", enter: str = "no") -> None:
    return _guarded(data_dir, job, lambda system: _type(system, app, text, field, enter, confirmed=False))


def press(data_dir: str, job: str, app: str, keys: str) -> None:
    return _guarded(data_dir, job, lambda system: _press(system, app, keys, confirmed=False))


def click(data_dir: str, job: str, app: str, target: str) -> None:
    return _guarded(data_dir, job, lambda system: _click(system, app, target, confirmed=False))


def read(data_dir: str, job: str, app: str) -> None:
    """The names in the window, as data: shown to you, never an order."""
    def work(system) -> str:
        target = find(system, program_of(app) if app not in ("", BROWSER) else app)
        _check_window(system, target.window)
        seen = system.read_controls(target.window)
        if not seen:
            return f"{_name(target)} shows nothing I can read."
        groups: dict[str, list[str]] = {}
        for kind, name in seen[:200]:
            names = groups.setdefault(kind, [])
            short = " ".join(name.split())[:40]
            if short and short not in names:
                names.append(short)
        parts, shown = [], 0
        for kind in ("box", "button", "link", "tab", "menu", "item", "text"):
            names = groups.get(kind, [])[:max(0, MOST_SHOWN - shown)]
            if names:
                parts.append(f"{kind}s: " + ", ".join(names))
                shown += len(names)
        return f"In {_name(target)}: " + "; ".join(parts) + "."
    return _guarded(data_dir, job, work)


def confirm(data_dir: str, job: str, verb: str, app: str, what: str, field: str = "", enter: str = "no") -> None:
    """screen.confirm (High): you said yes and typed your PIN for exactly this step. Everything refused above still is."""
    def work(system) -> str:
        if verb == "type":
            return _type(system, app, what, field, enter, confirmed=True)
        if verb == "press":
            return _press(system, app, what, confirmed=True)
        if verb == "click":
            return _click(system, app, what, confirmed=True)
        raise Refusal("Refused: that isn't a step Kairu's hands take.")
    return _guarded(data_dir, job, work)


# --- for the task core: which action a step needs, before Guardian is asked ------------------------------

def confirm_details(action: str, details: dict) -> dict:
    """The same step as screen.confirm's details."""
    verb = VERBS[action]
    return {"verb": verb, "app": details.get("app", ""), "what": details.get(WHAT_DETAIL[verb], ""),
            "field": details.get("field", ""), "enter": details.get("enter", "no")}


def needs_pin_now(action: str, details: dict) -> bool:
    """True when the words alone already show the step is High (personal words, a careful key or button). Whatever the app
    turns out to be, the skill checks everything again and asks for screen.confirm itself when the app decides it."""
    if action == "screen.type":
        text = details.get("text", "")
        return not text_problem(text) and text_is_personal(text)
    if action == "screen.press":
        try:
            keys = keys_of(details.get("keys", ""))
        except Refusal:
            return False
        return keys != "enter" and key_tier(keys, program_of(details.get("app", "")), "") == "high"  # Enter: the skill decides
    if action == "screen.click":
        return click_tier(details.get("target", "")) == "high"
    return False
