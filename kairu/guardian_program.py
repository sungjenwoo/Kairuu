"""The Guardian program: Guardian on its own, in the background, answering Kairu over the private channel.

    python -m kairu.guardian_program --config config.yaml     (`kairu guardian run` starts it for you)

It alone holds the policy, the PIN hash and the audit log, and makes every decision, with the same
Guardian as before (kairu/guardian.py). It also starts every action: `run` decides, then starts the
action's code from kairu/executors.py in its own process, inside a Job Object (Windows) or process
group (Linux) that belongs to Guardian, and an emergency stop halts it from here (kairu/runner.py).
Kairu reaches it only through kairu/channel.py.

Every message is checked before Guardian looks at it. A message that is not a JSON object of at
most 16 KiB, names an unknown request, lacks a field, has a field of the wrong type, or has any
field beyond those listed in REQUESTS (a "tier", an "override", a "verdict" or a "target" of its
own) is refused with "deny", and recorded in the audit log. Guardian keeps running whatever arrives.
"""

import argparse
import json
import math
import os
import signal
import sys

from kairu import audit, channel, config as kairu_config, executors, pin as kairu_pin, safemode
from kairu.guardian import Action, Approval, Guardian, Refused
from kairu.runner import Run, Runner
from kairu.store import MissingDatabase

YES_PIN = {"confirmation": str, "pin": str}
REQUESTS = {  # request -> its fields and their types; a field marked optional may be left out or null
    "check": {"action": str, "details": "details?"},
    "approve": {"request_id": str, **YES_PIN},
    "authorize": {"action": str, "details": "details?", "approval": "str?"},
    "run": {"action": str, "details": "details?", "approval": "str?"},
    "run_status": {"run": int},
    "end": {"run": int},
    "resume": YES_PIN,
    "set_pin": {"new_pin": str, "current_pin": "str?"},
    "reanchor": YES_PIN,
    "status": {},
    "quit": {},
}
LONGEST_TEXT = 2000  # characters in any one field
MOST_DETAILS = 50
MOST_RUNNING = 8  # actions running at once
REMEMBERED_RUNS = 100  # finished runs whose outcome Guardian can still tell


class BadMessage(Exception):
    pass


def parse(body: bytes) -> dict:
    """The message as a dict, if it is exactly a request Guardian knows. Raises BadMessage otherwise.

    The reasons name fields, never their values, which may hold a PIN.
    """
    try:
        message = json.loads(body.decode("utf-8"), object_pairs_hook=_no_duplicates, parse_constant=_no_constants)
    except UnicodeDecodeError:
        raise BadMessage("the message is not UTF-8 text") from None
    except (ValueError, RecursionError):
        raise BadMessage("the message is not valid JSON") from None
    if not isinstance(message, dict):
        raise BadMessage("the message is not a JSON object")
    name = message.get("op")
    if not isinstance(name, str) or name not in REQUESTS:
        raise BadMessage("unknown request: Guardian answers only " + ", ".join(REQUESTS))
    fields = REQUESTS[name]
    extra = sorted(set(message) - {"op", *fields})
    if extra:
        named = ", ".join(repr(field[:40]) for field in extra[:5])
        raise BadMessage(f"{name}: Guardian does not accept the field(s) {named}; only {', '.join(fields) or 'none'}")
    for field, kind in fields.items():
        value = message.get(field)
        if value is None:
            if kind in ("details?", "str?"):
                continue
            raise BadMessage(f"{name}: {field} is missing")
        if kind == "details?":
            _check_details(name, value)
        elif kind is int:
            if type(value) is not int or not 0 < value < 2**31:
                raise BadMessage(f"{name}: {field} must be a run number")
        elif type(value) is not str:
            raise BadMessage(f"{name}: {field} must be text")
        elif len(value) > LONGEST_TEXT:
            raise BadMessage(f"{name}: {field} is too long")
    return message


