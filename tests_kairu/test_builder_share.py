"""Five Paths to Forge, sharing a skill with the Clones, and the Builder page (BUILDER.md), without the Guardian program.

What each part may never do is tested here: a shared skill that isn't exactly a recipe, one from any device but Main Kairu, a
skill with a secret leaving the PC, a shared skill reaching the task core as an order, a seed with personal words going to
the cloud AI. The program tests (test_builder_share_program.py) take the same orders through the real Guardian.
"""

import base64
import json
import zlib
from types import SimpleNamespace

import pytest

from kairu import executors, policy
from kairu.build import conduct, forge, share
from kairu.build.store import BuilderStore
from kairu.build.view import view
from kairu.link import keys
from kairu.link.message import open_envelope
from kairu.link.receive import parse_command
from kairu.link.store import Device, LinkStore
from kairu.policy import Tier
from kairu.tasks import pc
from kairu.tasks.store import TaskStore
from kairu.team import peer as peers
from kairu.team.store import TeamStore
from tests_kairu.fake_relay import FakeRelay
from tests_kairu.helpers import POLICY
from tests_kairu.test_builder import JOB, recipe

RULES = policy.load(POLICY).rules


@pytest.fixture
def data(tmp_path, monkeypatch):
    monkeypatch.delenv(pc.TEST_PC, raising=False)
    folder = tmp_path / "data"
    folder.mkdir()
    return folder


def reply(data):
    return TaskStore(data).take_reply(JOB)


def packed(data_dict) -> str:
    return base64.urlsafe_b64encode(zlib.compress(json.dumps(data_dict).encode())).decode()


# --- the policy --------------------------------------------------------------------------------------------------

def test_sharing_has_its_tiers_keeps_only_a_hash_and_takes_its_relay_and_folder_from_guardian():
    assert RULES["forge.share"].tier is Tier.MEDIUM and RULES["forge.share"].private and not RULES["forge.share"].read_only
    assert RULES["forge.offered"].tier is Tier.LOW and RULES["forge.offered"].private and not RULES["forge.offered"].read_only
    assert executors.EXECUTORS["forge.share"].supplied == ("data_dir", "relay")
    assert set(executors.EXECUTORS["forge.share"].arguments) == {"job", "name", "clone"}
    assert executors.EXECUTORS["forge.offered"].supplied == ("data_dir",)
    assert set(executors.EXECUTORS["forge.offered"].arguments) == {"text", "device"}
    assert "seed" in executors.EXECUTORS["forge.draft"].arguments
    assert RULES["forge.save"].tier is Tier.HIGH  # keeping a skill, shared or not, still needs "yes" and the PIN
    assert all(rule.tier is not Tier.CRITICAL for name, rule in RULES.items() if name.startswith("forge."))


# --- packing a skill for Kairu Link --------------------------------------------------------------------------------

def test_a_kept_skill_packs_small_and_opens_back_exactly():
    words = share.pack(recipe())
    assert len(words) <= share.ROOM and words.isascii()
    assert share.unpack(words) == forge.read(recipe())


@pytest.mark.parametrize("text", [
    "", "not base64 at all!!", base64.urlsafe_b64encode(b"not deflated").decode(),
    base64.urlsafe_b64encode(zlib.compress(b"not json")).decode(),
    base64.urlsafe_b64encode(zlib.compress(b"[1, 2]")).decode(),
    packed(recipe(steps=[{"action": "terminal.run", "details": {"command": "git status", "folder": ""}}])),  # a command
    packed({**recipe(), "tier": "Low"}),  # a part a recipe doesn't have
    base64.urlsafe_b64encode(zlib.compress(b"a" * 200_000)).decode(),  # opens far too big
    "A" * (share.ROOM + 1),
])
def test_what_isnt_exactly_one_packed_recipe_is_never_a_shared_skill(text):
    with pytest.raises(forge.NoRecipe):
        share.unpack(text)


def test_a_skill_too_long_for_kairu_link_is_never_cut(monkeypatch):
    monkeypatch.setattr(share, "ROOM", 50)
    with pytest.raises(share.TooLong, match="too long to send over Kairu Link"):
        share.pack(recipe())


# --- forge.share at Main Kairu -------------------------------------------------------------------------------------

