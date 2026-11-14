"""What Kairu tells you from its memory. It only reads data/memory.db, on this PC: no AI, nothing sent (MEMORY.md).

    told(data_dir, about)        "what do you remember (about X)": the lines, newest first
    about_me(data_dir, question) a question about something of yours ("what is my sister's name"): the line you told
                                 Kairu, or "" if it has none, and then the question goes on as before

Rules only: the same question always gets the same lines. The lines are your own words, shown as you said them.
"""

import re

from kairu.memory import store as memory

MOST_SHOWN = 20
MOST_ANSWER = 3
MINE = re.compile(r"(?:(?:kairu[\s,:!.-]*)?(?:please\s+)?(?:what|who|when|where|which|how old)(?:'s|\s+is|\s+are|\s+was|\s+were)?\s+my\s+(?P<a>.+)|"
                  r"(?:kairu[\s,:!.-]*)?(?:do|did|can)\s+you\s+(?:remember|know|recall|tell me)\s+my\s+(?P<b>.+)|"
                  r"(?:kairu[\s,:!.-]*)?(?:tell me|say)\s+my\s+(?P<c>.+))", re.IGNORECASE)
NONE_YET = "I don't remember anything yet. Say \"remember that ...\" and I'll keep it on this PC."


def told(data_dir, about: str = "") -> str:
    if not memory.exists(data_dir):
        return NONE_YET
    store = memory.MemoryStore(data_dir)
    facts = store.find(about) if about else store.all()
    if not facts:
        return f"I don't remember anything about {about}." if about else NONE_YET
    shown = facts[:MOST_SHOWN]
    more = f"\n... and {len(facts) - len(shown)} more." if len(facts) > len(shown) else ""
    lead = f"Here is what I remember about {about}:" if about else "Here is what I remember:"
    return "\n".join([lead, *[f"- {fact['text']}" for fact in shown]]) + more


def about_me(data_dir, question: str) -> str:
    asked = MINE.fullmatch(" ".join(question.split()).strip(" .!?"))
    if not asked:
        return ""
    if not memory.exists(data_dir):
        memory.MemoryStore(data_dir)
    thing = next(group for group in asked.groups() if group)
    facts = memory.MemoryStore(data_dir).find(thing)[:MOST_ANSWER]
    if not facts:  # "do you remember my ...": only Kairu's memory can say, so it says so here; other questions go on
        return f"I don't remember your {thing.strip(' ?.!')} yet. Say \"remember that ...\" and I'll keep it." if asked["b"] else ""
    if len(facts) == 1:
        return f"You told me: {facts[0]['text']}."
    return "\n".join(["You told me:", *[f"- {fact['text']}" for fact in facts]])
