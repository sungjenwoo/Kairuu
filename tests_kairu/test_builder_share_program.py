"""Five Paths to Forge and sharing a skill with the Clones (BUILDER.md), through the real Guardian program.

KAIRU_TEST_PC is set, so every app and browser is the pretend PC's, and the free AI is a stand-in on 127.0.0.1. The Clone
side is this same program: a shared skill waits in data/builder.db until its person says "learn the shared skill ...", and
then it is kept only after this laptop's own rule checks, five dry runs and "yes" with this laptop's PIN.
"""

import base64
import json

import pytest

from kairu.build import forge, share
from kairu.build.store import BuilderStore
from kairu.link import keys as link_keys
from kairu.link.message import open_envelope
from kairu.link.receive import parse_command
from kairu.link.store import Device, LinkStore
from kairu.team import peer as peers
from kairu.team.store import TeamStore
from tests_kairu.fake_relay import FakeRelay
from tests_kairu.test_builder import recipe
from tests_kairu.test_builder_program import owner, plan, ran  # noqa: F401 (fixture)
from tests_kairu.test_day4_program import calls, config_path, core_for, desk, providers, work  # noqa: F401
from tests_kairu.program import end, program, program_with_pin, start  # noqa: F401 (fixtures)

MAIN_DEVICE = "dev-" + "a" * 16


def five_paths(providers):
    providers.script["groq"] = [
        plan(("files.move", {"name": "*.pdf", "to": "pdfs"})),  # Fast
        plan(("files.find", {"what": "*.pdf", "when": ""}), ("files.move", {"name": "*.pdf", "to": "pdfs"})),  # Careful
        "I am not sure.",  # Simple: no plan
        plan(("files.delete", {"name": "a.pdf"}), ("files.delete", {"name": "b.pdf"})),  # Creative: two PIN steps
        plan(("files.find", {"what": "*.pdf", "when": "today"})),  # Thorough
        json.dumps({"done": "every pdf is in a folder called pdfs", "scores": [
            {"path": 1, "score": 6, "why": "Quick, but doesn't look first."},
            {"path": 2, "score": 9, "why": "Looks first, then moves."},
            {"path": 4, "score": 8, "why": "Bold."}, {"path": 5, "score": 4, "why": "Only looks."}]}),
    ]


# --- Five Paths to Forge ------------------------------------------------------------------------------------------

def test_the_path_you_pick_becomes_a_skill_forge_learns_with_the_lessons_of_the_others(program_with_pin, owner, providers,
                                                                                         work, desk):
    five_paths(providers)
    core = core_for(program_with_pin, owner)
    shown = core.handle("try five ways to put my pdfs in one folder")
    assert shown.endswith('Say "keep path 2 as a skill" to make it a skill Forge learns.')
    providers.script["groq"] = [json.dumps(recipe())]
    reply = core.handle("keep path 2 as a skill")
    assert reply.startswith('From path 2: Forge wrote "make a study folder"') and "5 of 5 passed" in reply
    assert reply.endswith('Learned "make a study folder". Say, for example: make a study folder for physics.')
    asked = providers.heard("groq")[-1]["body"]["messages"]
    assert asked[1]["content"] == "Order to learn: put my pdfs in one folder"
    told = asked[0]["content"]
    assert "A plan that worked (path 2, Careful, 9/10): find *.pdf in your work folder; move *.pdf into pdfs." in told
    assert "Lessons from the other paths: Fast 6/10: Quick, but doesn't look first." in told
    assert "Creative dropped: it has 2 steps that need approval" in told and "Careful 9/10" not in told.split("Lessons")[1]
    assert ran(program_with_pin)[-3:] == ["forge.draft", "forge.test", "forge.save"]
    assert owner.cards[-1].action.name == "forge.save" and owner.cards[-1].tier == "High"
    assert list(work.iterdir()) == []  # nothing ran on this PC: the path was only planned, the recipe only dry-run


def test_a_path_that_failed_the_rule_checks_can_never_be_a_skill(program_with_pin, owner, providers, work):
    five_paths(providers)
    core = core_for(program_with_pin, owner)
    core.handle("try five ways to put my pdfs in one folder")
    assert core.handle("keep path 4 as a skill").startswith("Path 4 didn't pass the rule checks, so it can't be a skill.")
    assert "forge.draft" not in ran(program_with_pin)


