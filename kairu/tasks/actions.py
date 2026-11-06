"""The PC skills, as Guardian actions: Guardian decided before any of this runs, and each runs in its own process.

Each takes a random job id and leaves one short line for whoever asked (data/tasks.db). Exit code 0 whenever there is
something to say, even "I can't find that". Window titles, file names and app names are data: they are only shown, or
compared with the name you typed. Guardian's audit log keeps only a hash of the details (policy.yaml: private).
"""

import re
import sys

from kairu.tasks import fence, pc
from kairu.tasks.store import TaskStore
from kairu.worker import FAILED, REFUSED

JOB = re.compile(r"[0-9a-f]{16}")
MOST_SHOWN = 8
NOT_CONTROLLED = re.compile(r"\b(?:windows security|defender|firewall|antivirus|anti-virus|credential|password)\b", re.IGNORECASE)
NOT_AN_APP = re.compile(r"\b(?:uninstall|read ?me|help|website|documentation|license|licence|release notes|manual|support)\b", re.IGNORECASE)
STEP = 10


def _say(data_dir: str, job: str, ok: bool, text: str) -> None:
    if not JOB.fullmatch(job):
        print("tasks: a job id is 16 hex digits", file=sys.stderr)
        raise SystemExit(1)
    TaskStore(data_dir).put_reply(job, ok, text)


def _guarded(data_dir: str, job: str, work):
    """Run the skill and say what came of it. Only a short label ever comes from a failure.

    A refusal ends as REFUSED and a failure as FAILED (kairu/worker.py), so Guardian's audit log tells them from a finish.
    """
    try:
        _say(data_dir, job, True, work(pc.backend()))
    except pc.PcProblem as problem:
        _say(data_dir, job, False, f"{str(problem)[:1].upper()}{str(problem)[1:]}.")
        return FAILED
    except pc.NotOnThisSystem as problem:
        _say(data_dir, job, False, f"{str(problem)[:1].upper()}{str(problem)[1:]}.")
        return REFUSED
    except Refusal as refusal:
        _say(data_dir, job, False, str(refusal))
        return REFUSED
    return None


class Refusal(Exception):
    """The skill will not do this. Its text is what to tell you."""


# --- what's open -------------------------------------------------------------------------------------

def list_open(data_dir: str, job: str) -> None:
    def work(system) -> str:
        shown: dict[str, str] = {}
        for window in system.windows():
            shown.setdefault(window.app or "an app", window.title)
        if not shown:
            return "No app windows are open."
        names = [f"{app} ({_short(title)})" for app, title in list(shown.items())[:MOST_SHOWN]]
        more = len(shown) - MOST_SHOWN
        return "Open: " + ", ".join(names) + (f", and {more} more." if more > 0 else ".")
    return _guarded(data_dir, job, work)


def _short(title: str, most: int = 28) -> str:
    title = " ".join(title.split())
    return title if len(title) <= most else title[:most - 1].rstrip() + "…"


# --- files, inside your work folder ------------------------------------------------------------------

def rename(data_dir: str, job: str, old: str, new: str, work_folder: str) -> None:
    def work(_) -> str:
        folder = fence.work_folder(work_folder)
        try:
            was, now = fence.rename(folder, old, new)
        except (fence.OutsideFolder, FileExistsError) as problem:  # the fence, or a name that is taken: Kairu refuses
            raise Refusal(f"Refused: {problem}.") from None
        except FileNotFoundError as problem:
            raise Refusal(f"Not renamed: {problem}.") from None
        except OSError as error:
            raise Refusal(f"Not renamed: Windows refused it ({type(error).__name__}).") from None
        TaskStore(data_dir).remember("rename", {"old": was, "new": now})
        return f"Renamed {was} to {now}."
    return _guarded(data_dir, job, work)


def undo(data_dir: str, job: str, work_folder: str) -> None:
    def work(_) -> str:
        store = TaskStore(data_dir)
        entry = store.newest_undo()
        if entry is None:
            return "Nothing to undo."
        store.forget_undo(entry.id)  # also when it cannot be undone any more: the next undo goes on to the one before
        if entry.kind != "rename":
            raise Refusal("That change can't be undone.")
        try:
            fence.rename(fence.work_folder(work_folder), entry.detail["new"], entry.detail["old"])
        except (fence.OutsideFolder, FileExistsError) as problem:
            raise Refusal(f"Refused to undo the rename of {entry.detail['old']}: {problem}.") from None
        except FileNotFoundError as problem:
            raise Refusal(f"I couldn't undo the rename of {entry.detail['old']}: {problem}.") from None
        except OSError as error:
            raise Refusal(f"I couldn't undo the rename of {entry.detail['old']} ({type(error).__name__}).") from None
        return f"Undone: {entry.detail['new']} is {entry.detail['old']} again."
    return _guarded(data_dir, job, work)


# --- apps and windows --------------------------------------------------------------------------------

