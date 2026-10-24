"""T3 — Which kind of turn this is, and what the spike keeps between turns.

  during a lesson   "yes" / "got it" ends it; "say it more simply" explains it again
  "tell me more"    more detail on the last topic, from its top 2 pages     (followup.py)
  "why?"            the reasons behind the last answer, from the same pages (followup.py)
  "explain ..."     a short lesson in simple words                          (teach.py)
  sums              worked out at once, nothing leaves the PC               (facts.py)
  ages, days until  the date is looked up, the code does the sum            (facts.py)
  anything else     an approved search and a short answer                   (research.py)

A Session lives in memory for one run of the spike. It holds only the last topic
and any lesson in progress, never writes them to disk, and is gone when you quit.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date

from spike import facts, followup, research, settings, teach


@dataclass
class Session:
    model: str = settings.LLM_MODEL
    confirm: bool = True  # ask before each search
    find: Callable | None = None  # replaces research.find_evidence; quality.py shares one search between models
    topic: followup.Topic | None = None  # the last thing looked up, for "tell me more" and "why?"
    lesson: teach.Lesson | None = None  # a lesson waiting for "yes" or "say it more simply"


def respond(text: str, session: Session, on_wait=None, today: date | None = None) -> research.Answer:
    """Answer one turn. on_wait() is called when a slow step starts (a search, or the model alone)."""
    today = today or date.today()
    model = session.model

    if session.lesson:
        if teach.is_done(text):
            session.lesson = None
            return research.Answer(spoken_text=teach.SAY_DONE, model=model, kind="teach_done")
        if teach.wants_simpler(text):
            return _slow(on_wait, lambda: teach.simpler(session.lesson, model, today))
        session.lesson = None  # anything else is a new question
    elif teach.wants_simpler(text, in_lesson=False) and session.topic:
        topic = session.topic  # "say it more simply" after an ordinary answer turns it into a lesson
        session.lesson = teach.Lesson(topic.question, topic.evidence, list(topic.said))
        return _slow(on_wait, lambda: teach.simpler(session.lesson, model, today))

    if followup.is_more(text) or followup.is_why(text):
        why = followup.is_why(text)
        if session.topic is None:
            return followup.expand(None, model, why, today)
        return _slow(on_wait, lambda: followup.expand(session.topic, model, why, today))

    topic = teach.topic_of(text)
    if topic:
        reply, session.lesson = teach.start(topic, model, session.confirm, on_wait, session.find, today)
        if session.lesson:
            session.topic = followup.Topic(topic, session.lesson.evidence, list(session.lesson.said))
        return reply

    spoken = facts.direct(text, today)
    if spoken:
        return research.Answer(spoken_text=spoken, model=model, kind="computed")

    reply = facts.lookup(text, model, session.confirm, on_wait, session.find, today) or research.answer(
        text, model, session.confirm, on_wait, session.find, today
    )
    if reply.evidence and not reply.error:
        session.topic = followup.Topic(text, reply.evidence, [reply.spoken_text])
    return reply


def _slow(on_wait, step):
    if on_wait:
        on_wait()
    return step()
