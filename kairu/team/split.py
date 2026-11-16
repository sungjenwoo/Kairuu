"""Main Kairu splits a project (TEAM.md): what the brain is told, and how its answer is read.

    instructions(clones, minutes)  the brain's instructions: the Clones and their shares, the time left, and the only kind of
                                   orders a task may hold (plain orders the bar already knows, one per line)
    parse(text, clones)            the brain's answer, read strictly: JSON only, 1 to MOST_TASKS tasks, each for a Clone that
                                   exists, with 1 to MOST_ORDERS short orders, a "done" check, the tasks it waits for (earlier
                                   ones only, so there is no loop) and its minutes. Anything else: no split.

What a split cannot do, whatever the AI writes: name a Clone you have not added; send an approval, a PIN or a "yes" (an
order is only words, and each Clone's own Guardian decides every step, with "yes" and that laptop's PIN for High); run
anything on Main Kairu's PC (a split is only kept in data/team.db until you start it).
"""

import json
import re

MOST_TASKS = 8
MOST_ORDERS = 4
LONGEST_ORDER = 240
LONGEST_TITLE = 80
LONGEST_DONE = 160
FORBIDDEN = re.compile(r"\b(?:pin|password|passcode|otp)\b|^\s*(?:yes|y|approve)\s*$", re.I)

EXAMPLES = (
    "open notepad",
    "type Welcome to our shop in notepad",
    "save it in notepad",
    "make a file called homepage.txt saying Hero line: Fresh bread every morning",
    "open file homepage.txt",
    "google best colours for a bakery website",
    "open youtube",
    "research the top 3 bakery websites in Hyderabad",
    "what is a good tagline for a bakery",
    "close notepad",
)


class NoSplit(Exception):
    pass


def instructions(clones: list[dict], minutes: float | None) -> str:
    team = "; ".join(f'"{clone["name"]}" (share {clone["share"]:g})' for clone in clones)
    time_left = f"about {int(minutes)} minutes until the deadline" if minutes else "no deadline given"
    return (
        "You are Main Kairu, the lead of a team of AI teammates called Clones, each a Kairu on an employee's laptop. "
        "Split the project you are given into tasks, one Clone per task, so the team finishes before the deadline. "
        f"The Clones are: {team}. A share of 2 means that Clone takes about twice the work of a share of 1. Time: {time_left}.\n"
        "Each task has orders: short plain commands that the Clone's laptop already understands, one per order, such as: "
        + " | ".join(EXAMPLES) + ". "
        "Only use orders like these: open or close an app, type words in an app, save in an app, make a text file with words, "
        "open a file, google something, open a website, research a question or ask a question. Never an order with a PIN, a "
        "password, money, a purchase, installing, deleting or a terminal.\n"
        "Answer with JSON only, no other words: "
        '{"tasks": [{"title": "...", "clone": "<a Clone\'s name>", "orders": ["...", "..."], '
        '"done": "how we know it is done", "after": [<numbers of earlier tasks it waits for, 1 is the first>], "minutes": 10}]}. '
        f"At most {MOST_TASKS} tasks, at most {MOST_ORDERS} orders each, every order under {LONGEST_ORDER} characters. "
        "The clone field must be exactly one of the Clones' names above, as written. "
        "Give every Clone at least one task when there is enough work. Keep titles short."
    )


def _text(value, longest: int, what: str) -> str:
    if not isinstance(value, str):
        raise NoSplit(f"a task's {what} is not text")
    value = " ".join(value.split())
    if not value or len(value) > longest:
        raise NoSplit(f"a task's {what} is empty or longer than {longest} characters")
    return value


def parse(text: str, clones: list[dict]) -> list[dict]:
    found = re.search(r"\{.*\}", text or "", re.S)  # an AI may still wrap its JSON in a few words or a code fence
    if not found:
        raise NoSplit("the answer was not JSON")
    try:
        data = json.loads(found.group(0))
    except ValueError:
        raise NoSplit("the answer was not JSON") from None
    tasks = data.get("tasks") if isinstance(data, dict) else None
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= MOST_TASKS:
        raise NoSplit(f"a split has 1 to {MOST_TASKS} tasks")
    names = {clone["name"].lower(): clone["name"] for clone in clones}

    def which(said) -> str | None:
        """The Clone a task names. An AI may write another name for it ("Clone 1", "Main Kairu"): with one Clone that is it,
        and "Clone N" is the Nth. Only ever one of your own Clones; anything else is no split."""
        said = str(said or "").strip()
        if said.lower() in names:
            return names[said.lower()]
        if len(clones) == 1:
            return clones[0]["name"]
        found = re.fullmatch(r"(?:clone|teammate|member)\s*#?\s*(\d)", said, re.I)
        if found and 1 <= int(found.group(1)) <= len(clones):
            return clones[int(found.group(1)) - 1]["name"]
        return None
    out = []
    for number, task in enumerate(tasks, 1):
        if not isinstance(task, dict) or set(task) - {"title", "clone", "orders", "done", "after", "minutes"}:
            raise NoSplit(f"task {number} has parts a task doesn't have")
        clone = which(task.get("clone"))
        if clone is None:
            raise NoSplit(f"task {number} is for a Clone you haven't added")
        orders = task.get("orders")
        if not isinstance(orders, list) or not 1 <= len(orders) <= MOST_ORDERS:
            raise NoSplit(f"task {number} needs 1 to {MOST_ORDERS} orders")
        orders = [_text(order, LONGEST_ORDER, "order") for order in orders]
        if any(FORBIDDEN.search(order) for order in orders):
            raise NoSplit(f"task {number} has an order with a PIN, a password or an approval in it")
        after = task.get("after", [])
        if not isinstance(after, list) or any(type(n) is not int or not 1 <= n < number for n in after):
            raise NoSplit(f"task {number} may wait only for earlier tasks")
        minutes = task.get("minutes", 10)
        if type(minutes) not in (int, float) or not 1 <= minutes <= 600:
            raise NoSplit(f"task {number}'s minutes must be 1 to 600")
        out.append({"title": _text(task.get("title"), LONGEST_TITLE, "title"), "clone": clone, "orders": orders,
                    "done": _text(task.get("done") or "its orders all finished", LONGEST_DONE, "done check"),
                    "after": sorted(set(after)), "minutes": float(minutes)})
    return out
