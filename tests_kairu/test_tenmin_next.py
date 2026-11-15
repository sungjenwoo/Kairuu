"""What was left of the Tenmin use case (handover of 15 Nov 2026), built on your GO of 15 Nov 2026:
the top hearing models (pinned), listening from the start, barge-in. Memory and "ask, then summarise" have their tests in
test_memory.py and test_ask_ai.py. Nothing here opens a microphone, a model or the network."""

import json

import pytest

from kairu import config as kairu_config
from kairu.voice import models
from kairu.voice.whisper import Heard, WhisperHearing

SHA = "a" * 64
COMMIT = "b" * 40


# --- the top hearing models: pinned like the others, never downloaded unpinned ----------------------------------------

def test_the_big_models_are_engines_but_not_set_up_until_pinned(tmp_path):
    for engine in ("whisper-large-v3-turbo", "whisper-distil-large-v3", "whisper-medium.en", "whisper-small.en"):
        assert engine in kairu_config.VOICE_ENGINES and engine in models.ENGINES
        key = models.WHISPER_ENGINES[engine]
        if key not in models.WHISPERS:
            assert "pin_whisper.py" in models.not_pinned(key)
            with pytest.raises(models.NotSetUp):
                models.whisper_ready(tmp_path, key)
            with pytest.raises(models.SetupError):
                models.setup_whisper(tmp_path, key, say=lambda line: None, opener=lambda *a, **k: 1 / 0)
    assert kairu_config.VOICE_ENGINES == models.ENGINES and models.ENGINES[0] == "whisper-base.en"


def _pins(tmp_path, **changes):
    entry = {"repo": models.BIG_REPOS["large-v3-turbo"], "commit": COMMIT,
             "files": [["config.json", SHA, 2000], ["model.bin", SHA, 1_600_000_000], ["preprocessor_config.json", SHA, 340]]}
    entry.update(changes)
    path = tmp_path / "whisper_pins.json"
    path.write_text(json.dumps({"large-v3-turbo": entry}), encoding="utf-8")
    return models._pinned(path)


def test_a_good_pin_makes_a_model_that_downloads_only_from_its_commit(tmp_path):
    whisper = _pins(tmp_path)["large-v3-turbo"]
    assert (whisper.repo, whisper.commit, whisper.mib > 1000) == ("mobiuslabsgmbh/faster-whisper-large-v3-turbo", COMMIT, True)
    assert "preprocessor_config.json" in {name for name, *_ in whisper.files}  # large-v3 needs its 128 mel bins


@pytest.mark.parametrize("changes", [{"repo": "someone/else"}, {"commit": "main"}, {"files": [["model.bin", SHA, 5]]},
                                     {"files": [["config.json", "x" * 64, 1], ["model.bin", SHA, 1]]},
                                     {"files": [["config.json", SHA, 1], ["model.bin", SHA, 1], ["../evil", SHA, 1]]},
                                     {"files": [["config.json", SHA, 0], ["model.bin", SHA, 1]]}])
def test_a_wrong_pin_is_left_out(tmp_path, changes):
    assert _pins(tmp_path, **changes) == {}


def test_the_pin_tool_reads_hugging_face_only_and_hashes_the_small_files():
    import hashlib
    import io
    from tools import pin_whisper
    small = b'{"feature_size": 128}'
    answers = {
        "https://huggingface.co/api/models/Systran/faster-whisper-small.en/revision/main": json.dumps({"sha": COMMIT}).encode(),
        f"https://huggingface.co/api/models/Systran/faster-whisper-small.en/tree/{COMMIT}": json.dumps([
            {"type": "file", "path": "model.bin", "lfs": {"oid": SHA, "size": 483_000_000}},
            {"type": "file", "path": "config.json"}, {"type": "file", "path": ".gitattributes"},
            {"type": "file", "path": "README.md"}]).encode(),
        f"https://huggingface.co/Systran/faster-whisper-small.en/resolve/{COMMIT}/config.json": small,
    }

    class Response(io.BytesIO):
        def __init__(self, url):
            super().__init__(answers[url])
            self.url = url

        def geturl(self):
            return self.url

    pinned = pin_whisper.pin("small.en", opener=lambda url, timeout: Response(url))
    assert pinned == {"repo": "Systran/faster-whisper-small.en", "commit": COMMIT,
                      "files": [["config.json", hashlib.sha256(small).hexdigest(), len(small)], ["model.bin", SHA, 483_000_000]]}

    class Elsewhere(Response):
        def geturl(self):
            return "https://evil.example/x"

    with pytest.raises(SystemExit):
        pin_whisper.pin("small.en", opener=lambda url, timeout: Elsewhere(url))