class Peers:
    """Stand-in for kairu/team/peer.Peer: records what each Clone would get."""

    def __init__(self, broken=()):
        self.sent, self.broken = [], set(broken)

    def __call__(self, data_dir, name):
        return SimpleNamespace(send_skill=lambda words: self.send(name, words))

    def send(self, name, words):
        if name in self.broken:
            raise OSError("the Gate can't be reached")
        self.sent.append((name, words))


def with_clones(data, *names):
    store = TeamStore(data)
    for number, name in enumerate(names, 1):
        store.add_clone(name, "dev-" + str(number) * 16)


def test_forge_share_sends_the_kept_skill_to_every_clone_or_one_and_says_who(data):
    BuilderStore(data).keep_skill(forge.read(recipe()))
    with_clones(data, "Ravi", "Anu")
    fake = Peers()
    share.share(str(data), "https://relay.invalid", JOB, "Make a Study Folder", "", make_peer=fake)
    said = reply(data)
    assert said.ok and said.text.startswith('Sent the skill "make a study folder" to Ravi, Anu.') and "that laptop's PIN" in said.text
    assert [name for name, _ in fake.sent] == ["Ravi", "Anu"] and share.unpack(fake.sent[0][1]) == forge.read(recipe())
    assert {row["clone"] for row in BuilderStore(data).shares()} == {"Ravi", "Anu"}
    share.share(str(data), "https://relay.invalid", JOB, "make a study folder", "anu", make_peer=fake)
    assert reply(data).text.startswith('Sent the skill "make a study folder" to Anu.') and len(fake.sent) == 3


@pytest.mark.parametrize("name, clone, kept, clones, why", [
    ("cook dinner", "", True, ("Ravi",), 'there is no kept skill called "cook dinner"'),
    ("make a study folder", "Stranger", True, ("Ravi",), "there is no Clone called Stranger"),
    ("make a study folder", "", True, (), "you have no Clones yet"),
])
def test_forge_share_says_no_plainly_and_sends_nothing(data, name, clone, kept, clones, why):
    if kept:
        BuilderStore(data).keep_skill(forge.read(recipe()))
    with_clones(data, *clones)
    fake = Peers()
    share.share(str(data), "https://relay.invalid", JOB, name, clone, make_peer=fake)
    said = reply(data)
    assert not said.ok and why in said.text and fake.sent == []


def test_a_skill_changed_by_hand_or_holding_a_secret_never_leaves_this_pc(data):
    store = BuilderStore(data)
    with_clones(data, "Ravi")
    fake = Peers()
    secret = recipe(steps=[{"action": "files.write", "details": {"name": "{subject}.txt", "text": "api key sk-proj-" + "a1b2" * 8}}])
    store.keep_skill(forge.read(secret))
    share.share(str(data), "https://relay.invalid", JOB, "make a study folder", "", make_peer=fake)
    assert "a secret never leaves this PC" in reply(data).text and fake.sent == []
    with store.connect() as db:
        db.execute("UPDATE skills SET recipe = replace(recipe, 'api key', 'my notes')")  # now no secret, but changed
    share.share(str(data), "https://relay.invalid", JOB, "make a study folder", "", make_peer=fake)
    assert "changed by hand" in reply(data).text and fake.sent == []


def test_a_clone_the_gate_cant_reach_is_named_and_the_rest_still_get_it(data):
    BuilderStore(data).keep_skill(forge.read(recipe()))
    with_clones(data, "Ravi", "Anu")
    fake = Peers(broken={"Ravi"})
    share.share(str(data), "https://relay.invalid", JOB, "make a study folder", "", make_peer=fake)
    said = reply(data)
    assert said.ok and "to Anu." in said.text and said.text.endswith("Not sent to Ravi (OSError).")


# --- on the way: a sealed D4 mission, and the Clone's side ---------------------------------------------------------

