"""The Model Gateway: one front door for every question (BRAIN.md "B1 — The Model Gateway").

    ask(question, source)                 route it (kairu/brain/router.py): L0 answers here; a request to do
                                          something goes to Guardian as that action; L4 is not built yet; L3
                                          goes through the privacy filter, then to the first ready provider
    send_private(question, provider, ...) the same question after you approved sending it to that provider

What ask() does with an L3 question:

    secret                       not sent, ever (ADR-005); the answer says why, in a label, never the secret
    personal                     not sent: it waits for your approval (brain.send_private, High), on a screen
                                 that shows the exact text and the provider it would go to
    public, option A on          sent to the first ready provider in brain.providers; at a free limit Kairu
                                 switches to the next one, waits a few seconds if one frees up that soon, or
                                 tells you when to ask again ("no tricks": one try per provider per question)
    public, option A off         waits for your approval, like a personal question

An approved send goes only to the provider you approved: if that one is at its limit, Kairu tells you and
sends nothing elsewhere. Every send passes the backstop scanner on the exact text that leaves
(kairu/brain/providers.py). Kairu adds a short note when the answer may be out of date, because the AI
answers from what it already knows (live search comes with Phase E).

The Gateway is the Reasoning brain's front door (ADR-011): it only thinks and answers. It never runs an
action; the only things it asks Guardian are its status and a decision (`check`) on a request to do
something, which it reports and never carries out.
"""

import re
import time
from dataclasses import dataclass, field

from kairu import channel
from kairu.brain import keys, privacy, router, rules
from kairu.brain.providers import (PROVIDERS, Backstopped, KeyRefused, Limited, ProviderError, Unreachable, chat)
from kairu.brain.store import BrainStore
from kairu.brain.usage import clock
from kairu.protect.sealed import SealBroken

ANSWERED, NEEDS_APPROVAL, REFUSED, NOT_SENT = "answered", "needs_approval", "refused", "not_sent"
LONGEST_QUESTION = 2000
WAIT_SECONDS = 5  # a provider free again within this long is waited for, once
LONGEST_ANSWER = 1200
KEY_REFUSED = 10 * 365 * 86400  # left alone until you add its key again
OFFER = re.compile(r"(?<=[.!?…])\s*(?=(?:Want|Would you like|Do you want|Shall I|Should I)\b[^\n]*\?$)")

SYSTEM = (
    "You are Kairu, a warm personal assistant who answers like a kind teacher: correct, short and easy to understand.\n"
    "- First line: the answer itself, in one short sentence. For a question like \"who is ...\", give just the name "
    "and role.\n"
    "- Then, only if it helps, one short follow-up offer on its own line, as a question, like \"Want to know more "
    "about ...?\"\n"
    "- No lists, headings or long explanations unless the person asks for them.\n"
    "- Do not mention your training data or knowledge date; Kairu adds that note itself.\n"
    "- You cannot do anything on the person's computer or phone, and you never say that you did.\n"
    "- If you are not sure, say so in a few words.\n"
    "- Reply in the language of the question.")
DATED_NOTE = "(This may be out of date: I answer from what I already know, and live search comes with Phase E.)"
TEAM = ("That needs team mode (L4: several agents and deep research), which comes with Phase G. "
        "I can answer a short question about it now, if you like.")


@dataclass(frozen=True)
class Result:
    status: str  # ANSWERED, NEEDS_APPROVAL, REFUSED or NOT_SENT
    level: str  # L0, L3 or L4
    text: str = ""  # the answer, or what to tell you
    provider: str = ""  # who answered, or (needs approval) where it would go
    note: str = ""  # a switch, or why not
    reasons: tuple[str, ...] = ()  # the privacy filter's labels
    seconds: float = 0.0
    route: router.Route | None = field(default=None, compare=False)


