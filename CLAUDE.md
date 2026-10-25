# Kairu

Kairu's Guardian safety core: policy tiers, approvals with a PIN, emergency stop, Safe Mode and a
hash-chained audit log with an anchor. How it works and how to run it: GUARDIAN.md.

## Rules for Claude Code

- Python 3.12.
- Claude Code may push new branches, but never to `main`.
- Never force-push.
- Never merge or close pull requests. The owner does that.
- Critical actions stay blocked, with no approval path: no prompt, PIN, setting, flag or test
  helper may ever unlock one.

## Also

- Never weaken Guardian. High tier always needs "yes" plus the PIN; an action that is not in
  `policy.yaml` is always denied; no existing test is removed or loosened.
- The emergency stop must end every running action, with all the programs it started, in under
  1 second.
- The target is the owner's Windows 11 Home PC; everything must also keep working on Linux (CI).
- Keep memory use low. Prefer the standard library and ctypes; before adding a dependency, say
  why it is needed.
- The voice and research prototype is not part of this branch; Kairu does not import it.
- Run the checks before pushing: `python tools/check_guardian.py` (Windows: `py -3.12 tools\check_guardian.py`).
