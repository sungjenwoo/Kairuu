"""The code Guardian can run: for each action that has any, its function and the details it takes.

Kairu asks Guardian to run an action by its name, with details. Guardian decides with the policy
as always, then runs the code listed here, in its own process, with exactly those details as its
arguments. Kairu never names the code: it cannot point an allowed action at other code, or hand
it an argument it was not shown. An action that is not listed here is never run.

So far only the practice action has code. Its `heartbeat` argument is left out on purpose: it
would let a request make Guardian rewrite any file.
"""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping


@dataclass(frozen=True)
class Executor:
    target: str  # "module:function", run in its own process by kairu/worker.py
    arguments: Mapping[str, type]  # the details it takes: str, float (a number) or bool (true/false)


EXECUTORS: Mapping[str, Executor] = MappingProxyType({
    "demo.count": Executor("kairu.demo:count", MappingProxyType({"seconds": float, "quiet": bool})),
})

_KINDS = {str: "text", float: "a number", bool: "true or false"}


def argument_problem(action: str, executor: Executor, details: Mapping) -> str:
    """Why these details cannot be this action's arguments, or "" if they can."""
    extra = sorted(set(details) - set(executor.arguments))
    if extra:
        return (f"{action} takes only {', '.join(executor.arguments)}, not "
                f"{', '.join(repr(name[:40]) for name in extra[:5])}; nothing was run")
    for name, value in details.items():
        wanted = executor.arguments[name]
        fits = type(value) in (int, float) if wanted is float else type(value) is wanted
        if not fits:
            return f"{action}: {name} must be {_KINDS[wanted]}; nothing was run"
    return ""
