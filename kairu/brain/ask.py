"""brain.ask and brain.send_private: the Model Gateway as Guardian actions, one question each.

Guardian runs each in its own process inside its Job Object, like any action, so Ctrl+Alt+K, the tray's
STOP and `kairu stop` end a question within a second, network call and all. Its details are the
question, a random answer id (`ask`) and where it came from (`source`: pc, a paired device's id, or
mission:N); the brain's settings come from Guardian's own config.yaml (`brain`), never from a request.
Guardian's audit log keeps only a hash of the details (policy.yaml: private), never the question.

The answer goes into data/brain.db under its id, for whoever asked to read once (`kairu ask`, Guardian for
your phone, a mission); then it is deleted. Exit code 0 whenever there is an answer to read, even "not
sent"; 1 (with the reason on Guardian's log) only when something went wrong.
"""

import re
import sys
import time

from kairu.brain.gateway import Gateway, Result
from kairu.brain.store import Answer, BrainStore

ASK_ID = re.compile(r"[0-9a-f]{16}")
SOURCE = re.compile(r"pc|dev-[0-9a-f]{16}|mission:[1-9]\d{0,8}")


def main(data_dir: str, question: str, ask: str, source: str, brain: dict | None = None) -> None:
    _check(ask, source)
    _keep(data_dir, ask, source, Gateway(data_dir, brain).ask(question, source))


def private(data_dir: str, question: str, provider: str, ask: str, source: str, brain: dict | None = None) -> None:
    _check(ask, source)
    _keep(data_dir, ask, source, Gateway(data_dir, brain).send_private(question, provider, source))


def _check(ask: str, source: str) -> None:
    if not ASK_ID.fullmatch(ask) or not SOURCE.fullmatch(source):
        print("brain: an answer id is 16 hex digits, and a source is pc, a device id or mission:N", file=sys.stderr)
        raise SystemExit(1)


def _keep(data_dir: str, ask: str, source: str, result: Result) -> None:
    BrainStore(data_dir).put_answer(Answer(ask, time.time(), source, result.status, result.level, result.provider,
                                           result.text, result.note, result.reasons, round(result.seconds, 3)))
