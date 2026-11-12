"""The task core: one task system for every way in. Typed now; voice and the phone call the same handle().

    handle(order) understands an order as a task, a list of steps, and runs them in order. Each step is one policy action
    with its details, and goes to Guardian with GuardianClient.run. This code never runs anything itself, never decides,
    and holds no approval of its own: Low and Medium run, High waits for "yes" and your PIN through the `approver` the way
    in gives it, Critical is refused and an unknown action is denied, all by Guardian.

Understanding is rules first (kairu/tasks/skills.py): an exact order is a skill; several in one line run in order, and the
first that does not get done ends the task. Between steps the core asks Guardian whether a stop came (Ctrl+Alt+K, the bar's
Stop, "Kairu, stop"): if so, the rest of the task never runs.

A free-form PC order the rules don't know (Sprint Day 4): if it is about files, folders or the web, the brain may map it to
Kairu's KNOWN skills (brain.plan, kairu/tasks/plan.py). The plan is shown to you before anything runs, and runs only after
your "yes"; if a step is High, the card asks once for "yes" and your PIN, before any step runs. Guardian still decides each
step. Other free-form PC orders, such as "tidy my desktop", get "I can't do that yet". Anything else goes to brain.ask, which
has its own privacy filter and uses web research when it needs fresh facts. What a window, file or page says never reaches
this code as an order: only what you said does.
"""

import json
import os
import re
import secrets
import time
from pathlib import Path
from dataclasses import dataclass, field

from kairu import channel, policy
from kairu.brain import privacy, router
from kairu.brain.store import BrainStore
from kairu.client import GuardianClient
from kairu.guardian import Action, Refused, Verdict
from kairu.tasks import fence
from kairu.tasks import plan as planner
from kairu.tasks import skills as skill_list
from kairu.tasks.store import TaskStore

STEP_SECONDS = 30
ANSWER_SECONDS = 150  # a question: the search, the reads and the AI, providers switching included
POLL_SECONDS = 0.05
CANT = "I can't do that yet."
NOT_RUNNING = "Guardian is not running."
PERSONAL_SEARCH = "Not searched yet: "  # kairu/tasks/actions.py starts a personal search's refusal with this
JOINS = re.compile(r"\s*(?:,|;|\band then\b|\bthen\b|\band\b)\s*", re.IGNORECASE)
POLITE = re.compile(router.POLITE.pattern, re.IGNORECASE)
A_PC_ORDER = re.compile(r"(?:open|close|quit|start|launch|run|stop|kill|tidy|clean|clear|move|copy|paste|cut|delete|remove|rename|make|create|"
                        r"set|change|turn|switch|put|install|uninstall|update|download|upload|save|print|play|pause|click|press|type|scroll|"
                        r"minimi[sz]e|maximi[sz]e|arrange|organi[sz]e|sort|zip|unzip|send|fill|submit|go|bring|take|show|hide|lock|unlock)\b",
                        re.IGNORECASE)
PLAN_WORDS = re.compile(r"\b(?:files?|folders?|pdfs?|docs?|documents?|images?|photos?|pictures?|screenshots?|videos?|songs?|music|"
                        r"spreadsheets?|slides?|txt|kairu-files|work folder|websites?|site|web|browser|google|youtube|github|"
                        r"search)\b", re.IGNORECASE)
NOT_FOR_A_PLAN = re.compile(r"[\\/:%$`&|<>]")  # a path, a variable or a command line is never sent to be planned
BROWSERS = re.compile(r"(?:google )?chrome|(?:microsoft )?edge|(?:the |my )?(?:web )?browser", re.IGNORECASE)
# The names the core checks with the work folder's fence before it asks Guardian anything, so a name outside it is refused at
# once, with no PIN card. The skill's own fence, inside Guardian's action, still checks every name again. files.rename keeps
# Sprint Day 1's way (refused by the skill, recorded by Guardian as "refused"): it is Medium, so it never asks for a PIN.
FENCED = {"files.delete": ("name",), "files.move": ("name", "to"), "files.write": ("name",), "files.open": ("name",),
          "files.show": ("name",)}
