"""The kairu command.

  kairu status                     Safe Mode, PIN, policy, switches, audit log
  kairu stop                       emergency stop: halt every running action, then Safe Mode
  kairu resume                     leave Safe Mode ("yes" and your PIN)
  kairu pin set                    set or change your PIN
  kairu request ACTION [key=value] ask Guardian about one action; High tier asks for "yes" and the PIN
  kairu audit verify               check the audit log's hash chain and compare it with the anchor
  kairu audit reanchor             accept the audit log as it is now, after a problem ("yes" and your PIN)
  kairu audit show [-n 20]         the newest audit rows
  kairu demo [--seconds 60]        run a harmless counting action, to try the stop and Ctrl+Alt+K
  kairu hotkey                     hold Ctrl+Alt+K (Windows) until you press Ctrl+C

Without installing, use `python -m kairu ...` in this folder.
"""

import argparse
import getpass
import sys
import time

from kairu import config as kairu_config


def main(argv: list[str] | None = None) -> int:
    from kairu.store import MissingDatabase
    args = _parser().parse_args(argv)
    try:
        if args.command == "stop":  # first and lightest: needs only the database
            return _stop(args)
        cfg = kairu_config.load(args.config)
        return COMMANDS[args.command](args, cfg)
    except kairu_config.ConfigError as error:
        print(f"kairu: {error}", file=sys.stderr)
        return 2
    except MissingDatabase as error:
        if args.command == "audit" and args.audit_command == "verify":
            print(f"Audit log PROBLEM: database file missing. {error}")
            return 1
        print(f"kairu: {error}", file=sys.stderr)
        if args.command == "stop":
            print("kairu: running Kairu actions halt on their own when guardian.db is missing, because they can no "
                  "longer read the stop flag.", file=sys.stderr)
        return 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kairu", description="Kairu Guardian core.")
    parser.add_argument("--config", help="config.yaml to use (default: the one in the project folder, or $KAIRU_CONFIG)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="show Safe Mode, PIN, policy, switches and the audit log")
    commands.add_parser("stop", help="emergency stop: halt every running action, then Safe Mode")
    commands.add_parser("resume", help='leave Safe Mode ("yes" and your PIN)')
    pin = commands.add_parser("pin", help="your Kairu PIN").add_subparsers(dest="pin_command", required=True)
    pin.add_parser("set", help="set or change your PIN")
    request = commands.add_parser("request", help="ask Guardian about one action")
    request.add_argument("action")
    request.add_argument("details", nargs="*", metavar="key=value", help="details shown when you approve")
    audit = commands.add_parser("audit", help="the audit log").add_subparsers(dest="audit_command", required=True)
    audit.add_parser("verify", help="check the hash chain and the anchor; exit code 1 if there is a problem")
    audit.add_parser("reanchor", help='accept the audit log as it is now, after a problem ("yes" and your PIN)')
    show = audit.add_parser("show", help="the newest rows")
    show.add_argument("-n", type=int, default=20)
    demo = commands.add_parser("demo", help="run a harmless counting action, to try the emergency stop")
    demo.add_argument("--seconds", type=float, default=60)
    commands.add_parser("hotkey", help="hold Ctrl+Alt+K (Windows) until Ctrl+C")
    return parser


def _store(cfg):
    from kairu.store import Store
    return Store(cfg.data_dir, cfg.anchor_path)


def _stop(args) -> int:
    from kairu import safemode
    try:
        cfg = kairu_config.load(args.config)
    except kairu_config.ConfigError as error:  # a broken config.yaml must not block the stop
        cfg = kairu_config.Config(False, False, kairu_config.ROOT / "policy.yaml", kairu_config.ROOT / "data")
        print(f"kairu: {error}\nkairu: stopping with the default data folder, {cfg.data_dir}", file=sys.stderr)
    count = safemode.emergency_stop(_store(cfg), "kairu stop")
    print(f"Emergency stop sent (stop {count}). Every running Kairu action halts within 1 second.")
    print("Kairu is in Safe Mode: read-only actions only, until you run `kairu resume`.")
    return 0


def _status(args, cfg) -> int:
    from kairu import audit, pin, safemode
    from kairu.guardian import Guardian
    guardian = Guardian(cfg)
    store = guardian.store
    on_off = lambda enabled, name: "on" if enabled else f"off ({name}.enabled: false)"
    mode = f"Safe Mode ({safemode.reason(store)})" if safemode.is_safe(store) else "normal"
    policy = (f"{cfg.policy_path.name}, {len(guardian.policy.rules)} actions" if guardian.policy
              else f"NOT READ, so every action is denied: {guardian.policy_error}")
    verdict = audit.verify(store)
    chain = (f"{verdict.rows} rows, chain intact, anchor agrees" if verdict.ok
             else f"PROBLEM ({audit.LABELS.get(verdict.kind, verdict.kind)}): {verdict.problem}")
    print("Kairu Guardian")
    print(f"  mode:      {mode}")
    print(f"  PIN:       {'set' if pin.is_set(store) else 'not set (run `kairu pin set`)'}")
    print(f"  policy:    {policy}")
    print(f"  voice:     {on_off(cfg.voice_enabled, 'voice')}")
    print(f"  research:  {on_off(cfg.research_enabled, 'research')}")
    print(f"  audit log: {chain}")
    print(f"  data:      {store.path}")
    return 0


def _resume(args, cfg) -> int:
    from kairu import approval, safemode
    from kairu.guardian import Guardian
    guardian = Guardian(cfg)
    if not safemode.is_safe(guardian.store):
        print("Kairu is not in Safe Mode.")
        return 0
    print(f"Kairu is in Safe Mode: {safemode.reason(guardian.store)}.")
    return 0 if approval.ask_resume(guardian) else 1


def _pin(args, cfg) -> int:
    from kairu import pin
    store = _store(cfg)
    current = getpass.getpass("Current PIN: ") if pin.is_set(store) else None
    new = getpass.getpass(f"New PIN (at least {pin.MIN_LENGTH} characters): ")
    if getpass.getpass("New PIN again: ") != new:
        print("The two PINs are different; nothing was changed.")
        return 1
    try:
        pin.set_pin(store, new, current)
    except pin.PinError as error:
        print(f"Not changed: {error}")
        return 1
    print("PIN saved (only its Argon2id hash is stored).")
    return 0


def _request(args, cfg) -> int:
    from kairu import approval
    from kairu.guardian import Action, Guardian, Verdict
    details = dict(item.split("=", 1) if "=" in item else (item, "") for item in args.details)
    guardian = Guardian(cfg)
    decision = guardian.check(Action(args.action, details))
    print(f"Guardian: {decision.verdict} ({decision.reason})")
    if decision.verdict is Verdict.NEEDS_APPROVAL and approval.ask(guardian, decision) is None:
        return 1
    if decision.verdict is Verdict.DENY:
        return 1
    print("Nothing runs: guardian-core has no executors yet, apart from `kairu demo`.")
    return 0


def _audit(args, cfg) -> int:
    from kairu import audit
    store = _store(cfg)
    if args.audit_command == "verify":
        verdict = audit.verify(store)
        if verdict.ok:
            print(f"Audit log intact: {verdict.rows} rows, every hash matches, and the anchor agrees.")
            return 0
        if verdict.kind == audit.CHAIN_BROKEN:
            print(f"Audit log TAMPERED at row {verdict.bad_row}: {verdict.problem}. "
                  f"The {verdict.rows} rows before it are intact.")
        else:
            print(f"Audit log PROBLEM: {audit.LABELS.get(verdict.kind, verdict.kind)}. {verdict.problem}.")
        return 1
    if args.audit_command == "reanchor":
        return _reanchor(store)
    for row in audit.tail(store, args.n):
        print(f"{row['id']:>5}  {row['ts']}  {row['kind']:<14} {row['action'] or '':<22} {row['decision'] or '':<15} "
              f"{row['details']}")
    return 0


def _reanchor(store) -> int:
    from kairu import audit, pin
    from kairu.approval import read_answer
    verdict = audit.verify(store)
    if verdict.ok:
        print("The audit log and its anchor already agree; nothing to do.")
        return 0
    if verdict.kind == audit.CHAIN_BROKEN:
        print(f"Refused: rows inside the audit log were changed (row {verdict.bad_row}: {verdict.problem}). "
              "Re-anchoring cannot fix that; keep guardian.db as it is, as evidence.")
        return 1
    print(f"Problem: {audit.LABELS.get(verdict.kind, verdict.kind)}. {verdict.problem}.")
    print(f"Re-anchoring accepts the audit log as it is now ({verdict.rows} rows). What was wrong stays on record "
          "as a new audit row.")
    answer = read_answer(input, 'Type "yes" to re-anchor, anything else to leave it: ')
    if answer.strip().lower() != "yes":
        print('Not re-anchored: you did not type "yes".')
        return 1
    ok, why = pin.check(store, read_answer(getpass.getpass, "Your Kairu PIN: "))
    if not ok:
        print(f"Not re-anchored: {why}")
        return 1
    audit.reanchor(store, verdict)
    print("Re-anchored: the anchor now matches the audit log.")
    return 0


def _demo(args, cfg) -> int:
    from kairu import hotkey, safemode
    from kairu.guardian import Guardian, Refused
    from kairu.runner import Runner
    guardian = Guardian(cfg)
    runner = Runner(guardian)
    key = hotkey.Hotkey(lambda: runner.stop("Ctrl+Alt+K"))
    has_key = key.start()
    try:
        run = runner.run("demo.count", "kairu.demo:count", seconds=args.seconds)
    except Refused as refusal:
        print(f"Guardian refused demo.count: {refusal}")
        runner.close()
        return 1
    print(f"demo.count is running (process {run.process.pid}) for {args.seconds:g} s.")
    print(f"Press {hotkey.NAME} anywhere, or run `kairu stop` in another terminal, to stop it." if has_key
          else f"Run `kairu stop` in another terminal to stop it ({key.error}).")
    try:
        while (outcome := run.wait(0.2)) is None:  # short waits, so Ctrl+C still works on Windows
            pass
    except KeyboardInterrupt:
        outcome = None
        print("Ctrl+C: ending the demo.")
    if outcome == "halted":
        requested = safemode.stop_requested_at(guardian.store) or time.time()
        print(f"Halted {time.time() - requested:.2f} s after the stop request. Kairu is now in Safe Mode; "
              "`kairu resume` to leave it.")
    elif outcome:
        print(f"demo.count {outcome}.")
    runner.close()
    key.close()
    return 0


def _hotkey(args, cfg) -> int:
    from kairu import hotkey, safemode
    store = _store(cfg)

    def pressed():
        count = safemode.emergency_stop(store, hotkey.NAME)
        print(f"{hotkey.NAME}: emergency stop sent (stop {count}). Kairu is in Safe Mode.", flush=True)

    key = hotkey.Hotkey(pressed)
    if not key.start():
        print(f"kairu: {key.error}", file=sys.stderr)
        return 1
    print(f"Holding {hotkey.NAME}: press it anywhere to stop every Kairu action. Ctrl+C here to quit.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    key.close()
    return 0


COMMANDS = {"status": _status, "resume": _resume, "pin": _pin, "request": _request, "audit": _audit,
            "demo": _demo, "hotkey": _hotkey}