def choose_app(name: str, apps: dict[str, str]) -> str:
    """Where the app with this name is. Only names from the Start Menu and App Paths: a name never becomes a path."""
    wanted = " ".join(name.lower().split())
    usable = {key: path for key, path in apps.items() if not NOT_AN_APP.search(key)}
    for key, path in usable.items():
        if key.lower() == wanted:
            return path
    fits = {key: path for key, path in usable.items() if re.search(rf"\b{re.escape(wanted)}\b", key.lower())}
    if len(set(fits.values())) == 1:
        return next(iter(fits.values()))
    if fits:
        raise Refusal(f"Which one: {', '.join(sorted(fits)[:4])}?")
    raise Refusal(f"I can't find an app called {name} on this PC.")


def open_app(data_dir: str, job: str, name: str) -> None:
    def work(system) -> str:
        if NOT_CONTROLLED.search(name):
            raise Refusal(f"Kairu doesn't open {name}: security settings stay yours.")
        system.launch(choose_app(name, system.apps()))
        return f"Opened {name}."
    return _guarded(data_dir, job, work)


def _windows_of(system, name: str) -> list:
    """The windows of this app, by its program's name only. A title is a page's or a file's words, so it never decides."""
    wanted = re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()
    squeezed = wanted.replace(" ", "")
    windows = [window for window in system.windows() if window.app]
    for test in (lambda app: app == squeezed,
                 lambda app: app in wanted.split(),
                 lambda app: len(squeezed) >= 3 and squeezed in app):
        found = [window for window in windows if test(window.app)]
        if found:
            return found
    raise Refusal(f"{name} isn't open.")


def close_app(data_dir: str, job: str, name: str) -> None:
    def work(system) -> str:
        results = [system.close(window) for window in _windows_of(system, name)]
        if all(results):
            return f"Closed {name}."
        return f"I asked {name} to close; it may be asking you to save something."
    return _guarded(data_dir, job, work)


ARRANGE_WORDS = {"left": "left", "right": "right", "maximize": "maximize", "maximise": "maximize", "minimize": "minimize",
                 "minimise": "minimize", "front": "front"}
ARRANGED = {"left": "on the left half", "right": "on the right half", "maximize": "maximized", "minimize": "minimized",
            "front": "in front"}


def arrange_app(data_dir: str, job: str, name: str, how: str) -> None:
    def work(system) -> str:
        wanted = ARRANGE_WORDS.get(how.lower())
        if wanted is None:
            raise Refusal("I can only put a window on the left or right half, maximize, minimize or bring it to the front.")
        system.arrange(_windows_of(system, name)[0], wanted)
        return f"{name} is {ARRANGED[wanted]}."
    return _guarded(data_dir, job, work)


# --- sound and the screen ----------------------------------------------------------------------------

def _level(setting: str, current: int) -> int:
    word = setting.strip().lower()
    if word == "up":
        return min(100, current + STEP)
    if word == "down":
        return max(0, current - STEP)
    if word.isdigit() and int(word) <= 100:
        return int(word)
    raise Refusal("A level is 0 to 100, up or down.")


def volume(data_dir: str, job: str, setting: str) -> None:
    def work(system) -> str:
        word = setting.strip().lower()
        if word in ("mute", "unmute"):
            system.set_volume(muted=word == "mute")
            return "Muted." if word == "mute" else "Sound is back on."
        current = system.volume()[0] if word in ("up", "down") else 0
        level = _level(word, current)
        system.set_volume(level=level)
        return f"Volume {level}."
    return _guarded(data_dir, job, work)


def brightness(data_dir: str, job: str, setting: str) -> None:
    def work(system) -> str:
        word = setting.strip().lower()
        current = system.brightness() if word in ("up", "down") else 0
        level = _level(word, current)
        system.set_brightness(level)
        return f"Brightness {level}."
    return _guarded(data_dir, job, work)


def wifi(data_dir: str, job: str, setting: str) -> None:
    def work(system) -> str:
        word = setting.strip().lower()
        if word not in ("on", "off"):
            raise Refusal("Wi-Fi is on or off.")
        system.set_wifi(word == "on")
        return "Wi-Fi is on." if word == "on" else "Wi-Fi is off. Your phone can't reach this PC until it's on again."
    return _guarded(data_dir, job, work)


# --- status and power --------------------------------------------------------------------------------

def status(data_dir: str, job: str) -> None:
    def work(system) -> str:
        state = system.status()
        battery = "" if state.battery_percent is None else (
            f" Battery {state.battery_percent}%{', charging' if state.charging else ''}.")
        top = ", ".join(f"{name} {size} MB" for name, size in state.top)
        return (f"Free RAM {state.free_gb:.1f} of {state.total_gb:.1f} GB.{battery} CPU {state.cpu_percent}%."
                + (f" Most memory: {top}." if top else ""))
    return _guarded(data_dir, job, work)


def lock(data_dir: str, job: str) -> None:
    def work(system) -> str:
        system.lock()
        return "Locked."
    return _guarded(data_dir, job, work)


def sleep(data_dir: str, job: str) -> None:
    def work(system) -> str:
        system.sleep()
        return "Going to sleep."
    return _guarded(data_dir, job, work)


def restart(data_dir: str, job: str) -> None:
    def work(system) -> str:
        system.restart()
        return "Restarting in 5 seconds."
    return _guarded(data_dir, job, work)


def shutdown(data_dir: str, job: str) -> None:
    def work(system) -> str:
        system.shutdown()
        return "Shutting down in 5 seconds."
    return _guarded(data_dir, job, work)