# The names a step works on, for a window that shows a mission's files (the workspace, W2): from the step's own details, never
# from the disk. (action: (detail, what happened to it when the step is done))
FILES_OF = {"files.write": (("name", "made"),), "files.open": (("name", "opened"),), "files.show": (("name", "shown"),),
            "files.rename": (("new", "renamed"),), "files.move": (("to", "moved into"),), "files.delete": (("name", "recycled"),)}
SEARCH_THEN = re.compile(r"(?:search|look up|google)(?: for)? (?P<query>.+)", re.IGNORECASE)


@dataclass(frozen=True)
class Step:
    action: str
    details: dict = field(default_factory=dict)
    warning: str = ""


@dataclass(frozen=True)
class Task:
    steps: tuple[Step, ...] = ()
    question: str = ""  # for brain.ask
    says: str = ""  # nothing to run: this is the answer
    plan: str = ""  # a free-form order the brain may map to known skills; `says` is the answer if it can't


def tidy(order: str) -> str:
    """The order without "Kairu, please" in front and punctuation at the end, in your own capitals (file names keep theirs)."""
    text = " ".join(order.split()).strip(" .!?,;:")
    text = POLITE.sub("", text, count=1).strip(" .!?,;:")
    return re.sub(r"\s+please$", "", text, flags=re.IGNORECASE)


def _step(found) -> Step:
    skill, details = found
    warned = skill.warning and all(details.get(key) == value for key, value in skill.warn_when.items())
    return Step(skill.action, details, skill.warning if warned else "")


def _after_a_browser(found: list, part: str, skills):
    """"open Chrome and search the weather": a search said right after opening a browser is a search in Kairu's browser."""
    opened = found[-1] if found else None
    if not opened or not ((opened[0].action == "apps.open" and BROWSERS.fullmatch(opened[1].get("name", "")))
                          or opened[0].action in ("web.open", "web.search")):
        return None
    said = SEARCH_THEN.fullmatch(part)
    search = next((skill for skill in skills if skill.action == "web.search"), None)
    return (search, {"query": said["query"].strip()}) if said and search else None


def understand(order: str, skills) -> Task:
    """What this order means. Rules only: the same words always give the same task."""
    text = tidy(order)
    if not text:
        return Task(says="")
    if skill_list.NOT_YET.fullmatch(text):
        return Task(says="Bluetooth: not yet.")
    whole = skill_list.match(skills, text)
    parts = [part for part in JOINS.split(text) if part]
    if len(parts) > 1 and not (whole and whole[0].action == "files.rename"):
        several: list = []
        for part in parts:
            found = skill_list.match(skills, part) or _after_a_browser(several, part, skills)
            several.append(found)
            if not found:
                break
        if all(several) and len(several) == len(parts):
            return Task(tuple(_step(found) for found in several))
    if whole:
        return Task((_step(whole),))
    route = router.route(order)
    if route.kind == "cloud" and A_PC_ORDER.match(text) and not order.rstrip().endswith("?"):
        if PLAN_WORDS.search(text) and not NOT_FOR_A_PLAN.search(text):
            return Task(says=CANT, plan=text)
        return Task(says=CANT)
    return Task(question=order.strip())  # L0 rules, requests Guardian answers by its tier, L4, and everything said to the brain


def _refuse_nothing(decision) -> None:
    return None


def _no(text: str) -> bool:
    return False