def test_the_skill_travels_sealed_as_a_mission_and_the_clone_reads_it_back_exactly(tmp_path):
    gate = FakeRelay()
    try:
        clone_pc, topic = keys.new_identity("pc"), "d" * 32
        main = peers.Peer(tmp_path, "Ravi")
        main.phone.state.update(pc={"id": clone_pc.id, "sign": base64.b64encode(clone_pc.sign_public).decode(),
                                    "box": base64.b64encode(clone_pc.box_public).decode()}, relay=gate.url, topic=topic)
        main.phone.save()
        main.send_skill(share.pack(recipe()))
        links = LinkStore(tmp_path / "clone")
        links.add_device(Device(main.device, "Main Kairu", main.phone.sign_public, main.phone.box_public, topic, 0.0))
        message = open_envelope(gate.on(topic)[-1]["message"], clone_pc, links.device, links.new_nonce)
        action, details = parse_command(message.body)  # what the Clone's receiver hands its Guardian
        assert message.type == "mission" and action == "task.order" and details["order"].startswith(share.TAG)
        assert share.unpack(details["order"][len(share.TAG):]) == forge.read(recipe())
    finally:
        gate.close()


def paired(data, name):
    who = peers.Peer(data.parent, name)
    LinkStore(data).add_device(Device(who.device, name, who.phone.sign_public, who.phone.box_public, "e" * 32, 0.0))
    return who.device


def test_forge_offered_keeps_a_skill_only_from_main_kairu_and_only_to_show_you(data):
    from kairu.team.inbox import read
    main, phone = paired(data, "Main Kairu"), paired(data, "My phone")
    with pytest.raises(SystemExit):
        share.offered(str(data), share.pack(recipe()), phone)
    with pytest.raises(SystemExit):
        share.offered(str(data), share.pack(recipe()), "dev-" + "9" * 16)
    with pytest.raises(SystemExit):
        share.offered(str(data), "junk", main)
    assert BuilderStore(data).offered() == []
    share.offered(str(data), share.pack(recipe()), main)
    [waiting] = BuilderStore(data).offered()
    assert waiting["recipe"] == forge.read(recipe()) and waiting["device"] == main
    assert BuilderStore(data).skills() == []  # shown, never kept or run
    assert "learn the shared skill make a study folder" in read(data)[-1]["words"]
    share.offered(str(data), share.pack(recipe()), main)
    assert len(BuilderStore(data).offered()) == 1  # the same skill again replaces it


def test_a_shared_skill_goes_to_forge_offered_and_never_reaches_the_task_core(monkeypatch, tmp_path):
    from kairu.tasks import core as core_module, remote
    ran = []
    monkeypatch.setattr(remote.kairu_config, "load", lambda: SimpleNamespace(data_dir=str(tmp_path)))
    monkeypatch.setattr(remote, "GuardianClient", lambda cfg: SimpleNamespace(run=lambda action: ran.append(action)))

    def no_core(*args, **kwargs):
        raise AssertionError("a shared skill must never reach the task core")

    monkeypatch.setattr(core_module, "TaskCore", no_core)
    remote.main(str(tmp_path), share.TAG + "abc", "dev-" + "1" * 16)
    [action] = ran
    assert action.name == "forge.offered" and dict(action.details) == {"text": "abc", "device": "dev-" + "1" * 16}


# --- Five Paths' lessons and Forge's seed ---------------------------------------------------------------------------

def test_lessons_belong_to_their_task_and_to_one_with_mostly_the_same_words_only(data):
    store = BuilderStore(data)
    store.add_lessons("put my pdfs in one folder", ["Careful 9/10: looks first", "Creative dropped: 2 PIN steps"])
    assert store.lessons_for("put all my PDFs into one folder") == ["Careful 9/10: looks first", "Creative dropped: 2 PIN steps"]
    assert store.lessons_for("make a study folder for physics") == [] and store.lessons_for("the") == []
    for number in range(30):
        store.add_lessons(f"task number {number}", ["x"])
    assert store.lessons_for("put my pdfs in one folder") == []  # only the newest are kept


def test_a_seed_is_advice_in_the_instructions_and_never_goes_with_personal_words_or_a_secret():
    told = forge.instructions("A plan that worked (path 2, Careful, 9/10): find *.pdf in your work folder.")
    assert "Start from this" in told and told.endswith("find *.pdf in your work folder.")
    assert "Start from this" not in forge.instructions()
    assert forge.seed_problem("A plan that worked: move *.pdf into pdfs.") == ""
    assert "weren't sent" in forge.seed_problem("Lessons: mail ravi.k@example.com the folder")
    assert "weren't sent" in forge.seed_problem("Lessons: my pin is 4821")
    assert "at most" in forge.seed_problem("x" * (forge.LONGEST_SEED + 1))