def test_learning_the_same_task_later_brings_five_paths_lessons(program_with_pin, owner, providers, work):
    five_paths(providers)
    core = core_for(program_with_pin, owner)
    core.handle("try five ways to put my pdfs in one folder")
    providers.script["groq"] = [json.dumps(recipe())]
    owner.yes = False
    core.handle("learn to put all my pdfs into one folder")
    told = providers.heard("groq")[-1]["body"]["messages"][0]["content"]
    assert "Lessons from trying this task five ways: Careful 9/10: Looks first, then moves." in told


def test_a_recipe_the_strict_reading_refuses_is_asked_for_once_more_with_kairus_reason(program_with_pin, owner, providers,
                                                                                         work, desk):
    starred = recipe(says=["put *.pdf in one folder for {subject}"])  # what Gemini wrote on the laptop, 25 Nov 2026
    providers.script["groq"] = [json.dumps(starred), json.dumps(recipe())]
    reply = core_for(program_with_pin, owner).handle("learn to make a study folder for physics")
    assert reply.endswith('Learned "make a study folder". Say, for example: make a study folder for physics.')
    first, second = [request["body"]["messages"][0]["content"] for request in providers.heard("groq")]
    assert "never \"put *.pdf in one folder\"" in first and "Your last recipe was refused" not in first
    assert second.endswith("Your last recipe was refused because an order the recipe answers must use every slot once, "
                           "and plain words (\"put *.pdf in one folder for {subject}\" has the character '*', which isn't "
                           "a plain word). Write it again, fixing that.")


def test_two_refused_recipes_keep_nothing_and_say_why(program_with_pin, owner, providers, work):
    starred = json.dumps(recipe(says=["put *.pdf in one folder for {subject}"]))
    providers.script["groq"] = [starred, starred]
    reply = core_for(program_with_pin, owner).handle("learn to make a study folder for physics")
    assert reply.startswith("Forge couldn't make a skill for that (an order the recipe answers must use every slot once, "
                            "and plain words (\"put *.pdf in one folder for {subject}\" has the character '*'")
    assert len(providers.heard("groq")) == 2 and "forge.test" not in ran(program_with_pin)


# --- a Clone keeps a shared skill only with its own dry runs and PIN -----------------------------------------------

def test_a_shared_skill_waits_and_is_kept_only_after_this_laptops_dry_runs_and_pin(program_with_pin, owner, providers, work,
                                                                                    desk):
    BuilderStore(program_with_pin.data_dir).offer_skill(forge.read(recipe()), MAIN_DEVICE)
    core = core_for(program_with_pin, owner)
    listed = core.handle("what skills were shared with me")
    assert listed.startswith('Shared with this laptop (1): 1) make a study folder ("make a study folder for {subject}"): ')
    assert "Nothing runs yet." in listed
    reply = core.handle("learn the shared skill make a study folder")
    assert reply.startswith('Main Kairu shared "make a study folder" for "make a study folder for {subject}": 1) make ')
    assert "Dry runs on a stand-in laptop: 5 of 5 passed." in reply
    assert reply.endswith('Learned "make a study folder". Say, for example: make a study folder for physics.')
    [card] = owner.cards
    assert card.action.name == "forge.save" and card.tier == "High" and owner.plans[-1].endswith("Keep this skill?")
    assert ran(program_with_pin)[-2:] == ["forge.test", "forge.save"] and providers.heard() == []  # no AI on this laptop
    store = BuilderStore(program_with_pin.data_dir)
    assert store.offered() == [] and [kept["name"] for kept in store.skills()] == ["make a study folder"]
    assert list(work.iterdir()) == [] and calls(desk) == []
    assert core.handle("make a study folder for biology").startswith('Using the skill "make a study folder". ')


def test_without_this_laptops_pin_a_shared_skill_is_not_kept_and_still_waits(program_with_pin, owner, providers):
    BuilderStore(program_with_pin.data_dir).offer_skill(forge.read(recipe()), MAIN_DEVICE)
    owner.yes = False
    reply = core_for(program_with_pin, owner).handle("learn the shared skill 1")
    assert reply.endswith("Not kept: you refused it.")
    store = BuilderStore(program_with_pin.data_dir)
    assert store.skills() == [] and len(store.offered()) == 1