class TaskCore:
    """One per way in. approver(decision) -> an Approval or None; confirmer(text) -> True to go on;
    plan_approver(decision, plan_text) -> an Approval or None: the card for a plan with a High step (by default, `approver`).

    Without them nothing High is approved, nothing that warns goes on, and no plan runs: the safe answer is always "not done".
    progress(event) is told what happens, for a window that shows it (the workspace, WORKSPACE.md): {"kind": "steps",
    "steps": [...]} before a task's steps run, {"kind": "step", "number": n, "state": "running" | "done" | "not done",
    "text": ...} for each one, and {"kind": "thinking"} before a question or a plan goes to the brain. It only hears: what it
    does or raises never changes what runs, and it is never asked anything.
    """

    def __init__(self, cfg, client=None, approver=_refuse_nothing, confirmer=_no, source: str = "pc", poll: float = POLL_SECONDS,
                 plan_approver=None, progress=None):
        self.cfg, self.source, self.poll = cfg, source, poll
        self.client = client or GuardianClient(cfg)
        self.approver, self.confirmer = approver, confirmer
        self.progress = progress
        self.plan_approver = plan_approver or (lambda decision, text: self.approver(decision))
        self.skills, self.refused = skill_list.check(skill_list.SKILLS, policy.load(cfg.policy_path).rules)

    def handle(self, order: str) -> str:
        """The one function for every way in: an order, and one short line back."""
        try:
            state = self.client.status()
        except channel.ChannelError:
            return NOT_RUNNING
        if state.get("mode") == "safe":
            return f"Safe Mode ({state.get('safe_reason')}): nothing runs until you resume with `kairu resume`."
        task = understand(order, self.skills)
        if task.plan:
            return self._plan(task.plan)
        if task.says or not (task.steps or task.question):
            return task.says
        return self._ask(task.question) if task.question else self._run_steps(task.steps)

    def _tell(self, event: dict) -> None:
        if self.progress is None:
            return
        try:
            self.progress(event)
        except Exception:  # a window that shows the steps never changes what runs
            pass

    # --- skills ------------------------------------------------------------------------------------

    def _stopped(self) -> bool:
        """A stop came (Safe Mode), or Guardian is gone: the rest of a task never runs."""
        try:
            return self.client.status().get("mode") == "safe"
        except channel.ChannelError:
            return True

    def _run_steps(self, steps: tuple[Step, ...], ready: dict | None = None) -> str:
        """ready: {step number: (job id, approval)} for steps already decided, as in a plan whose card you answered."""
        said = []
        self._tell({"kind": "steps", "steps": [{"action": step.action, "label": label(step), "files": files_of(step)}
                                                for step in steps]})
        for number, step in enumerate(steps):
            left = len(steps) - number
            if number and self._stopped():
                said.append(f"Stopped: the other {left} weren't done." if left > 1 else "Stopped: the last one wasn't done.")
                break
            job, granted = (ready or {}).get(number, (None, None))
            self._tell({"kind": "step", "number": number + 1, "state": "running", "text": ""})
            done, text = self._run_step(step, job, granted)
            self._tell({"kind": "step", "number": number + 1, "state": "done" if done else "not done", "text": text})
            said.append(text)
            if not done:
                left -= 1
                if left:
                    said.append(f"So I did not do the other {left}." if left > 1 else "So I did not do the next one.")
                break
        return " ".join(said)

    def outside(self, step: Step) -> str:
        """Why this step names something outside the work folder ("" if it doesn't): the fence, here, before Guardian is asked.

        Only a quick refusal: it never allows anything. The skill's own fence decides inside Guardian's action, with the folder
        Guardian supplies; this one uses the same config.yaml's tasks.work_folder and never makes the folder.
        """
        folder = Path(os.path.realpath(self.cfg.work_folder))
        for key in FENCED.get(step.action, ()):
            name = str(step.details.get(key, ""))
            if key == "to" and name.strip() in ("", ".", "./", ".\\"):
                continue  # the work folder itself
            try:
                fence.inside(folder, name.replace("*", "x").replace("?", "x"))  # a pattern is checked as a name it could fit
            except fence.OutsideFolder as problem:
                return f"Refused: {problem}."
        return ""

    def _run_step(self, step: Step, job: str | None = None, granted=None) -> tuple[bool, str]:
        refused = self.outside(step)
        if refused:
            return False, refused
        if step.warning and not self.confirmer(step.warning):
            return False, "Not done."
        step = _searched_privately(step)
        job = job or secrets.token_hex(8)
        action = Action(step.action, {**step.details, "job": job})
        if granted is None:
            decision = self.client.check(action)
            if decision.verdict is Verdict.DENY:
                return False, f"Guardian refused {step.action}: {decision.reason.rstrip('.')}."
            if decision.verdict is Verdict.NEEDS_APPROVAL:
                try:
                    granted = self.approver(decision)
                except Refused as refusal:  # such as a wrong PIN
                    return False, f"Not done: {str(refusal).rstrip('.')}."
                if granted is None:
                    return False, "Not done: you refused it."
        outcome = self._run(action, granted, STEP_SECONDS)
        reply = TaskStore(self.cfg.data_dir).take_reply(job) if outcome in ("finished", "refused", "failed") else None
        if step.action == "web.search" and reply and not reply.ok and reply.text.startswith(PERSONAL_SEARCH):
            return self._run_step(Step("web.search_private", step.details))  # the filter's word wins: it asks first
        if outcome != "finished":
            return False, reply.text if reply else _ended(step.action, outcome)
        if reply is None:
            return False, f"{step.action} said nothing; Guardian's log says why."
        return reply.ok, reply.text

    # --- a free-form order: a plan of known skills -------------------------------------------------------

    def _plan(self, order: str) -> str:
        self._tell({"kind": "thinking"})
        ask = secrets.token_hex(8)
        outcome = self._run(Action("brain.plan", {"order": order, "ask": ask, "source": self.source}), None, ANSWER_SECONDS)
        if outcome != "finished":
            return _ended("Making a plan", outcome)
        answer = BrainStore(self.cfg.data_dir).take_answer(ask)
        if answer is None:
            return CANT
        if answer.status != "answered":
            return f"{CANT} {answer.text}".strip()
        usable = {skill.action for skill in self.skills}
        try:
            planned = planner.parse(answer.text, usable)
        except planner.NoPlan as why:
            return f"{CANT} ({why})"
        if not planned:
            return CANT
        return self._run_plan(tuple(_searched_privately(Step(action, details)) for action, details in planned))

    def _run_plan(self, steps: tuple[Step, ...]) -> str:
        """Guardian decides every step first; you see the plan; then it runs, with the High step's approval if it has one."""
        for number, step in enumerate(steps, 1):
            refused = self.outside(step)
            if refused:
                return f"Step {number} ({step.action}): {refused} Nothing ran."
        jobs = [secrets.token_hex(8) for _ in steps]
        decisions = [self.client.check(Action(step.action, {**step.details, "job": job})) for step, job in zip(steps, jobs)]
        for number, (step, decision) in enumerate(zip(steps, decisions), 1):
            if decision.verdict is Verdict.DENY:
                return f"Guardian refused step {number} ({step.action}): {decision.reason.rstrip('.')}. Nothing ran."
        high = [number for number, decision in enumerate(decisions) if decision.verdict is Verdict.NEEDS_APPROVAL]
        if len(high) > 1:
            return (f"That plan has {len(high)} steps that need your PIN, and a plan may have only one. "
                    "Give them one at a time. Nothing ran.")
        text = "Plan: " + "; ".join(f"{number}) {planner.describe(step.action, step.details)} ({decision.tier})"
                                    for number, (step, decision) in enumerate(zip(steps, decisions), 1)) + "."
        ready = {}
        if high:
            try:
                granted = self.plan_approver(decisions[high[0]], text)
            except Refused as refusal:
                return f"Not done: {str(refusal).rstrip('.')}. Nothing ran."
            if granted is None:
                return "Not done: you refused the plan. Nothing ran."
            ready[high[0]] = (jobs[high[0]], granted)
        elif not self.confirmer(f'{text} Type "yes" to run it.'):
            return "Not done: you didn't say yes to the plan. Nothing ran."
        for number, job in enumerate(jobs):
            ready.setdefault(number, (job, None))
        if self._stopped():
            return "Stopped: the plan didn't start."
        kept, why = self._keep_plan(steps, jobs, decisions[high[0]].request_id if high else "")
        if not kept:
            return f"Not done: the plan could not be kept in Guardian's log ({why.rstrip('.')}), so nothing ran."
        return self._run_steps(steps, ready)

    def _keep_plan(self, steps: tuple[Step, ...], jobs: list[str], request: str) -> tuple[bool, str]:
        """task.plan, through Guardian: the plan and how you approved it, in the audit log (as a hash) before any step runs."""
        plan = json.dumps({"steps": [{"action": step.action, "details": step.details, "job": job}
                                      for step, job in zip(steps, jobs)]}, sort_keys=True)
        details = {"plan": plan, "approved": "yes+PIN" if request else "yes", "request": request, "source": self.source}
        return self._run_step(Step("task.plan", details))

    # --- questions ---------------------------------------------------------------------------------

    def _ask(self, question: str) -> str:
        self._tell({"kind": "thinking"})
        ask = secrets.token_hex(8)
        outcome = self._run(Action("brain.ask", {"question": question, "ask": ask, "source": self.source}), None, ANSWER_SECONDS)
        if outcome != "finished":
            return _ended("Your question", outcome)
        answer = BrainStore(self.cfg.data_dir).take_answer(ask)
        if answer is None:
            return "I couldn't answer that; Guardian's log says why."
        if answer.status != "needs_approval":
            return answer.text
        if not answer.provider:
            return "Not sent: your question has personal data, and no free AI provider is set up yet."
        return self._ask_private(question, answer)

    def _ask_private(self, question: str, answer) -> str:
        ask = secrets.token_hex(8)
        details = {"question": question, "provider": answer.provider, "ask": ask, "source": self.source}
        if answer.search:
            details["search"] = answer.search
        action = Action("brain.send_private", details)
        decision = self.client.check(action)
        if decision.verdict is not Verdict.NEEDS_APPROVAL:
            return f"Not sent: {decision.reason}"
        try:
            granted = self.approver(decision)
        except Refused as refusal:
            return f"Not sent: {str(refusal).rstrip('.')}."
        if granted is None:
            return "Not sent."
        outcome = self._run(action, granted, ANSWER_SECONDS)
        if outcome != "finished":
            return _ended("Your question", outcome)
        sent = BrainStore(self.cfg.data_dir).take_answer(ask)
        return sent.text if sent else "I couldn't answer that; Guardian's log says why."

    # --- Guardian runs it -------------------------------------------------------------------------

    def _run(self, action: Action, granted, seconds: float) -> str:
        """Guardian runs it; this waits. Its outcome: finished, failed or halted; or "refused: why", "late"."""
        try:
            run = self.client.run(action, granted)
            deadline = time.monotonic() + seconds
            while (outcome := self.client.run_status(run["run"])["outcome"]) is None:
                if time.monotonic() > deadline:
                    self.client.end(run["run"])
                    return "late"
                time.sleep(self.poll)
        except Refused as refusal:
            return f"refused: {refusal}"
        except channel.ChannelError:
            return "refused: Guardian did not answer"
        return outcome


