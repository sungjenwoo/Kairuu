"""Sharing a skill Forge learned with the Clones (BUILDER.md "Sharing a skill"; TEAM.md).

    forge.share   (Medium)  at Main Kairu: send one kept skill to every Clone, or to one, through Kairu Link. It goes as a D4
                            mission like a project's order (kairu/team/peer.py send_skill), so it may wait in the Gate while
                            that laptop is off. What goes is only the recipe (its name, orders, slots, steps and examples),
                            packed small; never anything else of this PC.
    forge.offered (Low)     on a Clone: kairu/tasks/remote.py hands it what came after "[Kskill] ". It is read as strictly as
                            any recipe Forge wrote (kairu/build/forge.py read), and only from the paired device called
                            "Main Kairu"; then kept in that laptop's data/builder.db to show the person there. Nothing runs.

On the Clone, its person says "learn the shared skill <name>" at their own PC. The task core treats it exactly like a recipe
Forge just wrote there: that laptop's Guardian decides every step first (a refused or Critical step, or two High steps: no
skill), forge.test runs the five dry runs on that laptop's own stand-in, and forge.save keeps it only with "yes" and THAT
laptop's PIN. Main Kairu holds no approval for a Clone and can't send one; a shared skill can never raise a tier there,
because each step is still decided by that laptop's policy.yaml every time it runs.
"""

import base64
import binascii
import json
import sys
import zlib

from kairu.build import forge
from kairu.build.store import BuilderStore
from kairu.tasks.actions import Refusal, _guarded

TAG = "[Kskill] "  # what kairu/tasks/remote.py looks for, before the task core could ever see the order
ROOM = 1800  # characters of the packed recipe, so the whole mission fits Kairu Link's 2,000-byte message
LONGEST_UNPACKED = 16_000  # a packed recipe never opens into more than this (no zip bomb)
MAIN = "Main Kairu"


class TooLong(Exception):
    pass


def pack(recipe: dict) -> str:
    """The recipe, compact, deflated and in base64 (URL-safe), to ride as one order's words. TooLong if it can't fit."""
    words = json.dumps(forge.read(recipe), separators=(",", ":"), sort_keys=True, ensure_ascii=False).encode("utf-8")
    packed = base64.urlsafe_b64encode(zlib.compress(words, 9)).decode("ascii")
    if len(packed) > ROOM:
        raise TooLong(f"it is too long to send over Kairu Link ({len(packed)} of {ROOM} characters packed)")
    return packed


def unpack(text: str) -> dict:
    """A recipe from what came after the tag, read strictly. forge.NoRecipe if it isn't exactly one."""
    text = (text or "").strip()
    if not text or len(text) > ROOM:
        raise forge.NoRecipe("what came isn't a shared skill")
    try:
        packed = base64.urlsafe_b64decode(text.encode("ascii"))
        opener = zlib.decompressobj()
        words = opener.decompress(packed, LONGEST_UNPACKED)
        if opener.unconsumed_tail or not opener.eof:
            raise forge.NoRecipe("what came is too long to be a skill")
        data = json.loads(words.decode("utf-8"))
    except (ValueError, UnicodeError, binascii.Error, zlib.error):
        raise forge.NoRecipe("what came isn't a shared skill") from None
    if not isinstance(data, dict):
        raise forge.NoRecipe("what came isn't a shared skill")
    return forge.read(data)


def _secret(recipe: dict) -> str:
    """A secret in any word of the recipe ("" if none): it would never leave this PC."""
    from kairu.brain import privacy
    found = privacy.secrets_in(json.dumps(recipe, ensure_ascii=False))
    return found[0] if found else ""


# --- forge.share (Main Kairu) -----------------------------------------------------------------------------------

def share(data_dir: str, relay: str, job: str, name: str, clone: str = "", make_peer=None) -> None:
    def work(_) -> str:
        from kairu.team.peer import Peer
        from kairu.team.store import TeamStore
        store = BuilderStore(data_dir)
        recipe = store.skill(name)
        if recipe is None:
            raise Refusal(f'Not sent: there is no kept skill called "{name[:40]}" (or it was changed by hand).')
        try:
            packed = pack(recipe)
        except (TooLong, forge.NoRecipe) as why:
            raise Refusal(f"Not sent: {why}.") from None
        if _secret(recipe):
            raise Refusal("Not sent: the skill has a secret in it, and a secret never leaves this PC.")
        clones = TeamStore(data_dir).clones()
        if clone.strip():
            clones = [c for c in clones if c["name"].lower() == " ".join(clone.lower().split())]
            if not clones:
                raise Refusal(f"Not sent: there is no Clone called {clone[:40]}.")
        if not clones:
            raise Refusal("Not sent: you have no Clones yet (kairu team add).")
        sent, missed = [], []
        for each in clones:
            try:
                (make_peer or Peer)(data_dir, each["name"]).send_skill(packed)
            except (OSError, RuntimeError, ValueError) as why:
                missed.append(f"{each['name']} ({type(why).__name__})")
                continue
            store.was_shared(recipe["name"], each["name"])
            sent.append(each["name"])
        if not sent:
            raise Refusal(f"Not sent: Kairu Link didn't take it for {', '.join(missed)}.")
        told = (f'Sent the skill "{recipe["name"]}" to {", ".join(sent)}. Each laptop checks it with its own Guardian, runs '
                "its own five dry runs, and keeps it only with \"yes\" and that laptop's PIN.")
        return told + (f" Not sent to {', '.join(missed)}." if missed else "")
    return _guarded(data_dir, job, work)


# --- forge.offered (a Clone) --------------------------------------------------------------------------------------

def offered(data_dir: str, text: str, device: str = "") -> None:
    """forge.offered: Guardian runs it for kairu/tasks/remote.py with what came after "[Kskill] " from a paired device."""
    from kairu.link import store as link_store
    found = link_store.find(data_dir, device) if device else None
    if found is None or found.name != MAIN:
        print("forge.offered: only Main Kairu shares skills with this laptop", file=sys.stderr, flush=True)
        raise SystemExit(1)
    try:
        recipe = unpack(text)
    except forge.NoRecipe as why:
        print(f"forge.offered: not kept ({why})", file=sys.stderr, flush=True)
        raise SystemExit(1)
    BuilderStore(data_dir).offer_skill(recipe, device)
    from kairu.team.inbox import keep
    keep(data_dir, f'Main Kairu shared the skill "{recipe["name"]}" ("{recipe["says"][0]}"). Nothing runs until you say: '
                   f'learn the shared skill {recipe["name"]}.')
    print("forge.offered: kept", file=sys.stderr, flush=True)