def test_a_personal_seed_stops_forge_before_anything_is_sent(data, monkeypatch):
    from kairu.brain.store import BrainStore
    asked = []
    monkeypatch.setattr("kairu.brain.gateway.Gateway.build", lambda *args, **kwargs: asked.append(args))
    forge.draft(str(data), "put my pdfs in one folder", "f" * 16, "pc", {}, seed="Lessons: call 9876543210 first")
    answer = BrainStore(data).take_answer("f" * 16)
    assert answer.status != "answered" and answer.text.startswith("Forge didn't ask:") and asked == []


# --- the orders --------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("order, number, best", [
    ("keep path 2 as a skill", "2", None), ("save path two as a new skill", "two", None), ("make path 4 a skill", "4", None),
    ("turn path 1 into a skill", "1", None), ("learn path 3", "3", None), ("forge the best path", None, "best"),
    ("Kairu, keep the best path as a skill", None, "best"), ("learn a skill from path 5", "5", None),
])
def test_keeping_a_path_as_a_skill_is_said_many_ways(order, number, best):
    found = conduct.KEEP_PATH.fullmatch(order)
    assert found and found["number"] == number and found["best"] == best


def builder(source="pc"):
    return conduct.Builder(SimpleNamespace(source=source))


def test_keep_path_alone_isnt_clear_and_the_other_builder_orders_still_mean_what_they_did():
    assert builder().handle("keep path 2") is None  # "keep path 2" could be anything: not a Builder order
    assert conduct.PICK.fullmatch("run path 2") and not conduct.KEEP_PATH.fullmatch("run path 2")
    assert conduct.LEARN_TO.fullmatch("learn to make a study folder for physics")
    assert not conduct.KEEP_PATH.fullmatch("learn to make a study folder for physics")
    assert builder("dev-" + "1" * 16).handle("keep path 2 as a skill") == "The Builder works at Main Kairu's own PC."
    assert builder("dev-" + "1" * 16).handle("learn the shared skill make a study folder") == \
        "The Builder works at Main Kairu's own PC."  # Main Kairu (or a phone) can't make a Clone keep a skill


@pytest.mark.parametrize("order, name, clone, everyone", [
    ("share the skill make a study folder with the clones", "make a study folder", None, "the clones"),
    ("send skill make a study folder to Ravi", "make a study folder", "Ravi", None),
    ('share the skill "make a study folder" with all my teammates', "make a study folder", None, "all my teammates"),
    ("share the skill make a study folder", "make a study folder", None, None),
    ("Kairu, share my learned skill make a study folder with everyone", "make a study folder", None, "everyone"),
])
def test_sharing_a_skill_is_said_many_ways(order, name, clone, everyone):
    found = conduct.SHARE_SKILL.fullmatch(order)
    assert found and found["name"] == name and found["clone"] == clone and found["all"] == everyone


@pytest.mark.parametrize("order", ["what skills were shared with me", "which skills has Main Kairu shared", "show shared skills",
                                   "shared skills", "what skills did main kairu send"])
def test_asking_what_was_shared(order):
    assert conduct.SHARED_LIST.fullmatch(order)


@pytest.mark.parametrize("order, name", [("learn the shared skill make a study folder", "make a study folder"),
                                         ("keep shared skill 1", "1"), ('take the shared skill "make a study folder"',
                                                                         "make a study folder")])
def test_learning_a_shared_skill(order, name):
    assert conduct.ADOPT.fullmatch(order)["name"] == name


# --- the Builder page ----------------------------------------------------------------------------------------------

def test_the_builder_page_without_a_builder_db_shows_nothing_and_makes_nothing(data):
    assert view(data) == {"skills": [], "offered": [], "paths": None, "builds": [], "lessons": 0}
    assert not (data / "builder.db").exists()