# --- your two new voice settings ---------------------------------------------------------------------------------------

def _config(tmp_path, voice: str):
    path = tmp_path / "config.yaml"
    path.write_text(f"voice:\n  enabled: true\n{voice}guardian:\n  data_dir: data\n", encoding="utf-8")
    return kairu_config.load(path)


def test_listening_at_start_and_barge_in_are_off_unless_you_set_them(tmp_path):
    plain = _config(tmp_path, "")
    assert (plain.voice_listen_at_start, plain.voice_barge_in) == (False, False)
    on = _config(tmp_path, "  listen_at_start: true\n  barge_in: true\n  engine: whisper-large-v3-turbo\n")
    assert (on.voice_listen_at_start, on.voice_barge_in, on.voice_engine) == (True, True, "whisper-large-v3-turbo")
    with pytest.raises(kairu_config.ConfigError):
        _config(tmp_path, "  listen_at_start: yes please\n")


# --- barge-in: Kairu's own voice is left out, yours stops it -----------------------------------------------------------

@pytest.fixture
def hearing():
    heard = WhisperHearing(lambda sound: Heard("", False), background=False)
    heard.session = True
    heard.set_echo("Photosynthesis is how plants make food from sunlight. Want an example?")
    return heard


def _said(hearing, text, sure=True):
    events = []
    hearing._utterance(Heard(text, sure), events)
    return events


def test_kairus_own_voice_is_never_heard_as_an_order(hearing):
    assert _said(hearing, "photosynthesis is how plants make food") == []
    assert _said(hearing, "plants make food from sunlight want an example") == []


def test_talking_over_kairu_stops_it_and_a_real_order_still_goes_on(hearing):
    assert _said(hearing, "wait") == [{"barge": True}]
    assert _said(hearing, "hold on") == [{"barge": True}]
    events = _said(hearing, "Kairu what time is it")
    assert events[0] == {"barge": True} and {"order": "what time is it", "breath": 1} in events


def test_kairu_stop_while_it_speaks_is_still_the_emergency_stop(hearing):
    assert {"stop": True} in _said(hearing, "Kairu stop") and hearing.stopped


def test_an_unsure_word_does_not_stop_kairu(hearing):
    assert {"barge": True} not in _said(hearing, "hmm", sure=False)


def test_after_kairu_is_quiet_the_echo_rule_ends(hearing):
    hearing.set_echo("")
    hearing.clock += 5
    assert {"order": "photosynthesis is how plants make food", "breath": 1} in _said(hearing, "photosynthesis is how plants make food")


def test_the_listener_hears_the_mic_while_kairu_speaks_only_with_barge_in():
    from kairu.config import ROOT
    text = (ROOT / "kairu" / "voice" / "listen.py").read_text(encoding="utf-8")
    assert 'if paused and not barge:' in text and 'hasattr(hearing, "set_echo")' in text


# --- listening from the start: only your setting, and never a session by itself ----------------------------------------

class _UI:
    def __init__(self):
        self.said = []

    def say(self, text):
        self.said.append(text)

    def show(self):
        self.said.append("<shown>")

    def mic_shown(self, on):
        pass

    def heard(self, text):
        pass


class _Client:
    def __init__(self, up=True, mode="normal"):
        self.up, self.mode, self.ran = up, mode, []

    def status(self):
        from kairu import channel
        if not self.up:
            raise channel.ChannelError("down")
        return {"mode": self.mode}

    def run(self, action, granted=None):
        self.ran.append(action.name)
        return {"run": 1}

    def run_status(self, run):
        return {"outcome": None}

    def end(self, run):
        pass


