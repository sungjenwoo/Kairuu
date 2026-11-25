"""The workspace's Builder page (BUILDER.md "The Builder page"): what data/builder.db holds, read only, as plain data.

    skills    the skills Forge kept (name, the orders they answer, their steps as Kairu describes them), and which Clones
              each was shared with
    offered   on a Clone: the skills Main Kairu shared with this laptop, waiting for "learn the shared skill ..."
    paths     the newest Five Paths: the task, "done when", each path's style, score, the judge's reason and its steps, best
              first, and the dropped ones with why; "open" while "run path N" can still pick it (PATHS_MINUTES)
    builds    the newest things Builder powers made (folder, kind, when, how many files)

Nothing here changes anything or is a permission. The page shows it as text (never markup) and only says which order to
say; every order still goes through the task core and Guardian. Without data/builder.db there is nothing to show, and
nothing is made.
"""

import json
import time

from kairu.build.store import PATHS_MINUTES, BuilderStore, exists
from kairu.tasks import plan as planner

MOST_BUILDS = 8


def _steps(steps) -> list[str]:
    out = []
    for step in steps or []:
        action, details = (step["action"], step["details"]) if isinstance(step, dict) else step
        try:
            out.append(planner.describe(action, details))
        except Exception:  # a step Kairu can't describe any more: its name only
            out.append(str(action))
    return out


def view(data_dir) -> dict:
    empty = {"skills": [], "offered": [], "paths": None, "builds": [], "lessons": 0}
    if not exists(data_dir):
        return empty
    store = BuilderStore(data_dir)
    shared: dict[str, list[str]] = {}
    for row in store.shares():
        shared.setdefault(row["name"], []).append(row["clone"])
    skills = [{"name": r["name"], "says": r["says"], "steps": _steps(r["steps"]), "shared_with": sorted(shared.get(r["name"], []))}
              for r in store.skills()]
    offered = [{"name": item["recipe"]["name"], "says": item["recipe"]["says"], "steps": _steps(item["recipe"]["steps"]),
                "at": item["at"]} for item in store.offered()]
    with store.connect() as db:
        newest = db.execute("SELECT at, task, done, paths, ranked FROM paths ORDER BY id DESC LIMIT 1").fetchone()
        builds = db.execute("SELECT folder, at, kind, files FROM builds ORDER BY at DESC LIMIT ?", (MOST_BUILDS,)).fetchall()
        lessons = db.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
    paths = None
    if newest:
        at, task, done, raw, ranked = newest
        try:
            listed, order = json.loads(raw), json.loads(ranked)
        except ValueError:
            listed, order = [], []
        shown = []
        for place, number in enumerate(order, 1):
            if not 1 <= number <= len(listed):
                continue
            path = listed[number - 1]
            shown.append({"number": number, "best": place == 1, "style": path.get("style", ""), "score": path.get("score", 0),
                          "why": path.get("why", ""), "steps": _steps(path.get("steps"))})
        dropped = [{"number": number, "style": path.get("style", ""), "why": path.get("why_not") or "it didn't pass the rule checks"}
                   for number, path in enumerate(listed, 1) if number not in order]
        paths = {"task": task, "done": done, "at": at, "open": at >= time.time() - PATHS_MINUTES * 60, "ranked": shown,
                 "dropped": dropped}
    made = []
    for folder, at, kind, files in builds:
        try:
            count = len(json.loads(files))
        except ValueError:
            count = 0
        made.append({"folder": folder, "at": at, "kind": kind, "files": count})
    return {"skills": skills, "offered": offered, "paths": paths, "builds": made, "lessons": lessons}