def test_the_builder_page_shows_skills_shares_offers_paths_and_builds_as_plain_data(data):
    store = BuilderStore(data)
    store.keep_skill(forge.read(recipe()))
    store.was_shared("make a study folder", "Ravi")
    store.offer_skill(forge.read(recipe(name="tidy pdfs", says=["tidy my pdfs about {subject}"])), "dev-" + "1" * 16)
    number = store.add_paths("a" * 16, "put my pdfs in one folder", "every pdf is in pdfs", [
        {"style": "Fast", "steps": [["files.move", {"name": "*.pdf", "to": "pdfs"}]], "why_not": "", "score": 6, "why": "Quick."},
        {"style": "Careful", "steps": [["files.find", {"what": "*.pdf", "when": ""}], ["files.move", {"name": "*.pdf", "to": "pdfs"}]],
         "why_not": "", "score": 9, "why": "Looks first."},
        {"style": "Simple", "steps": None, "why_not": "the AI's answer wasn't a plan", "score": 0, "why": ""}])
    store.rank(number, [2, 1])
    store.add_lessons("put my pdfs in one folder", ["Careful 9/10: Looks first."])
    store.made(0, "fresh-bakes", "site", {"index.html": "0" * 64, "style.css": "1" * 64})
    shown = view(data)
    [skill] = shown["skills"]
    assert skill["name"] == "make a study folder" and skill["shared_with"] == ["Ravi"] and skill["steps"][0].startswith("make ")
    assert [item["name"] for item in shown["offered"]] == ["tidy pdfs"]
    paths = shown["paths"]
    assert paths["open"] and [(r["number"], r["best"], r["score"]) for r in paths["ranked"]] == [(2, True, 9), (1, False, 6)]
    assert paths["ranked"][0]["steps"][0].startswith("find *.pdf")
    assert paths["dropped"] == [{"number": 3, "style": "Simple", "why": "the AI's answer wasn't a plan"}]
    assert shown["builds"] == [{"folder": "fresh-bakes", "at": shown["builds"][0]["at"], "kind": "site", "files": 2}]
    assert shown["lessons"] == 1
    json.dumps(shown)  # plain data, for the page


def test_the_builder_page_is_text_only_read_only_and_served_with_the_key():
    from pathlib import Path
    page = (Path(conduct.__file__).parents[1] / "workspace" / "page.html").read_text(encoding="utf-8")
    server = (Path(conduct.__file__).parents[1] / "workspace" / "server.py").read_text(encoding="utf-8")
    body = page[page.index("async function renderBuilder()"):page.index("function renderShadows()")]
    assert 'data-page="builder"' in page and 'if (v === "builder") return renderBuilder();' in page
    assert "innerHTML" not in page and "insertAdjacentHTML" not in page
    assert 'api("/api/builder")' in body and "/api/order" not in body and "sendText" not in body  # it never sends an order
    assert 'if path == "/api/builder":' in server


def test_a_lesson_about_a_high_step_never_reads_like_a_pin_and_advice_never_trips_the_backstop():
    assert conduct.lesson("Creative dropped: it has 2 steps that need your PIN, and a plan may have only one") == \
        "Creative dropped: it has 2 steps that need approval, and a plan may have only one"
    assert conduct.lesson("Fast 6/10: types the password first") == "Fast 6/10: types the sign-in first"
    plan_only = "A plan that worked (path 1, Fast, 6/10): move *.pdf into pdfs."
    assert forge.backstop_safe(plan_only + " Lessons from the other paths: Careful: needs your PIN") == plan_only
    assert forge.backstop_safe("A plan that worked: type password is Tiger@123 in notepad.") == ""
    assert forge.backstop_safe(plan_only) == plan_only


def test_a_say_ending_in_a_full_stop_is_still_plain_words_and_a_star_never_is():
    assert forge.read(recipe(says=["make a study folder for {subject}."]))["says"] == ["make a study folder for {subject}"]
    with pytest.raises(forge.NoRecipe, match="plain words"):
        forge.read(recipe(says=["put *.pdf in a folder for {subject}"]))


def test_a_bad_order_among_good_ones_is_left_out_and_a_refusal_names_the_order_and_what_is_wrong():
    kept = forge.read(recipe(says=["make a study folder for {subject}", "put *.pdf in {subject}", "study {subject} {subject}"]))
    assert kept["says"] == ["make a study folder for {subject}"]
    for says, why in ((["put *.pdf in {subject}"], "has the character '*'"), (["study {subject} {subject}"], "{subject} twice"),
                      (["make a study folder"], "has no {subject}"), (["make {topic} folder for {subject}"], "{topic}, which isn't a slot")):
        with pytest.raises(forge.NoRecipe, match="every slot once") as refused:
            forge.read(recipe(says=says))
        assert why in str(refused.value)
    assert forge.read(recipe(says=["make a study folder for {subject}\u2019s class."]))["says"] == ["make a study folder for {subject}'s class"]