def test_this_laptops_guardian_drops_a_shared_skill_with_two_pin_steps_before_any_dry_run(program_with_pin, owner, providers):
    deleting = recipe(steps=[{"action": "files.delete", "details": {"name": "{subject}.txt"}},
                             {"action": "files.delete", "details": {"name": "{subject}-old.txt"}}])
    BuilderStore(program_with_pin.data_dir).offer_skill(forge.read(deleting), MAIN_DEVICE)
    reply = core_for(program_with_pin, owner).handle("learn the shared skill make a study folder")
    assert reply == ("This laptop dropped the shared skill: it has 2 steps that need your PIN, and a plan may have only one. "
                     "Nothing was kept.")
    assert "forge.test" not in ran(program_with_pin) and owner.cards == []


def test_no_shared_skill_is_said_plainly(program_with_pin, owner):
    core = core_for(program_with_pin, owner)
    assert core.handle("show shared skills").startswith("No skills were shared with this laptop.")
    assert core.handle("learn the shared skill cooking").startswith('There is no shared skill called "cooking" here.')


# --- forge.share at Main Kairu, through Guardian and Kairu Link ------------------------------------------------------

def test_without_clones_forge_share_says_so(program_with_pin, owner):
    BuilderStore(program_with_pin.data_dir).keep_skill(forge.read(recipe()))
    reply = core_for(program_with_pin, owner).handle("share the skill make a study folder with the clones")
    assert reply == "Not sent: you have no Clones yet (kairu team add)."
    assert owner.cards == []  # Medium: no card


def test_a_shared_skill_reaches_the_clone_sealed_and_opens_back_exactly(program_with_pin, owner):
    gate = FakeRelay()
    try:
        data = program_with_pin.data_dir
        BuilderStore(data).keep_skill(forge.read(recipe()))
        clone_pc, topic = link_keys.new_identity("pc"), "f" * 32
        main = peers.Peer(data, "Ravi")
        main.phone.state.update(pc={"id": clone_pc.id, "sign": base64.b64encode(clone_pc.sign_public).decode(),
                                    "box": base64.b64encode(clone_pc.box_public).decode()}, relay=gate.url, topic=topic)
        main.phone.save()
        TeamStore(data).add_clone("Ravi", main.device)
        reply = core_for(program_with_pin, owner).handle("share the skill make a study folder with Ravi")
        assert reply.startswith('Sent the skill "make a study folder" to Ravi.') and owner.cards == []
        assert ran(program_with_pin)[-1] == "forge.share"
        links = LinkStore(data / "clone")
        links.add_device(Device(main.device, "Main Kairu", main.phone.sign_public, main.phone.box_public, topic, 0.0))
        message = open_envelope(gate.on(topic)[-1]["message"], clone_pc, links.device, links.new_nonce)
        action, details = parse_command(message.body)
        assert action == "task.order" and share.unpack(details["order"][len(share.TAG):]) == forge.read(recipe())
        assert [row["clone"] for row in BuilderStore(data).shares()] == ["Ravi"]
    finally:
        gate.close()


def test_a_phone_or_main_kairu_can_never_share_or_keep_a_skill_on_this_pc(program_with_pin, providers):
    from kairu.tasks.core import TaskCore
    phone = TaskCore(program_with_pin.config, program_with_pin.client, source="dev-" + "1" * 16)
    assert phone.handle("share the skill make a study folder with the clones") == "The Builder works at Main Kairu's own PC."
    assert phone.handle("learn the shared skill make a study folder") == "The Builder works at Main Kairu's own PC."
    assert phone.handle("keep path 2 as a skill") == "The Builder works at Main Kairu's own PC."


@pytest.mark.parametrize("who, kept", [("Main Kairu", True), ("My phone", False)])
def test_forge_offered_through_guardian_keeps_only_main_kairus_skill(program_with_pin, who, kept):
    from kairu.guardian import Action
    from tests_kairu.helpers import wait_for
    data = program_with_pin.data_dir
    sender = peers.Peer(data / "senders", who)
    LinkStore(data).add_device(Device(sender.device, who, sender.phone.sign_public, sender.phone.box_public, "g" * 32, 0.0))
    started = program_with_pin.client.run(Action("forge.offered", {"text": share.pack(recipe()), "device": sender.device}))
    wait_for(lambda: program_with_pin.client.run_status(started["run"])["outcome"] is not None, timeout=20)
    outcome = program_with_pin.client.run_status(started["run"])["outcome"]
    assert (outcome == "finished") is kept
    assert bool(BuilderStore(data).offered()) is kept