class Gateway:
    def __init__(self, data_dir, settings: dict | None = None, transport=None, ask_guardian=None,
                 clock_now=time.time, sleep=time.sleep):
        self.data_dir, self.settings = str(data_dir), dict(settings or {})
        self.store = BrainStore(data_dir)
        self.transport, self.now, self.sleep = transport, clock_now, sleep
        self.ask_guardian = ask_guardian or (lambda message: channel.request(self.data_dir, message, timeout=10))

    @property
    def order(self) -> list[str]:
        return [name for name in self.settings.get("providers") or list(PROVIDERS) if name in PROVIDERS]

    # --- a question ----------------------------------------------------------------------------

    def ask(self, question: str, source: str) -> Result:
        started = self.now()
        question = question.strip()
        if not question or len(question) > LONGEST_QUESTION:
            return Result(REFUSED, "L0", f"A question is 1 to {LONGEST_QUESTION} characters long.")
        previous = self.store.context(source)
        route = router.route(question, previous)
        if route.kind == "rule":
            text = rules.answer(route.name, self.data_dir, self.settings, source, self.ask_guardian)
            return Result(ANSWERED, "L0", text, seconds=self.now() - started, route=route)
        if route.kind == "action":
            return Result(ANSWERED, "L0", self.hand_to_guardian(route.name), seconds=self.now() - started, route=route)
        if route.kind == "team":
            return Result(ANSWERED, "L4", TEAM, note="team mode comes with Phase G", route=route)
        verdict = route.privacy
        if verdict.secret:
            self.store.forget_context(source)
            return Result(REFUSED, "L3", f"Not sent: it has {verdict.why()}. Secrets never leave this PC, "
                                         "not even with your approval.", reasons=verdict.reasons, route=route)
        if verdict.personal or not self.settings.get("public_to_cloud"):
            self.store.forget_context(source)
            reasons = verdict.reasons or ("you set brain.public_to_cloud: false, so every cloud send waits for you",)
            where = self.first_ready()
            return Result(NEEDS_APPROVAL, "L3", "", where, reasons=reasons, route=route)
        messages = self.messages(question, previous if route.follow_up else None)
        result = self._send(messages, self.order, route.dated, started)
        if result.status == ANSWERED:
            self.store.keep_context(source, question if not route.follow_up else f"{previous[0]} / {question}",
                                    result.text)
        return Result(result.status, "L3", result.text, result.provider, result.note, (), result.seconds, route)

    def send_private(self, question: str, provider: str, source: str) -> Result:
        """You approved sending this question to this provider ("yes" and your PIN): send it there, and only there."""
        started = self.now()
        question = question.strip()
        if provider not in PROVIDERS:
            return Result(REFUSED, "L3", f"{provider[:30]!r} is not a provider Kairu knows.")
        verdict = privacy.classify(question)
        if verdict.secret:  # never, even with your approval
            return Result(REFUSED, "L3", f"Not sent: it has {verdict.why()}. Secrets never leave this PC, "
                                         "not even with your approval.", reasons=verdict.reasons)
        self.store.forget_context(source)  # a personal exchange is never kept for follow-ups
        result = self._send(self.messages(question), [provider], router.DATED.search(question) is not None, started,
                            pinned=True)
        return Result(result.status, "L3", result.text, result.provider, result.note, verdict.reasons, result.seconds)

    @staticmethod
    def messages(question: str, previous: tuple[str, str] | None = None) -> list[dict]:
        before = [{"role": "user", "content": previous[0]}, {"role": "assistant", "content": previous[1]}] if previous else []
        return [{"role": "system", "content": SYSTEM}, *before, {"role": "user", "content": question}]

    def first_ready(self) -> str:
        """The provider a question would go to now (for the approval screen), the first one set up, or ""."""
        now = self.now()
        with_keys = [name for name in self.order if keys.has(self.data_dir, name)]
        for name in with_keys:
            limit = self.store.limit(name)
            if not limit or limit.until <= now:
                return name
        return with_keys[0] if with_keys else ""

    # --- a request to do something ---------------------------------------------------------------

    def hand_to_guardian(self, action: str) -> str:
        """A request to DO something: Guardian decides it as that action, by its tier. Nothing runs from a question."""
        try:
            reply = self.ask_guardian({"op": "check", "action": action, "details": {}})
        except channel.ChannelError:
            return f"That would be {action}, and Guardian could not be asked, so nothing was done."
        verdict, tier, reason = reply.get("verdict"), reply.get("tier") or "?", reply.get("reason") or ""
        if verdict == "deny":
            return f"That would be {action} ({tier}). Guardian refused it: {reason.rstrip('.')}. Nothing ran."
        if verdict == "needs_approval":
            return (f"That would be {action}: {tier} tier, so it needs \"yes\" and your PIN at the PC, and Kairu has no "
                    "code that does it from a question. Nothing ran.")
        return f"That would be {action} ({tier}: allowed), but Kairu can't do that from a question yet. Nothing ran."

    # --- sending -------------------------------------------------------------------------------

    def _send(self, messages: list[dict], names: list[str], dated: bool, started: float, pinned: bool = False,
              waited: bool = False) -> Result:
        cap = int(self.settings.get("daily_cap") or 0)
        if cap and self.store.questions_today() >= cap:
            return Result(NOT_SENT, "L3", f"Not sent: you set a cap of {cap} cloud questions a day (brain.daily_cap), "
                                          "and today's are used. Fixed questions (L0) still work.")
        skipped, soonest = [], None
        models = self.settings.get("models") or {}
        for name in names:
            provider = PROVIDERS[name]
            try:
                stored = keys.load(self.data_dir, name)
            except SealBroken as error:
                skipped.append(f"{provider.label}: its key could not be read ({error})")
                continue
            if stored is None:
                if pinned:
                    skipped.append(f"{provider.label}: not set up")
                continue
            limit, now = self.store.limit(name), self.now()
            if limit and limit.until > now:
                skipped.append(f"{provider.label} {limit.why}")
                if limit.until - now < KEY_REFUSED / 2:
                    soonest = min(soonest or limit.until, limit.until)
                continue
            try:
                reply = chat(provider, stored[0], messages, stored[1], models.get(name), self.transport)
            except Backstopped as error:
                return Result(REFUSED, "L3", f"Not sent: {error}.")
            except Limited as error:
                self.store.leave_alone(name, error.until, "at its free limit")
                self.store.event(name, "limit", f"{provider.label} at its free limit (free again {clock(error.until)})")
                skipped.append(f"{provider.label} at its free limit")
                soonest = min(soonest or error.until, error.until)
                continue
            except KeyRefused as error:
                self.store.leave_alone(name, self.now() + KEY_REFUSED, "refused its key")
                self.store.event(name, "key", str(error))
                skipped.append(f"{provider.label} refused its key")
                continue
            except Unreachable as error:
                self.store.leave_alone(name, self.now() + 60, "could not be reached")
                self.store.event(name, "unreachable", str(error))
                skipped.append(str(error))
                continue
            except ProviderError as error:
                self.store.leave_alone(name, self.now() + 3600, "refused the last request")
                self.store.event(name, "refused", str(error))
                skipped.append(str(error))
                continue
            self.store.count(name, reply.tokens_in, reply.tokens_out)
            self.store.note_day(name, reply.day_limit, reply.day_left, reply.day_reset)
            note = self._switched(name, skipped)
            text = tidy(reply.text) + (f"\n{DATED_NOTE}" if dated else "")
            return Result(ANSWERED, "L3", text, name, note, seconds=self.now() - started)
        if soonest is not None and not waited and soonest - self.now() <= WAIT_SECONDS:
            self.sleep(max(0.0, soonest - self.now()))
            for name in names:
                limit = self.store.limit(name)
                if limit and limit.until <= self.now() + 0.5:
                    self.store.free_again(name)
            return self._send(messages, names, dated, started, pinned, waited=True)
        if not skipped:
            return Result(NOT_SENT, "L3", "Not sent: no free AI provider is set up yet. `kairu provider add groq` sets "
                                          "one up (BRAIN.md).")
        when = f" Ask again after {clock(soonest)}." if soonest is not None and soonest - self.now() < KEY_REFUSED / 2 else ""
        only = " Kairu sends an approved question only to the provider you approved." if pinned else ""
        return Result(NOT_SENT, "L3", f"Not sent: {'; '.join(skipped)}.{when}{only}", note="; ".join(skipped))

    def _switched(self, name: str, skipped: list[str]) -> str:
        """Record a switch once, when the provider that answers changes: "Groq at its free limit -> Cloudflare"."""
        with self.store.connect() as db:
            row = db.execute("SELECT value FROM state WHERE key = 'answering'").fetchone()
            db.execute("INSERT OR REPLACE INTO state (key, value) VALUES ('answering', ?)", (name,))
        before = row[0] if row else None
        label = PROVIDERS[name].label
        if skipped:
            note = f"{'; '.join(skipped)} -> switched to {label}"
            if before != name:
                self.store.event(name, "switch", note)
            return note
        if before is not None and before != name:
            self.store.event(name, "switch", f"back to {label}")
        return ""


def tidy(text: str) -> str:
    """The answer as Kairu shows it: no hidden reasoning, no markdown stars, short; one space before a follow-up offer."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    text = text.replace("**", "").replace("__", "").strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = OFFER.sub(" ", text)
    if len(text) > LONGEST_ANSWER:
        cut = text[:LONGEST_ANSWER]
        end = max(cut.rfind(". "), cut.rfind(".\n"))
        text = (cut[:end + 1] if end > LONGEST_ANSWER // 2 else cut.rstrip()) + " …"
    return text
