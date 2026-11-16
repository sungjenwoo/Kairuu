"""The team actions (TEAM.md), each a Guardian action run in its own program, like every other.

    team.add     (High)    pair Main Kairu with a Clone: the offer and 6-digit code `kairu device pair` showed on the Clone
    team.remove  (Medium)  forget a Clone: its row and Main Kairu's keys for it
    team.split   (Low)     the brain splits a project brief into tasks for the Clones (a public brief only, as brain.plan)
    team.run     (Medium)  run a project: send each Clone its next order, read what each Clone says, hand work on when the
                           tasks it waited for are done; ends when every task is done or nothing more can go on

None of them approves anything on a Clone: an order is a request there, decided by that Clone's own Guardian. A Clone's
words are data, kept in data/team.db for the team board, never handed to Guardian, a brain or another Clone.
"""

import sys
import time

from kairu.team import peer as peers
from kairu.team.split import NoSplit, instructions, parse
from kairu.team.store import BLOCKED, DONE, SENT, WAITING, TeamError, TeamStore, clean_name

POLL_SECONDS = 3.0
MOST_HOURS = 12  # a run ends by itself after this; start it again to go on
QUIET_SECONDS = 600  # a Clone not heard from this long shows as "not heard from" on the board


def _say(text: str) -> None:
    print(f"team: {text}", file=sys.stderr, flush=True)


# --- team.add / team.remove ---------------------------------------------------------------------------

def add(data_dir: str, relay: str, name: str, offer: str, code: str, share: float = 1.0) -> None:
    store = TeamStore(data_dir)
    try:
        name = clean_name(name)
        if store.clone(name):
            raise TeamError(f"there is already a Clone called {name}")
        peer = peers.Peer(data_dir, name)
        peer.pair(offer.strip(), code.strip())
        store.add_clone(name, peer.device, float(share or 1))
    except (TeamError, RuntimeError, ValueError, OSError) as why:
        _say(f"{name!r} was not added: {why}")
        raise SystemExit(1)
    _say(f"{name} is now a Clone of Main Kairu")


def remove(data_dir: str, name: str) -> None:
    store = TeamStore(data_dir)
    clone = store.clone(name)
    if not clone or not store.remove_clone(clone["name"]):
        _say(f"there is no Clone called {name!r}")
        raise SystemExit(1)
    peers.key_file(data_dir, clone["name"]).unlink(missing_ok=True)
    _say(f"{clone['name']} was removed; unpair Main Kairu on that laptop too (`kairu device remove` there)")


# --- team.split ------------------------------------------------------------------------------------

def split(data_dir: str, brief: str, name: str, deadline: float, ask: str, source: str, brain: dict | None = None) -> None:
    """Ask the brain for a split (the same privacy filter as brain.plan), read it strictly, keep it as a planned project."""
    from kairu.brain.ask import _check, _keep
    from kairu.brain.gateway import ANSWERED, NOT_SENT, Gateway, Result
    _check(ask, source)
    store = TeamStore(data_dir)
    clones = store.clones()
    started = time.time()
    if not clones:
        return _keep(data_dir, ask, source, Result(NOT_SENT, "L3", "No Clones yet: add one with `kairu team add` first."))
    minutes = (deadline - time.time()) / 60 if deadline and deadline > time.time() else None
    result = Gateway(data_dir, brain).plan(brief, source, instructions(clones, minutes), longest=4000)
    if result.status != ANSWERED:
        return _keep(data_dir, ask, source, result)
    try:
        tasks = parse(result.text, clones)
    except NoSplit as why:
        return _keep(data_dir, ask, source, Result(NOT_SENT, "L3", f"The split didn't come out right ({why}). Try again, "
                                                                     "or say the project more simply.", result.provider))
    number = store.add_project(name or brief[:40], brief, deadline or None, tasks)
    lines = [f"Project {number} planned: {len(tasks)} tasks for {len({task['clone'] for task in tasks})} Clones."]
    lines += [f"{index}. {task['title']} → {task['clone']} ({task['minutes']:g} min)" for index, task in enumerate(tasks, 1)]
    lines.append(f"Start it with `kairu team start {number}`.")
    _keep(data_dir, ask, source, Result(ANSWERED, "L3", "\n".join(lines), result.provider, seconds=time.time() - started))


# --- team.run ----------------------------------------------------------------------------------------

def ready(tasks: list[dict]) -> list[dict]:
    done = {task["number"] for task in tasks if task["state"] == DONE}
    return [task for task in tasks if task["state"] == WAITING and set(task["after"]) <= done]


