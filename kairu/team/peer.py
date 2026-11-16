"""Main Kairu's side of the Link to one Clone (TEAM.md).

Towards a Clone, Main Kairu is a paired device, exactly like your phone: the Clone's own Guardian paired it with a 6-digit
code typed at the Clone (`kairu device pair` there), so every order Main Kairu sends is only a request that the Clone's
Guardian decides, step by step, with "yes" and that laptop's PIN for anything High. Main Kairu holds no approval for a
Clone and can't send one.

The crypto and the relay calls are kairu/link/testclient.py's (standard library only), so the `kairu` command and the
Guardian program never load PyNaCl. Its keys are in data/team/<name>.json, readable by you only.
"""

import json
import re
import time
import urllib.request
from pathlib import Path

from kairu.link import testclient

ORDER = "task.order"
TAG = re.compile(r"\[K(\d{1,6})\.(\d{1,2})\.(\d{1,2})(?: (finished))?\] ?")


def key_file(data_dir, name: str) -> Path:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "clone"
    return Path(data_dir) / "team" / f"{slug}.json"


def tag(project: int, task: int, step: int) -> str:
    return f"[K{project}.{task}.{step}]"


class Peer:
    def __init__(self, data_dir, name: str):
        self.name = name
        self.phone = testclient.Phone(key_file(data_dir, name))

    @property
    def device(self) -> str:
        return self.phone.id

    def pair(self, offer: str, code: str, wait: float = 90) -> dict:
        try:
            return self.phone.pair(offer, code, name="Main Kairu", wait=wait)
        except SystemExit as why:  # testclient's command-line way of saying no
            raise RuntimeError(str(why)) from None

    def send_order(self, project: int, task: int, step: int, order: str) -> None:
        """One order of one task, as a D4 mission (it may wait in the Gate while the Clone's PC is off)."""
        body = json.dumps({"action": ORDER, "details": {"order": f"{tag(project, task, step)} {order}"}}, separators=(",", ":"))
        self.phone.send("mission", body, "Low")

    def news(self, since: int) -> tuple[list[dict], int]:
        """What the Clone said since `since` (a Gate time), read once, and the time to read from next."""
        state = self.phone.state
        if not state.get("topic"):
            return [], since
        url = f"{state['relay']}/{state['topic']}/json?since={max(since - 1, 0) or 'all'}&poll=1"
        request = urllib.request.Request(url, headers={"User-Agent": "kairu-team/1"})
        got, newest = [], since
        with urllib.request.urlopen(request, timeout=20) as response:
            for line in response:
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get("event") != "message":
                    continue
                newest = max(newest, int(event.get("time", 0)))
                try:
                    if json.loads(event["message"]).get("from") == self.phone.id:
                        continue  # Main Kairu's own order
                    got.append(self.phone.open(event["message"], event.get("time")))
                except (ValueError, KeyError, TypeError):
                    continue  # read before (a replay), or not from this Clone: never trusted
        return got, newest


def read_report(body: str) -> tuple[tuple[int, int, int] | None, bool, str]:
    """A Clone's report: which task step it is about (from its tag, if any), whether that step finished, and the words."""
    found = TAG.match(body or "")
    if not found:
        return None, False, (body or "").strip()
    return (int(found.group(1)), int(found.group(2)), int(found.group(3))), bool(found.group(4)), body[found.end():].strip()


FAILED = re.compile(r"^(?:refused|not done|guardian refused|stopped|i can'?t|sorry|that didn'?t work|not approved)"
                    r"|nothing ran|did not start|didn'?t start|isn'?t allowed|was refused", re.I)


def failed(words: str) -> bool:
    return bool(FAILED.search(words or ""))


def now() -> float:
    return time.time()
