"""The kairu command.

  kairu guardian run               start Guardian: its own program, in the background, with no window
  kairu guardian quit              end the Guardian program; Kairu then refuses every request
  kairu status                     Guardian running or not; Safe Mode, PIN, policy, switches, audit log
  kairu stop                       emergency stop: halt every running action, then Safe Mode
  kairu resume                     leave Safe Mode ("yes" and your PIN), through Guardian
  kairu pin set                    set or change your PIN, through Guardian
  kairu request ACTION [key=value] ask Guardian about one action; High tier asks for "yes" and the PIN
  kairu audit verify               check the audit log's hash chain and compare it with the anchor
  kairu audit reanchor             accept the audit log as it is now, after a problem ("yes" and your PIN)
  kairu audit show [-n 20]         the newest audit rows
  kairu demo [--seconds 60]        Guardian runs a harmless counting action, to try the stop and Ctrl+Alt+K
  kairu hotkey                     hold Ctrl+Alt+K (Windows) until you press Ctrl+C

Requests, approvals, actions, resume, the PIN and re-anchoring go to the Guardian program over its
private channel (kairu/client.py); if it is not running, they are refused. Guardian starts every
action itself. `kairu stop` and Ctrl+Alt+K need only the database, so they work without Guardian.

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
    guardian = commands.add_parser("guardian", help="the Guardian program").add_subparsers(dest="guardian_command", required=True)
    guardian.add_parser("run", help="start Guardian in the background, with no window")
    guardian.add_parser("quit", help="end the Guardian program; Kairu then refuses every request")
    commands.add_parser("status", help="show whether Guardian runs, Safe Mode, PIN, policy, switches and the audit log")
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
    demo = commands.add_parser("demo", help="Guardian runs a harmless counting action, to try the emergency stop")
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


def _guardian(args, cfg) -> int:
    from kairu import channel, client
    if args.guardian_command == "run":
        try:
            state, started = client.start_guardian(cfg, args.config or kairu_config.config_path())
        except channel.ChannelError as error:
            print(f"Guardian was not started: {error}.")
            return 1
        print(f"Guardian is {'running' if started else 'already running'} (process {state['pid']}), in the background "
              "with no window. Kairu asks it for every decision; `kairu guardian quit` ends it.")
        return 0
    try:
        client.quit_guardian(cfg)
    except channel.NotRunning:
        print("Guardian is not running.")
        return 0
    except channel.ChannelError as error:
        print(f"Guardian was not asked to quit: {error}.")
        return 1
    print("Guardian has quit. Kairu refuses every request until you run `kairu guardian run`.")
    return 0


def _status(args, cfg) -> int:
    from kairu import audit, channel
    from kairu.client import GuardianClient, unavailable
    try:
        state = GuardianClient(cfg).status()
        running = f"running (process {state['pid']}); every decision is made there"
    except channel.ChannelError as error:
        state = _state_on_disk(cfg)
        running = f"{unavailable(error)}. What follows is read from the files"
    on_off = lambda enabled, name: "on" if enabled else f"off ({name}.enabled: false)"
    mode = f"Safe Mode ({state['safe_reason']})" if state["mode"] == "safe" else "normal"
    policy = state["policy"]
    policy = (f"{policy['file']}, {policy['actions']} actions" if "actions" in policy
              else f"NOT READ, so every action is denied: {policy['error']}")
    verdict = state["audit"]
    chain = (f"{verdict['rows']} rows, chain intact, anchor agrees" if verdict["ok"]
             else f"PROBLEM ({audit.LABELS.get(verdict['kind'], verdict['kind'])}): {verdict['problem']}")
    running_now = state.get("running")
    actions = ("none: they run only inside Guardian" if running_now is None
               else ", ".join(f"{run['action']} (run {run['run']}, process {run['pid']})" for run in running_now)
               or "none running")
    print("Kairu Guardian")
    print(f"  Guardian:  {running}")
    print(f"  actions:   {actions}")
    print(f"  mode:      {mode}")
    print(f"  PIN:       {'set' if state['pin_set'] else 'not set (run `kairu pin set`)'}")
    print(f"  policy:    {policy}")
    print(f"  voice:     {on_off(state['voice'], 'voice')}")
    print(f"  research:  {on_off(state['research'], 'research')}")
    print(f"  audit log: {chain}")
    print(f"  data:      {state['data']}")
    return 0


def _state_on_disk(cfg) -> dict:
    """What the files say, for `kairu status` while Guardian is not running. Reads only."""
    from kairu import policy
    from kairu.guardian_program import describe
    try:
        rules, error = policy.load(cfg.policy_path), ""
    except policy.PolicyError as problem:
        rules, error = None, str(problem)
    return describe(_store(cfg), cfg, rules, error)


def _resume(args, cfg) -> int:
    from kairu import approval, channel
    from kairu.client import GuardianClient, unavailable
    guardian = GuardianClient(cfg)
    try:
        state = guardian.status()
    except channel.ChannelError as error:
        print(f"Not resumed: {unavailable(error)}.")
        return 1
    if state["mode"] != "safe":
        print("Kairu is not in Safe Mode.")
        return 0
    print(f"Kairu is in Safe Mode: {state['safe_reason']}.")
    return 0 if approval.ask_resume(guardian) else 1


def _pin(args, cfg) -> int:
    from kairu import channel, pin
    from kairu.client import GuardianClient, unavailable
    from kairu.guardian import Refused
    guardian = GuardianClient(cfg)
    try:
        state = guardian.status()  # before you type anything: is Guardian there to take it?
    except channel.ChannelError as error:
        print(f"Not changed: {unavailable(error)}.")
        return 1
    current = getpass.getpass("Current PIN: ") if state["pin_set"] else None
    new = getpass.getpass(f"New PIN (at least {pin.MIN_LENGTH} characters): ")
    if getpass.getpass("New PIN again: ") != new:
        print("The two PINs are different; nothing was changed.")
        return 1
    try:
        guardian.set_pin(new, current)
    except Refused as error:
        print(f"Not changed: {error}")
        return 1
    print("PIN saved (only its Argon2id hash is stored).")
    return 0


def _request(args, cfg) -> int:
    from kairu import approval
    from kairu.client import GuardianClient
    from kairu.guardian import Action, Verdict
    details = dict(item.split("=", 1) if "=" in item else (item, "") for item in args.details)
    guardian = GuardianClient(cfg)
    decision = guardian.check(Action(args.action, details))
    print(f"Guardian: {decision.verdict} ({decision.reason})")
    if decision.verdict is Verdict.NEEDS_APPROVAL and approval.ask(guardian, decision) is None:
        return 1
    if decision.verdict is Verdict.DENY:
        return 1
    print("Nothing runs: `kairu request` only asks. Guardian runs only the actions it has code for, so far just "
          "demo.count (`kairu demo`).")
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
        return _reanchor(store, cfg)
    for row in audit.tail(store, args.n):
        print(f"{row['id']:>5}  {row['ts']}  {row['kind']:<14} {row['action'] or '':<22} {row['decision'] or '':<15} "
              f"{row['details']}")
    return 0


def _reanchor(store, cfg) -> int:
    from kairu import audit, channel
    from kairu.approval import read_answer
    from kairu.client import GuardianClient, unavailable
    from kairu.guardian import Refused
    verdict = audit.verify(store)  # what you are asked to accept; Guardian checks it again itself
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
    guardian = GuardianClient(cfg)
    try:
        guardian.status()  # before you type the PIN: is Guardian there to take it?
    except channel.ChannelError as error:
        print(f"Not re-anchored: {unavailable(error)}.")
        return 1
    try:
        guardian.reanchor(answer, read_answer(getpass.getpass, "Your Kairu PIN: "))
    except Refused as error:
        print(f"Not re-anchored: {error}")
        return 1
    print("Re-anchored: the anchor now matches the audit log.")
    return 0


def _demo(args, cfg) -> int:
    """Guardian runs demo.count. If Guardian is not running, the demo starts it, and ends it again afterwards."""
    from kairu import channel, client
    guardian = client.GuardianClient(cfg)
    started_here = False
    try:
        guardian.status()
    except channel.NotRunning:
        try:
            state, started_here = client.start_guardian(cfg, args.config or kairu_config.config_path())
        except channel.ChannelError as error:
            print(f"Guardian refused demo.count: Guardian is not running, and could not be started ({error}).")
            return 1
        print(f"Guardian was not running, so the demo started it (process {state['pid']}); it ends again with the demo.")
    except channel.ChannelError as error:
        print(f"Guardian refused demo.count: {client.unavailable(error)}.")
        return 1
    try:
        return _demo_watch(args, cfg, guardian)
    finally:
        if started_here:
            try:
                client.quit_guardian(cfg)
            except channel.ChannelError as error:
                print(f"kairu: the Guardian this demo started did not quit ({error}); `kairu guardian quit` ends it.",
                      file=sys.stderr)


def _demo_watch(args, cfg, guardian) -> int:
    from kairu import hotkey, safemode
    from kairu.guardian import Action, Refused
    store = _store(cfg)  # for the stop, which needs only the database, and for timing it
    key = hotkey.Hotkey(lambda: safemode.emergency_stop(store, hotkey.NAME))
    has_key = key.start()
    try:
        try:
            run = guardian.run(Action("demo.count", {"seconds": args.seconds, "quiet": True}))
        except Refused as refusal:
            print(f"Guardian refused demo.count: {refusal}")
            return 1
        print(f"demo.count is running inside Guardian (process {run['pid']}) for {args.seconds:g} s.")
        print(f"Press {hotkey.NAME} anywhere, or run `kairu stop` in another terminal, to stop it." if has_key
              else f"Run `kairu stop` in another terminal to stop it ({key.error}).")
        started, shown = time.monotonic(), 0
        try:
            while (outcome := guardian.run_status(run["run"])["outcome"]) is None:
                if (elapsed := int(time.monotonic() - started)) > shown:
                    shown = elapsed
                    print(f"  demo.count: {elapsed} s", flush=True)
                time.sleep(0.2)  # short waits, so Ctrl+C still works on Windows
        except KeyboardInterrupt:
            print("Ctrl+C: ending the demo.")
            try:
                guardian.end(run["run"])
            except Refused:
                pass  # it had ended already
            return 0
        except Refused as refusal:
            print(f"Lost touch with Guardian: {refusal}. Run `kairu stop` to be sure the demo has stopped.")
            return 1
        if outcome == "halted":
            requested = safemode.stop_requested_at(store) or time.time()
            print(f"Halted {time.time() - requested:.2f} s after the stop request. Kairu is now in Safe Mode; "
                  "`kairu resume` to leave it.")
        else:
            print(f"demo.count {outcome}.")
        return 0
    finally:
        key.close()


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


COMMANDS = {"guardian": _guardian, "status": _status, "resume": _resume, "pin": _pin, "request": _request,
            "audit": _audit, "demo": _demo, "hotkey": _hotkey}
