"""The small protection actions Guardian runs for you, each with exactly the details you gave and nothing else.

    protect.pause / protect.resume   one source (gmail, deadlines) or all
    alerts.dismiss                   mark an alert done, or a false alarm (kept as your report, never a rule change)
    deadline.add / deadline.remove   your own deadlines

They only change Kairu's own notes in data/protection.db. Each ends with exit code 1, and a reason
on Guardian's log, when there is nothing to change.
"""

import sys
from datetime import datetime

from kairu.protect.store import ProtectStore

SOURCES = ("all", "gmail", "deadlines")
LONGEST_TITLE = 200


def pause(data_dir: str, source: str) -> None:
    store = _store(data_dir)
    _check_source(source)
    store.set_setting(f"paused:{source}", "1")


def resume(data_dir: str, source: str) -> None:
    store = _store(data_dir)
    _check_source(source)
    if source == "all":
        for name in SOURCES:
            store.set_setting(f"paused:{name}", None)
    else:
        store.set_setting(f"paused:{source}", None)


def dismiss(data_dir: str, alert: float, false_alarm: bool = False) -> None:
    if alert != int(alert) or alert < 1:
        _fail(f"alert must be a whole number, not {alert}")
    if not _store(data_dir).close_alert(int(alert), false_alarm):
        _fail(f"there is no open alert {int(alert)}")


def add_deadline(data_dir: str, title: str, due: str, note: str = "") -> None:
    title = " ".join(title.split())
    if not title or len(title) > LONGEST_TITLE:
        _fail(f"a deadline needs a title of 1 to {LONGEST_TITLE} characters")
    try:
        when = datetime.fromisoformat(due)
    except ValueError:
        _fail(f"due must be a date and time like 2026-11-05T18:00+05:30, not {due!r}")
    if when.tzinfo is None:
        _fail("due must say its time zone, like 2026-11-05T18:00+05:30")
    _store(data_dir).add_deadline(title, when, "you", None, " ".join(note.split())[:LONGEST_TITLE])


def remove_deadline(data_dir: str, deadline: float) -> None:
    if deadline != int(deadline) or deadline < 1:
        _fail(f"deadline must be a whole number, not {deadline}")
    if not _store(data_dir).remove_deadline(int(deadline)):
        _fail(f"there is no open deadline {int(deadline)}")


def _store(data_dir: str) -> ProtectStore:
    return ProtectStore(data_dir)


def _check_source(source: str) -> None:
    if source not in SOURCES:
        _fail(f"source must be one of {', '.join(SOURCES)}")


def _fail(why: str):
    print(f"kairu: {why}", file=sys.stderr)
    raise SystemExit(1)