def stalled(tasks: list[dict]) -> bool:
    return not any(task["state"] == SENT for task in tasks) and not ready(tasks)


class Runner:
    def __init__(self, data_dir: str, project: int, clock=time.time, sleep=time.sleep, make_peer=None):
        self.data_dir, self.project, self.clock, self.sleep = data_dir, int(project), clock, sleep
        self.store = TeamStore(data_dir)
        self.make_peer = make_peer or (lambda name: peers.Peer(data_dir, name))
        self.peers = {}

    def peer(self, name: str):
        if name not in self.peers:
            self.peers[name] = self.make_peer(name)
        return self.peers[name]

    def begin(self) -> None:
        project = self.store.project(self.project)
        if project is None:
            raise TeamError(f"there is no project {self.project}")
        if project["state"] == "done":
            raise TeamError(f"project {self.project} is already done")
        clones = {clone["name"] for clone in self.store.clones()}
        for task in self.store.tasks(self.project):
            if task["clone"] not in clones:
                raise TeamError(f"task {task['number']} is for {task['clone']}, who is not a Clone any more")
            if task["state"] == BLOCKED:  # starting again tries a stuck task once more, from the order that stopped
                self.store.set_task(self.project, task["number"], state=WAITING, last="Trying again.")
        self.store.set_project(self.project, state="running", started=project["started"] or self.clock(), ended=None)

    def hand_out(self) -> None:
        """Each Clone with nothing running gets the next order of its first task that is ready."""
        tasks = self.store.tasks(self.project)
        busy = {task["clone"] for task in tasks if task["state"] == SENT}
        for task in ready(tasks):
            if task["clone"] in busy:
                continue
            order = task["orders"][task["step"]]
            self.peer(task["clone"]).send_order(self.project, task["number"], task["step"] + 1, order)
            self.store.set_task(self.project, task["number"], state=SENT, sent=self.clock(),
                                started=task["started"] or self.clock(), last=f"Sent: {order}")
            busy.add(task["clone"])

    def listen(self) -> None:
        for clone in self.store.clones():
            try:
                news, newest = self.peer(clone["name"]).news(clone["since"])
            except OSError as error:
                _say(f"{clone['name']}: the Gate can't be reached ({type(error).__name__}); trying again")
                continue
            if news:
                self.store.heard(clone["name"], newest, self.clock())
            elif newest > clone["since"]:
                self.store.heard(clone["name"], newest, clone["seen"] or 0)
            for message in news:
                if message.get("type") == "report":
                    self.take(clone["name"], message.get("body", ""))

    def take(self, clone: str, body: str) -> None:
        tasks = {task["number"]: task for task in self.store.tasks(self.project)}
        ref, finished, words = peers.read_report(body)
        if ref is None or ref[0] != self.project:
            running = [task for task in tasks.values() if task["clone"] == clone and task["state"] == SENT]
            if running and words and ref is None:  # "Your mission reached the PC", or a step waiting for a PIN there
                self.store.set_task(self.project, running[0]["number"], last=words)
            return
        task = tasks.get(ref[1])
        if task is None or task["clone"] != clone or task["state"] != SENT or ref[2] != task["step"] + 1:
            return  # an old step, or not this Clone's: never trusted to move a task
        if not finished:
            self.store.set_task(self.project, task["number"], last=words)
            return
        self.store.log_result(self.project, task["number"], words)
        if peers.failed(words):
            self.store.set_task(self.project, task["number"], state=BLOCKED, last=words or "It stopped.")
            return
        step = task["step"] + 1
        if step >= len(task["orders"]):
            self.store.set_task(self.project, task["number"], state=DONE, step=step, finished=self.clock(), last=words or "Done.")
        else:
            self.store.set_task(self.project, task["number"], state=WAITING, step=step, last=words or "Done.")

    def run(self) -> str:
        self.begin()
        until = self.clock() + MOST_HOURS * 3600
        while self.clock() < until:
            self.hand_out()
            self.listen()
            tasks = self.store.tasks(self.project)
            if all(task["state"] == DONE for task in tasks):
                self.store.set_project(self.project, state="done", ended=self.clock())
                return "done"
            if stalled(tasks):
                self.store.set_project(self.project, state="stuck")
                return "stuck"
            self.sleep(POLL_SECONDS)
        self.store.set_project(self.project, state="paused")
        return "paused"


def run(data_dir: str, relay: str, project: float) -> None:
    try:
        ended = Runner(data_dir, int(project)).run()
    except TeamError as why:
        _say(str(why))
        raise SystemExit(1)
    _say(f"project {int(project)}: {ended}")
