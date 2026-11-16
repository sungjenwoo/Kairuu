"""`kairu team ...` on Main Kairu's PC (TEAM.md). Every one that changes or sends anything asks Guardian.

  kairu team add NAME "kairu-pair:1:..." CODE [--share 1]   make a Clone: on its laptop run `kairu device pair` first, then
                                                             give its offer and 6-digit code here ("yes" and your PIN)
  kairu team list                                            your Clones
  kairu team remove NAME                                     forget a Clone
  kairu team split "BRIEF" [--name NAME] [--deadline "YYYY-MM-DD HH:MM" | --hours H]
                                                             Main Kairu splits a project into tasks for the Clones
  kairu team show [PROJECT]                                  the team board: every task, its Clone, progress, slipping
  kairu team start [PROJECT]                                 run it: the Clones get their orders, each decided by its own
                                                             Guardian; `kairu stop` ends it with everything else
"""

import secrets
import sys
import time
from datetime import datetime


def add_parsers(commands) -> None:
    team = commands.add_parser("team", help="Clones: Main Kairu splits a project across Kairus on other laptops (TEAM.md)"
                               ).add_subparsers(dest="team_command", required=True)
    add = team.add_parser("add", help='make a Clone from the offer and code `kairu device pair` shows on its laptop ("yes" and your PIN)')
    add.add_argument("name", help="the Clone's name, such as Ravi-laptop")
    add.add_argument("offer", help="the kairu-pair:1:... text its laptop shows")
    add.add_argument("code", help="the 6-digit code its laptop shows")
    add.add_argument("--share", type=float, default=1.0, help="how much of a project it takes (1 even, 2 twice as much)")
    team.add_parser("list", help="your Clones")
    team.add_parser("remove", help="forget a Clone").add_argument("name")
    split = team.add_parser("split", help="Main Kairu splits a project into tasks for your Clones")
    split.add_argument("brief", help="the project, in a few sentences")
    split.add_argument("--name", default="", help="a short name for the project")
    split.add_argument("--deadline", default="", help='when it is due: "YYYY-MM-DD HH:MM" (your PC\'s time)')
    split.add_argument("--hours", type=float, default=0, help="or: due this many hours from now")
    team.add_parser("show", help="the team board").add_argument("project", type=int, nargs="?")
    team.add_parser("start", help="run a project: each Clone gets its orders").add_argument("project", type=int, nargs="?")


def _deadline(args) -> float:
    if args.hours:
        return time.time() + args.hours * 3600
    if args.deadline:
        return datetime.strptime(args.deadline.strip(), "%Y-%m-%d %H:%M").timestamp()
    return 0.0


def team(args, cfg) -> int:
    from kairu.cli import _act
    from kairu.team.board import board, lines
    from kairu.team.store import TeamStore
    which = args.team_command
    if which == "add":
        problem = _act(cfg, "team.add", {"name": args.name, "offer": args.offer, "code": args.code, "share": args.share},
                       high=True, seconds=120)
        print(problem or f"{args.name} is now a Clone. Split a project with `kairu team split \"...\"`.")
        return 1 if problem else 0
    if which == "list":
        clones = TeamStore(cfg.data_dir).clones()
        for clone in clones:
            seen = datetime.fromtimestamp(clone["seen"]).strftime("%d %b %H:%M") if clone["seen"] else "not yet"
            print(f"{clone['name']}  share {clone['share']:g}  heard from: {seen}")
        if not clones:
            print("No Clones yet. On the other laptop: `kairu device pair`; here: `kairu team add NAME \"OFFER\" CODE`.")
        return 0
    if which == "remove":
        problem = _act(cfg, "team.remove", {"name": args.name})
        print(problem or f"{args.name} removed.")
        return 1 if problem else 0
    if which == "split":
        try:
            deadline = _deadline(args)
        except ValueError:
            print('A deadline looks like "2026-11-18 10:00".', file=sys.stderr)
            return 2
        from kairu.brain.store import BrainStore
        ask = secrets.token_hex(8)
        problem = _act(cfg, "team.split", {"brief": args.brief, "name": args.name, "deadline": deadline, "ask": ask,
                                           "source": "pc"}, seconds=150)
        answer = BrainStore(cfg.data_dir).take_answer(ask)
        print(answer.text if answer else problem or "No split came back; Guardian's log says why.")
        return 0 if answer and answer.status == "answered" else 1
    if which == "show":
        print("\n".join(lines(board(cfg.data_dir, args.project))))
        return 0
    if which == "start":
        from kairu import channel
        from kairu.client import GuardianClient
        from kairu.guardian import Action, Refused
        number = args.project or TeamStore(cfg.data_dir).latest()
        if not number:
            print("No project yet: `kairu team split \"...\"` first.")
            return 1
        try:
            GuardianClient(cfg).run(Action("team.run", {"project": number}))
        except (Refused, channel.ChannelError) as why:
            print(f"Not started: {why}")
            return 1
        print(f"Project {number} started. Watch it with `kairu team show` or on the workspace's Clones page.")
        return 0
    return 2
