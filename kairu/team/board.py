"""The team board (TEAM.md): what Main Kairu shows the manager about a project, from data/team.db only. Read only.

For each task: its Clone, its state, how far it has got, what its Clone last said, and whether it is slipping. A task is
slipping when it isn't done and either its planned end has passed or, at the pace so far, it would end after the deadline.
The plan is simple: from the project's start, each Clone does its tasks in order, and a task starts when the tasks it
waits for are done; a task takes its minutes.
"""

import time

from kairu.team.store import DONE, SENT, TeamStore, exists

QUIET_SECONDS = 600


def board(data_dir, project: int | None = None, now: float | None = None) -> dict:
    now = now or time.time()
    if not exists(data_dir):
        return {"clones": [], "projects": [], "project": None}
    store = TeamStore(data_dir)
    clones = [{"name": clone["name"], "share": clone["share"], "seen": clone["seen"],
               "quiet": not clone["seen"] or now - clone["seen"] > QUIET_SECONDS} for clone in store.clones()]
    projects = [{"number": p["number"], "name": p["name"], "state": p["state"], "deadline": p["deadline"]}
                for p in store.projects()[:20]]
    number = project or store.latest()
    if not number or store.project(number) is None:
        return {"clones": clones, "projects": projects, "project": None}
    info = store.project(number)
    tasks = store.tasks(number)
    start = info["started"] or now
    planned, expected = {}, {}
    free_planned, free_expected = {}, {}
    for task in tasks:
        clone, length = task["clone"], task["minutes"] * 60
        begin = max([free_planned.get(clone, start)] + [planned[a] for a in task["after"] if a in planned])
        planned[task["number"]] = begin + length
        free_planned[clone] = planned[task["number"]]
        if task["state"] == DONE:
            end = task["finished"] or now
        else:
            share_left = 1 - task["step"] / max(len(task["orders"]), 1)
            begin = max([free_expected.get(clone, start)] + [expected[a] for a in task["after"] if a in expected])
            if task["state"] == SENT and task["started"]:
                begin = max(begin, task["started"])
            end = max(begin + length, now + length * share_left)
        expected[task["number"]] = end
        free_expected[clone] = max(free_expected.get(clone, start), end)
    deadline = info["deadline"]
    shown = []
    for task in tasks:
        late = task["state"] != DONE and (now > planned[task["number"]] or bool(deadline and expected[task["number"]] > deadline))
        shown.append({"number": task["number"], "title": task["title"], "clone": task["clone"], "state": task["state"],
                      "step": task["step"], "orders": task["orders"], "done_check": task["done"], "after": task["after"],
                      "minutes": task["minutes"], "last": task["last"], "slipping": late,
                      "planned_end": planned[task["number"]], "expected_end": expected[task["number"]]})
    total = sum(len(task["orders"]) for task in tasks) or 1
    finished = sum(len(task["orders"]) if task["state"] == DONE else task["step"] for task in tasks)
    projected = max(expected.values()) if expected else now
    return {"clones": clones, "projects": projects, "now": now, "project": {
        "number": number, "name": info["name"], "state": info["state"], "deadline": deadline, "started": info["started"],
        "progress": round(100 * finished / total), "done": sum(task["state"] == DONE for task in tasks), "tasks_total": len(tasks),
        "projected_end": projected, "at_risk": bool(deadline and projected > deadline and info["state"] != "done"),
        "slipping": sum(task["slipping"] for task in shown), "tasks": shown}}


def lines(view: dict) -> list[str]:
    """The board as plain lines, for `kairu team show`."""
    out = []
    clones = ", ".join(f"{c['name']}{' (not heard from)' if c['quiet'] else ''}" for c in view["clones"]) or "none yet"
    out.append(f"Clones: {clones}")
    project = view.get("project")
    if not project:
        out.append("No project yet: `kairu team split \"<the project brief>\" --deadline \"YYYY-MM-DD HH:MM\"`.")
        return out
    when = time.strftime("%d %b %H:%M", time.localtime(project["deadline"])) if project["deadline"] else "none"
    flag = "  AT RISK" if project["at_risk"] else ""
    out.append(f"Project {project['number']}: {project['name']} [{project['state']}]  {project['progress']}%  "
               f"{project['done']}/{project['tasks_total']} tasks done  deadline {when}{flag}")
    marks = {"done": "✓", "working": "▶", "waiting": "·", "blocked": "!"}
    for task in project["tasks"]:
        late = "  SLIPPING" if task["slipping"] else ""
        out.append(f"  {marks.get(task['state'], '?')} {task['number']}. {task['title']} → {task['clone']} "
                   f"[{task['state']} {task['step']}/{len(task['orders'])}]{late}")
        if task["last"]:
            out.append(f"       {task['last'][:150]}")
    return out