LABELS = {
    "system.restart": "restart the PC", "system.shutdown": "shut down the PC", "system.sleep": "put the PC to sleep",
    "system.wifi": "Wi-Fi", "task.undo": "undo the last change", "task.plan": "keep the plan in Guardian's log",
    "web.search_private": "search Google (personal words)",
}


def label(step: Step) -> str:
    """A step in a few words, for a window that shows the steps. Details are data, shown as they are."""
    if step.action in LABELS:
        extra = step.details.get("setting", "")
        return f"{LABELS[step.action]} {extra}".strip()
    return planner.describe(step.action, step.details)


def files_of(step: Step) -> list[dict]:
    """[{"name", "how"}]: the file or folder names this step works on, as you gave them (relative to the work folder)."""
    found = []
    for key, how in FILES_OF.get(step.action, ()):
        name = str(step.details.get(key, "")).strip().strip("/\\")
        if name and name not in (".", "..") and not fence.is_pattern(name):
            found.append({"name": name[:200], "how": how})
    return found


def _searched_privately(step: Step) -> Step:
    """A search whose words the privacy filter calls personal is web.search_private, which is High: it asks you first."""
    if step.action == "web.search" and privacy.classify(step.details.get("query", "")).personal:
        return Step("web.search_private", step.details, step.warning)
    return step


def _ended(what: str, outcome: str) -> str:
    if outcome == "halted":
        return f"{what} was stopped."
    if outcome == "late":
        return f"{what} took too long, so I stopped it."
    if outcome.startswith("refused: "):
        return f"Guardian refused {what}: {outcome[9:].rstrip('.')}."
    if outcome == "refused":
        return f"{what} was refused."
    return f"{what} failed; Guardian's log says why."
