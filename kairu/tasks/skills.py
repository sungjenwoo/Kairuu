"""The skill registry: every PC skill Kairu has, with its policy action, its executor and the exact orders it answers.

The registry never decides anything: Guardian decides each step by policy.yaml. It only refuses, at load, a skill that
must not exist: one whose action is missing from the policy, or is Critical. There is no Critical skill, and a test
proves that one would be refused. A skill's code is named here and in kairu/executors.py, and a test checks they agree.
"""

import re
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping

from kairu.policy import Rule, Tier

I = re.IGNORECASE
LEVEL = r"(?P<setting>\d{1,3})(?: ?%| percent)?"
UP_DOWN = r"(?P<setting>up|down)"
APP = r"(?P<name>[^\\/:*?\"<>|&;%$`]+?)"  # a name, never a path or a command line
THE = r"(?:the )?"


@dataclass(frozen=True)
class Phrase:
    pattern: re.Pattern
    details: Mapping = field(default_factory=dict)  # fixed details; the pattern's named groups are added to them


def _phrases(*items) -> tuple[Phrase, ...]:
    return tuple(Phrase(re.compile(item, I)) if isinstance(item, str) else Phrase(re.compile(item[0], I), item[1]) for item in items)


@dataclass(frozen=True)
class Skill:
    action: str  # its name in policy.yaml
    executor: str  # its code, as in kairu/executors.py
    phrases: tuple[Phrase, ...]
    warning: str = ""  # shown before it runs when `warn_when` fits; you say yes to go on
    warn_when: Mapping = field(default_factory=dict)


SKILLS = (
    Skill("apps.list_open", "kairu.tasks.actions:list_open", _phrases(
        r"what(?:'s| is| are) (?:open|running)", r"(?:what|which) (?:apps|windows|programs) are (?:open|running)",
        r"(?:list|show)(?: me)? (?:the |my )?(?:open )?(?:apps|windows|programs)", r"open (?:apps|windows)")),
    Skill("files.rename", "kairu.tasks.actions:rename", _phrases(
        r"rename [\"'“]?(?P<old>.+?)[\"'”]? (?:to|as) [\"'“]?(?P<new>.+?)[\"'”]?")),
    Skill("task.undo", "kairu.tasks.actions:undo", _phrases(r"undo(?: that| it| the last (?:one|change|rename))?")),
    Skill("apps.close", "kairu.tasks.actions:close_app", _phrases(rf"(?:close|quit|exit) {THE}{APP}(?: app| window| windows)?")),
    Skill("apps.arrange", "kairu.tasks.actions:arrange_app", _phrases(
        rf"(?:put|move|snap) {THE}{APP} (?:on|to) {THE}(?P<how>left|right)(?: half| side)?(?: of the screen)?",
        rf"(?P<how>maximi[sz]e|minimi[sz]e) {THE}{APP}",
        (rf"bring {THE}{APP} to {THE}front", {"how": "front"}),
        (rf"(?:switch to|focus(?: on)?) {THE}{APP}", {"how": "front"}))),
    Skill("apps.open", "kairu.tasks.actions:open_app", _phrases(rf"(?:open|launch|start) (?:up )?{THE}{APP}(?: app)?")),
    Skill("system.volume", "kairu.tasks.actions:volume", _phrases(
        rf"(?:set )?{THE}(?:volume|sound)(?: to| at)? {LEVEL}", rf"(?:turn )?{THE}(?:volume|sound) {UP_DOWN}",
        rf"turn {UP_DOWN} {THE}(?:volume|sound)", r"(?P<setting>mute|unmute)(?: the volume| the sound)?")),
    Skill("system.brightness", "kairu.tasks.actions:brightness", _phrases(
        rf"(?:set )?{THE}brightness(?: to| at)? {LEVEL}", rf"(?:turn )?{THE}brightness {UP_DOWN}", rf"turn {UP_DOWN} {THE}brightness")),
    Skill("system.wifi", "kairu.tasks.actions:wifi", _phrases(
        rf"(?:turn |switch )?{THE}wi-?fi (?P<setting>on|off)", rf"(?:turn|switch) (?P<setting>on|off) {THE}wi-?fi"),
        warning="Wi-Fi off drops your phone's link to this PC until it's on again.", warn_when=MappingProxyType({"setting": "off"})),
    Skill("system.status", "kairu.tasks.actions:status", _phrases(
        r"how much (?:free )?(?:ram|memory)(?: do i have| is (?:there|free|left|available|used))?", r"(?:free )?(?:ram|memory)",
        r"(?:how much )?battery(?: is left| left)?", r"(?:system|pc|computer|laptop) status", r"cpu(?: usage)?",
        r"what(?:'s| is) using (?:the )?most (?:ram|memory)")),
    Skill("system.lock", "kairu.tasks.actions:lock", _phrases(r"lock(?: the| my| this)?(?: pc| computer| laptop| screen)?")),
    Skill("system.sleep", "kairu.tasks.actions:sleep", _phrases(
        r"(?:go to )?sleep", r"put (?:the|my|this) (?:pc|computer|laptop) to sleep")),
    Skill("system.restart", "kairu.tasks.actions:restart", _phrases(r"(?:restart|reboot)(?: the| my| this)?(?: pc| computer| laptop)?")),
    Skill("system.shutdown", "kairu.tasks.actions:shutdown", _phrases(
        r"(?:shut ?down|power off)(?: the| my| this)?(?: pc| computer| laptop)?", r"turn off (?:the |my |this )?(?:pc|computer|laptop)",
        r"shut (?:the |my |this )?(?:pc|computer|laptop) down")),
)
NOT_YET = re.compile(r".*\bbluetooth\b.*", I)  # the sprint leaves it out: Kairu says so, and nothing runs


class SkillRefused(Exception):
    pass


def check(skills, rules: Mapping[str, Rule]) -> tuple[tuple[Skill, ...], tuple[str, ...]]:
    """(the skills that may exist, why each other one may not). Missing from the policy or Critical: refused at load."""
    usable, refused = [], []
    for skill in skills:
        rule = rules.get(skill.action)
        if rule is None:
            refused.append(f"{skill.action}: not in policy.yaml, so it does not exist")
        elif rule.tier is Tier.CRITICAL:
            refused.append(f"{skill.action}: Critical, so it does not exist")
        else:
            usable.append(skill)
    return tuple(usable), tuple(refused)


def match(skills, text: str) -> tuple[Skill, dict] | None:
    """The skill whose phrase is exactly this text, with the details from it."""
    for skill in skills:
        for phrase in skill.phrases:
            found = phrase.pattern.fullmatch(text)
            if found:
                named = {key: value.strip() for key, value in found.groupdict().items() if value}
                return skill, {**phrase.details, **named}
    return None