def _no_duplicates(pairs):
    keys = [key for key, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError("a field is given twice")
    return dict(pairs)


def _no_constants(name):
    raise ValueError(f"{name} is not a number")


def _check_details(name: str, details) -> None:
    if type(details) is not dict:
        raise BadMessage(f"{name}: details must be an object")
    if len(details) > MOST_DETAILS:
        raise BadMessage(f"{name}: more than {MOST_DETAILS} details")
    for key, value in details.items():
        if len(key) > 100:
            raise BadMessage(f"{name}: a detail's name is too long")
        if value is not None and type(value) not in (str, int, float, bool):
            raise BadMessage(f"{name}: details must be text, numbers, true/false or null, not lists or objects")
        if type(value) is str and len(value) > LONGEST_TEXT:
            raise BadMessage(f"{name}: a detail is too long")
        if type(value) is float and not math.isfinite(value):
            raise BadMessage(f"{name}: a detail is not a finite number")


def decision_reply(decision) -> dict:
    return {"verdict": decision.verdict.value, "tier": decision.tier.value if decision.tier else None,
            "reason": decision.reason, "description": decision.description, "request_id": decision.request_id}


def describe(store, cfg, policy, policy_error: str) -> dict:
    """What `kairu status` shows: from Guardian when it runs, or read from the files when it does not."""
    verdict = audit.verify(store)
    return {
        "mode": safemode.mode(store), "safe_reason": safemode.reason(store), "pin_set": kairu_pin.is_set(store),
        "policy": {"file": cfg.policy_path.name, "actions": len(policy.rules)} if policy else {"error": policy_error},
        "voice": cfg.voice_enabled, "research": cfg.research_enabled,
        "audit": {"ok": verdict.ok, "rows": verdict.rows, "kind": verdict.kind, "problem": verdict.problem,
                  "bad_row": verdict.bad_row},
        "data": str(store.path),
    }


class Service:
    """Answers one message at a time. Nothing that arrives can stop it answering the next one.

    It holds the runner that starts every action and halts them all on an emergency stop.
    """

    def __init__(self, guardian: Guardian, server: channel.Server | None = None):
        self.guardian, self.store, self.server = guardian, guardian.store, server
        self.runner = Runner(guardian)
        self.runs: dict[int, Run] = {}  # the runs Guardian can still tell about, oldest first

    def close(self, why: str = "Guardian quit") -> None:
        """End every action still running, with all its programs."""
        self.runner.close(why)

    def answer(self, body: bytes) -> dict:
        try:
            message = parse(body)
        except BadMessage as error:
            return self.refuse(str(error))
        name = message.pop("op")
        try:
            return getattr(self, f"_{name}")(**message)
        except Refused as refusal:  # Guardian refused, and has recorded why
            return {"verdict": "deny", "reason": str(refusal)}
        except Exception as error:  # fail closed, keep running
            return self.refuse(f"Guardian could not answer {name} ({type(error).__name__}: {error})", name)

    def refuse(self, reason: str, request: str | None = None) -> dict:
        """Deny something that is not a request Guardian can answer, and record it."""
        try:
            audit.record(self.store, "channel", decision="deny", request=request, reason=reason)
        except Exception as error:
            print(f"guardian: refused, but the audit row could not be written ({error}): {reason}", file=sys.stderr, flush=True)
        return {"verdict": "deny", "reason": reason}

    def _check(self, action, details=None):
        return decision_reply(self.guardian.check(Action(action, details or {})))

    def _approve(self, request_id, confirmation, pin):
        granted = self.guardian.approve(request_id, confirmation, pin)
        return {"verdict": "ok", "approval": granted.token, "action": granted.action, "expires_at": granted.expires_at}

    def _authorize(self, action, details=None, approval=None):
        offered = Approval(approval, action, 0.0) if approval is not None else None  # only the token is trusted
        return decision_reply(self.guardian.authorize(Action(action, details or {}), offered))

    def _run(self, action, details=None, approval=None):
        """Decide, then start the action's own code with exactly these details. Kairu never names the code."""
        details = details or {}
        executor = executors.EXECUTORS.get(action)
        problem = (f"Guardian has no code that performs {action!r}, so it runs nothing" if executor is None
                   else executors.argument_problem(action, executor, details))
        if not problem and len(self.runner.running()) >= MOST_RUNNING:
            problem = f"{MOST_RUNNING} actions are already running; wait for one to end"
        if problem:  # refused before the decision, so an approval is not spent on it
            audit.record(self.store, "run", action, "refused", reason=problem, details=details)
            raise Refused(problem)
        offered = Approval(approval, action, 0.0) if approval is not None else None  # only the token is trusted
        run = self.runner.run(Action(action, details), executor.target, offered, **details)  # authorizes first
        self.runs[run.run_id] = run
        for old in [old for old in self.runs.values() if old.outcome][:max(0, len(self.runs) - REMEMBERED_RUNS)]:
            del self.runs[old.run_id]
        return {"verdict": "ok", "run": run.run_id, "pid": run.process.pid}

    def _run_status(self, run):
        known = self.runs.get(run)
        if known is None:
            raise Refused(f"Guardian knows no run {run}")
        return {"verdict": "ok", "run": run, "action": known.action, "pid": known.process.pid, "outcome": known.outcome}

    def _end(self, run):
        if run not in self.runs or not self.runner.halt(run, "ended at Kairu's request"):
            raise Refused(f"run {run} is not running")
        return {"verdict": "ok"}

    def _resume(self, confirmation, pin):
        self.guardian.resume(confirmation, pin)
        return {"verdict": "ok"}

    def _set_pin(self, new_pin, current_pin=None):
        try:
            kairu_pin.set_pin(self.store, new_pin, current_pin)
        except kairu_pin.PinError as error:
            raise Refused(str(error)) from None
        return {"verdict": "ok"}

    def _reanchor(self, confirmation, pin):
        verdict = audit.verify(self.store)
        if verdict.ok:
            return {"verdict": "ok", "note": "the audit log and its anchor already agree"}
        try:
            if verdict.kind == audit.CHAIN_BROKEN:
                raise Refused(f"rows inside the audit log were changed (row {verdict.bad_row}); re-anchoring cannot fix that")
            if confirmation.strip().lower() != "yes":
                raise Refused('not re-anchored: you did not type "yes"')
            ok, why = kairu_pin.check(self.store, pin)
            if not ok:
                raise Refused(why)
        except Refused as refusal:
            audit.record(self.store, "anchor", decision="re-anchor refused", reason=str(refusal))
            raise
        audit.reanchor(self.store, verdict)
        return {"verdict": "ok", "note": f"accepted the audit log as it is now ({verdict.rows} rows)"}

    def _status(self):
        guardian = self.guardian
        state = describe(self.store, guardian.config, guardian.policy, guardian.policy_error)
        running = [{"run": run.run_id, "action": run.action, "pid": run.process.pid} for run in self.runner.running()]
        return {"verdict": "ok", **state, "running": running, "pid": os.getpid(),
                "channel": self.server.address if self.server else ""}

    def _quit(self):
        audit.record(self.store, "guardian", decision="quit requested")
        if self.server:
            self.server.stop()
        return {"verdict": "ok"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m kairu.guardian_program", description="The Guardian program.")
    parser.add_argument("--config", help="config.yaml to use")
    args = parser.parse_args(argv)
    try:
        cfg = kairu_config.load(args.config)
        cfg.data_dir.mkdir(parents=True, exist_ok=True)
        server = channel.Server(cfg.data_dir)  # first: claim the channel, or refuse to start
    except (kairu_config.ConfigError, channel.ChannelError, OSError) as error:
        print(f"guardian: not started: {error}", file=sys.stderr, flush=True)
        return 1
    try:
        try:
            guardian = Guardian(cfg)
        except MissingDatabase as error:
            print(f"guardian: not started: {error}", file=sys.stderr, flush=True)
            return 2
        service = Service(guardian, server)
        signal.signal(signal.SIGTERM, lambda signum, frame: server.stop())  # Linux `kill`: end cleanly
        audit.record(guardian.store, "guardian", decision="started", pid=os.getpid(), channel=server.address)
        print(f"guardian: running as process {os.getpid()} on {server.address}", file=sys.stderr, flush=True)
        try:
            server.serve(service.answer, service.refuse)
        finally:
            service.close()  # Guardian's actions end with it
            audit.record(guardian.store, "guardian", decision="stopped", pid=os.getpid())
    finally:
        server.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
