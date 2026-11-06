"""The task core: one task system for every way in. Typed now; voice and the phone call the same handle().

    handle(order) understands an order as a task, a list of steps, and runs them in order. Each step is one policy action
    with its details, and goes to Guardian with GuardianClient.run. This code never runs anything itself, never decides,
    and holds no approval of its own: Low and Medium run, High waits for "yes" and your PIN through the `approver` the way
    in gives it, Critical is refused and an unknown action is denied, all by Guardian.

Understanding is rules only (kairu/tasks/skills.py): an exact order is a skill; several in one line run in order, and the
first that does not get done ends the task. A free-form PC order the rules don't know, one starting with a word like "tidy"
or "make", gets "I can't do that yet" (planning comes later). Anything else goes to brain.ask, which has its own privacy
filter and uses web research when it needs fresh facts. What a window, file or page says never reaches this code as an
order: only what you said does.
"""

import re
import secrets
import time
from dataclasses import dataclass, field

from kairu import channel, policy
from kairu.brain import router
from kairu.brain.store import BrainStore
from kairu.client import GuardianClient
from kairu.guardian import Action, Refused, Verdict
from kairu.tasks import skills as skill_list
from kairu.tasks.store import TaskStore

STEP_SECONDS = 30
ANSWER_SECONDS = 150  # a question: the search, the reads and the AI, providers switching included
POLL_SECONDS = 0.05
CANT = "I can't do that yet."
NOT_RUNNING = "Guardian is not running."
JOINS = re.compile(r"\s*(?:,|;|\band then\b|\bthen\b|\band\b)\s*", re.IGNORECASE)
POLITE = re.compile(router.POLITE.pattern, re.IGNORECASE)
A_PC_ORDER = re.compile(r"(?:open|close|quit|start|launch|run|stop|kill|tidy|clean|clear|move|copy|paste|cut|delete|remove|rename|make|create|"
                        r"set|change|turn|switch|put|install|uninstall|update|download|upload|save|print|play|pause|click|press|type|scroll|"
                        r"minimi[sz]e|maximi[sz]e|arrange|organi[sz]e|sort|zip|unzip|send|fill|submit|go|bring|take|show|hide|lock|unlock)\b",
                        re.IGNORECASE)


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


def tidy(order: str) -> str:
    """The order without "Kairu, please" in front and punctuation at the end, in your own capitals (file names keep theirs)."""
    text = " ".join(order.split()).strip(" .!?,;:")
    text = POLITE.sub("", text, count=1).strip(" .!?,;:")
    return re.sub(r"\s+please$", "", text, flags=re.IGNORECASE)


def _step(found) -> Step:
    skill, details = found
    warned = skill.warning and all(details.get(key) == value for key, value in skill.warn_when.items())
    return Step(skill.action, details, skill.warning if warned else "")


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
        several = [skill_list.match(skills, part) for part in parts]
        if all(several):
            return Task(tuple(_step(found) for found in several))
    if whole:
        return Task((_step(whole),))
    route = router.route(order)
    if route.kind == "cloud" and A_PC_ORDER.match(text) and not order.rstrip().endswith("?"):
        return Task(says=CANT)
    return Task(question=order.strip())  # L0 rules, requests Guardian answers by its tier, L4, and everything said to the brain


def _refuse_nothing(decision) -> None:
    return None


def _no(text: str) -> bool:
    return False


class TaskCore:
    """One per way in. approver(decision) -> an Approval or None; confirmer(text) -> True to go on.

    Without them nothing High is approved and nothing that warns goes on: the safe answer is always "not done".
    """

    def __init__(self, cfg, client=None, approver=_refuse_nothing, confirmer=_no, source: str = "pc", poll: float = POLL_SECONDS):
        self.cfg, self.source, self.poll = cfg, source, poll
        self.client = client or GuardianClient(cfg)
        self.approver, self.confirmer = approver, confirmer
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
        if task.says or not (task.steps or task.question):
            return task.says
        return self._ask(task.question) if task.question else self._run_steps(task.steps)

    # --- skills ------------------------------------------------------------------------------------

    def _run_steps(self, steps: tuple[Step, ...]) -> str:
        said = []
        for number, step in enumerate(steps):
            done, text = self._run_step(step)
            said.append(text)
            if not done:
                left = len(steps) - number - 1
                if left:
                    said.append(f"So I did not do the other {left}." if left > 1 else "So I did not do the next one.")
                break
        return " ".join(said)

    def _run_step(self, step: Step) -> tuple[bool, str]:
        if step.warning and not self.confirmer(step.warning):
            return False, "Not done."
        job = secrets.token_hex(8)
        action = Action(step.action, {**step.details, "job": job})
        decision = self.client.check(action)
        if decision.verdict is Verdict.DENY:
            return False, f"Guardian refused {step.action}: {decision.reason.rstrip('.')}."
        granted = None
        if decision.verdict is Verdict.NEEDS_APPROVAL:
            try:
                granted = self.approver(decision)
            except Refused as refusal:  # such as a wrong PIN
                return False, f"Not done: {str(refusal).rstrip('.')}."
            if granted is None:
                return False, "Not done: you refused it."
        outcome = self._run(action, granted, STEP_SECONDS)
        reply = TaskStore(self.cfg.data_dir).take_reply(job) if outcome in ("finished", "refused", "failed") else None
        if outcome != "finished":
            return False, reply.text if reply else _ended(step.action, outcome)
        if reply is None:
            return False, f"{step.action} said nothing; Guardian's log says why."
        return reply.ok, reply.text

    # --- questions ---------------------------------------------------------------------------------

    def _ask(self, question: str) -> str:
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
