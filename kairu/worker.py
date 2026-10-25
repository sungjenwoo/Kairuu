"""Runs one action in its own process: python -m kairu.worker module:function '{"arg": value}'

The runner (kairu/runner.py) starts this. Each action gets its own process so that an emergency
stop can end it at once, whether or not the action's code ever checks for a stop.
"""

import importlib
import json
import sys


def main(argv: list[str]) -> int:
    target, kwargs = argv[0], json.loads(argv[1]) if len(argv) > 1 else {}
    module, _, function = target.partition(":")
    getattr(importlib.import_module(module), function)(**kwargs)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