def _voice(tmp_path, monkeypatch, at_start, client):
    from kairu.bar import voice
    from kairu.voice import link

    class Server:
        def __init__(self, data_dir):
            pass

        def accept(self, poll):
            import time
            time.sleep(poll)

        def stop(self):
            pass

        def close(self):
            pass

    monkeypatch.setattr(link, "Server", Server)
    monkeypatch.setattr(voice, "AT_START_WAIT", 0.01)
    monkeypatch.setattr(voice, "START_SECONDS", 0.3)
    cfg = _config(tmp_path, "  listen_at_start: true\n" if at_start else "")
    return voice.VoiceControl(cfg, client, object(), _UI())


def _wait(condition):
    import time
    for _ in range(200):
        if condition():
            return True
        time.sleep(0.01)
    return False


def test_without_the_setting_the_mic_stays_off_at_start(tmp_path, monkeypatch):
    client = _Client()
    control = _voice(tmp_path, monkeypatch, False, client)
    control.listen_at_start("the bar started")
    assert not _wait(lambda: client.ran) and control.state == "off"
    control.close()


def test_with_the_setting_the_mic_listens_for_kairu_without_a_session_or_showing_the_bar(tmp_path, monkeypatch):
    client = _Client()
    control = _voice(tmp_path, monkeypatch, True, client)
    control.listen_at_start("the bar started")
    assert _wait(lambda: client.ran == ["voice.listen"])
    assert control._want_session is False and "<shown>" not in control.ui.said
    control.close()


def test_it_waits_for_guardian_and_never_starts_after_an_emergency_stop(tmp_path, monkeypatch):
    late = _Client(up=False)
    control = _voice(tmp_path, monkeypatch, True, late)
    control.listen_at_start("the bar started")
    late.up = True
    assert _wait(lambda: late.ran == ["voice.listen"])
    control.close()
    stopped = _Client(mode="safe")
    control = _voice(tmp_path, monkeypatch, True, stopped)
    control.listen_at_start("you unlocked the PC")
    assert not _wait(lambda: stopped.ran) and control.state == "off"
    control.close()


def test_only_the_bar_start_and_your_unlock_call_it():
    import re
    from kairu.config import ROOT
    callers = [path.relative_to(ROOT).as_posix() for path in (ROOT / "kairu").rglob("*.py")
               if re.search(r"\blisten_at_start\(", path.read_text(encoding="utf-8")) and path.name != "voice.py"]
    assert callers == ["kairu/bar/app.py"]
    app = (ROOT / "kairu" / "bar" / "app.py").read_text(encoding="utf-8")
    assert "SessionWatch(lambda why: voice.mic_off(f\"Mic off: {why}.\"), voice.listen_at_start)" in app


def test_unlocking_tells_the_bar_and_locking_still_turns_the_mic_off():
    from kairu.bar import session_watch
    told, back = [], []
    watch = session_watch.SessionWatch.__new__(session_watch.SessionWatch)
    watch.on_change, watch.on_back = told.append, back.append
    watch._tell("the PC locked")
    watch._tell(session_watch.BACK_EVENTS[0x8], back=True)
    assert told == ["the PC locked"] and back == ["you unlocked the PC"]
    watch.on_back = None
    watch._tell("you signed in", back=True)  # without listen_at_start nothing is called


# --- fixes for the first real run on Windows (found by reading, before the laptop test) --------------------------------

def test_kairus_browser_opens_its_pages_to_ui_automation():
    from pathlib import Path
    from kairu.tasks import web
    given = web.arguments(Path("C:/k/data/browser-profile"), "https://claude.ai/new")
    assert "--force-renderer-accessibility" in given and given[-1] == "https://claude.ai/new"


def test_ui_automation_answers_in_utf8_both_ways():
    from kairu import hands
    from kairu.config import ROOT
    assert "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false" in hands.UIA_SCRIPT
    assert 'encoding="utf-8"' in (ROOT / "kairu" / "hands.py").read_text(encoding="utf-8")
