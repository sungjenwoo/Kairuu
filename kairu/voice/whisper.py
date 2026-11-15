"""Hearing with Whisper (voice.engine: whisper-base.en, the default, or whisper-tiny.en): sound in, the same events as
kairu/voice/hearing.py out.

    the speech gate   decides, a tenth of a second at a time, whether someone is speaking: the sound's level against the
                      room's own noise (numpy, no model). Whisper runs only on what it lets through: in a silent room, never.
    Whisper base.en   (or tiny.en) hears each utterance whole, once it has ended (a pause of 0.6 s), with Kairu's own words as a hint,
                      in a thread of its own so the microphone is never kept waiting. faster-whisper, int8, on the CPU.
    the words         the same rules as for Vosk (kairu/voice/words.py): "Kairu" first, then the order; fillers out, levels
                      as digits, the usual mishearings put right, one short question instead of a guess.

The hint is words only (VOCABULARY): how Kairu's names and order words are spelled. Never a whole example order, which made
Whisper "hear" that order when it was not said (8 Nov 2026), and the tests check it does not invent one.

An utterance is what you say between pauses. When Whisper has heard it, it must begin with "Kairu" (or be said within a
session), as with Vosk: outside a session, an utterance without "Kairu" is dropped at once, nothing shown, kept or sent.
"Kairu, stop" (or "stop" in a session) is the emergency stop; the listener writes it as soon as Whisper's words are ready.

Sound is only ever in memory: each utterance is handed to Whisper as numbers and dropped after it; nothing is written.
"""

import difflib
import os
import queue
import re
import sys
import threading
import time
from collections import deque
from dataclasses import dataclass, field

from kairu.voice import words as w

RATE = 16000
FRAME = 320  # samples: 20 ms
SPEECH_LEVEL = 300  # a voice at the microphone is always louder than this (16-bit RMS, about -40 dBFS)
OVER_NOISE = 3.0  # and this many times louder than the room's own steady noise
VOICED_FRAMES = 2  # of the 20 ms frames in a tenth of a second, this many loud ones make it speech
END_CHUNKS = 6  # a pause of 0.6 s ends an utterance
BEFORE_CHUNKS = 3  # 0.3 s from before the first loud frame, so the first sound of "Kairu" is not cut off
LEAST_SPEECH_FRAMES = 12  # 0.24 s of loud frames at least, or it was a click, a tap or a cough, and Whisper never hears it
MOST_SECONDS = 12.0  # an utterance longer than this is heard in parts
NOISE_FRAMES = 150  # the room's noise: the quietest tenth of the last 3 s
SESSION_SECONDS = 30.0
REPLY_SECONDS = 8.0  # after Kairu asks its follow-up question: this long for your answer, then quiet
ECHO_GRACE = 1.5  # voice.barge_in: an utterance that ends this soon after Kairu stopped speaking may still be its echo
ECHO_SHARE = 0.6  # of the words heard, this share or more are words Kairu was saying: it is Kairu's own voice, left out
BARGE_WORDS = frozenset({"wait", "stop", "enough", "quiet", "hold", "pause", "shush", "sorry", "no", "excuse", "hey", "listen", "on", "me", "a", "sec", "second", "minute"})
ASKED_SECONDS = 20.0  # an answer to "Did you mean 30?" this soon after it

PROMPT = "Kairu, Notepad, Chrome."  # Whisper's prompt: how the names are spelled (the only hint before 10 Nov 2026)
VOCABULARY = ("Kairu, volume, brightness, open, close, Chrome, Notepad, what's open, search, weather, Google, find, move, "
              "rename, delete, undo, thank you, stop, yes, no, Hyderabad, Claude, remember.")  # its hotwords: Kairu's order words, never a whole order
# On Piper's four Indian English voices (72 orders and sentences, 10 Nov 2026), tiny.en got 41 right with the prompt alone,
# 53 with these words as its prompt, 56 with them as hotwords beside the prompt; none of the three invented an order. In
# the owner's own voice (10 Nov 2026), base.en with this hint got 10 of 10 orders right, tiny.en with it 8 of 10.
SURE_LOGPROB = -1.0  # Whisper's own average log-probability below which it was not sure what it heard
NO_SPEECH = 0.6  # Whisper's own score that a piece was not speech at all: above it, it is noise, dropped unheard
NO_SPEECH_UNSURE = 0.3  # and above this when Whisper was not sure of the words either. Measured 10 Nov 2026: the recorded
# orders 0.00-0.07; keyboard taps that base.en wrote as "Pup, pup, pup" 0.84, a loud hiss it wrote as "I'm sorry." 0.53
# (log-probability -1.88), one tiny.en wrote as "Okay." 0.43. Whisper's own rule is the same shape (0.6 with -1.0).
MOST_TOKENS = 48  # an order is short; more than this is Whisper running on
THREADS = 2  # as fast as 4 on the owner's PC, and less memory (tiny.en and base.en)
BIG_THREADS = 4  # the bigger models (small.en up to large-v3-turbo) are much faster with 4

# faster-whisper's package loads these for decoding sound files (PyAV) and downloading models (huggingface_hub), which the
# listener never does: the sound comes from memory, and `kairu voice setup` downloads. Stood in for while it loads.
NOT_IN_THE_LISTENER = ("av", "huggingface_hub")
TEST_WHISPER = "KAIRU_TEST_WHISPER"


# --- the speech gate --------------------------------------------------------------------------------------------------

class SpeechGate:
    """A tenth of a second at a time: is someone speaking? When an utterance ends, its sound (16-bit, in memory)."""

    def __init__(self, rate: int = RATE):
        import numpy
        self.numpy = numpy
        self.rate = rate
        self.levels: deque = deque(maxlen=NOISE_FRAMES)
        self.speaking = False
        self.before: deque = deque(maxlen=BEFORE_CHUNKS)
        self.kept: list[bytes] = []
        self.quiet = 0
        self.loud_frames = 0
        self.gated = 0  # tenths of a second the gate kept from Whisper (for the idle measure)

    def noise(self) -> float:
        if len(self.levels) < 10:
            return 0.0
        return float(self.numpy.percentile(self.numpy.fromiter(self.levels, float), 10))

    def feed(self, sound: bytes) -> tuple[str | None, bytes]:
        """("start", b""), ("end", the utterance), ("dropped", b"") or (None, b"")."""
        np = self.numpy
        samples = np.frombuffer(sound[:len(sound) - len(sound) % (2 * FRAME)], np.int16).astype(np.float32)
        frames = samples.reshape(-1, FRAME) if samples.size else samples.reshape(0, FRAME)
        levels = np.sqrt(np.mean((frames - frames.mean(axis=1, keepdims=True)) ** 2, axis=1)) if len(frames) else np.zeros(0)
        line = max(SPEECH_LEVEL, OVER_NOISE * self.noise())
        loud = int(np.count_nonzero(levels > line))
        self.levels.extend(float(level) for level in levels)
        voiced = loud >= min(VOICED_FRAMES, max(len(levels), 1))
        if not self.speaking:
            self.before.append(sound)
            if not voiced:
                self.gated += 1
                return None, b""
            self.speaking, self.kept, self.quiet, self.loud_frames = True, list(self.before), 0, loud
            self.before.clear()
            return "start", b""
        self.kept.append(sound)
        self.loud_frames += loud
        self.quiet = 0 if voiced else self.quiet + 1
        if self.quiet < END_CHUNKS and len(self.kept) * len(sound) < MOST_SECONDS * self.rate * 2:
            return None, b""
        utterance, enough = b"".join(self.kept[:len(self.kept) - max(self.quiet - 2, 0)]), self.loud_frames >= LEAST_SPEECH_FRAMES
        self.speaking, self.kept, self.quiet, self.loud_frames = False, [], 0, 0
        return ("end", utterance) if enough else ("dropped", b"")


# --- Whisper ----------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Heard:
    text: str
    sure: bool
    score: float = field(default=0.0, compare=False)  # Whisper's lowest average log-probability (for `kairu voice check`)
    dropped: int = field(default=0, compare=False)  # pieces dropped as noise (no_speech_prob), for `kairu voice check`


def load_faster_whisper():
    """faster-whisper without PyAV or the Hugging Face downloader: stand-ins while its package loads, gone from sys.modules
    after it, so the real ones still load if anything asks for them. What faster-whisper took from them refuses to run."""
    import types

    def not_here(*args, **kwargs):
        raise RuntimeError("not loaded in the listener: the sound comes from memory, and `kairu voice setup` downloads models")

    stand_ins = {}
    for name in NOT_IN_THE_LISTENER:
        if name not in sys.modules:
            stand_ins[name] = module = types.ModuleType(name)
            module.__getattr__ = lambda attribute, name=name: not_here
    sys.modules.update(stand_ins)
    try:
        import faster_whisper
    finally:
        for name, stand_in in stand_ins.items():
            if sys.modules.get(name) is stand_in:
                del sys.modules[name]
    return faster_whisper


def noise(segment) -> bool:
    """Whisper wrote words for this piece, but by its own score it was not speech: taps, a hiss, a fan."""
    return segment.no_speech_prob > NO_SPEECH or (segment.no_speech_prob > NO_SPEECH_UNSURE and segment.avg_logprob < SURE_LOGPROB)


class Whisper:
    """Whisper from its folder (data/voice/faster-whisper-base.en, or -tiny.en), hearing one utterance at a time."""

    def __init__(self, folder, hint: str = PROMPT, threads: int = THREADS, beam: int = 5, hotwords: str | None = VOCABULARY):
        self.hint, self.beam, self.hotwords = hint, beam, hotwords
        self.model = load_faster_whisper().WhisperModel(str(folder), device="cpu", compute_type="int8", cpu_threads=threads)

    def __call__(self, sound: bytes) -> Heard:
        import numpy
        samples = numpy.frombuffer(sound, numpy.int16).astype(numpy.float32) / 32768
        segments, _ = self.model.transcribe(
            samples, language="en", beam_size=self.beam, temperature=0.0, initial_prompt=self.hint or None, vad_filter=False,
            condition_on_previous_text=False, without_timestamps=True, max_new_tokens=MOST_TOKENS, hotwords=self.hotwords)
        segments = list(segments)
        heard = [segment for segment in segments if not noise(segment)]
        text = " ".join(segment.text.strip() for segment in heard).strip()
        score = min((segment.avg_logprob for segment in heard), default=0.0)
        sure = bool(heard) and score >= SURE_LOGPROB and all(segment.compression_ratio < 2.4 for segment in heard)
        return Heard(text, sure, round(score, 2), len(segments) - len(heard))


class StandInWhisper:
    """The tests' pretend Whisper (KAIRU_TEST_WHISPER names a JSON file: {recording: [what Whisper hears, ...]}). It "hears"
    the recording the pretend mic (KAIRU_TEST_MIC) played last, so the tests run the real speech gate with no model. Each
    time it hears, it adds the time and the recording's name to heard.log beside the pretend mic (never the words)."""

    def __init__(self, script: str, mic_folder: str):
        import json
        from pathlib import Path
        self.script = {name: list(said) for name, said in json.loads(Path(script).read_text(encoding="utf-8")).items()}
        self.mic = Path(mic_folder)

    def __call__(self, sound: bytes) -> Heard:
        log = self.mic / "played.log"
        played = log.read_text(encoding="utf-8").split() if log.exists() else []
        name = re.sub(r"^(?:zz)?\d+_|\.cue$", "", played[-1]) if played else ""
        said = self.script.get(name) or [""]
        text = said.pop(0) if len(said) > 1 else said[0]
        with open(self.mic / "heard.log", "a", encoding="utf-8") as heard:
            heard.write(f"{time.time():.6f} {name}\n")
        return Heard(text, True)


def transcriber(folder):
    """The real Whisper, or the tests' pretend one."""
    if os.environ.get(TEST_WHISPER):
        from kairu.voice import mic
        return StandInWhisper(os.environ[TEST_WHISPER], os.environ.get(mic.TEST_MIC, "."))
    name = str(folder).lower()
    big = any(size in name for size in ("large", "medium", "small"))
    if not big:
        return Whisper(folder)
    # the bigger models: 4 threads, and one best guess instead of five (beam 1): they hear well enough without the beam,
    # and it takes about a third off each sentence on a laptop CPU (the owner's "it must answer quickly", 15 Nov 2026)
    return Whisper(folder, threads=min(BIG_THREADS, os.cpu_count() or 2), beam=1)


# --- "Kairu" in Whisper's words ---------------------------------------------------------------------------------------

KAIRU_HEARD = frozenset({"kairu", "kyru", "kairo", "cairo", "kiru", "karu", "kyro", "kairou", "kyrou", "carew", "cairu",
                         "kairoo", "kyroo", "kaeru", "kaoru", "kayru", "kiro", "kyle", "kai",
                         # more of Whisper's spellings of it (15 Nov 2026: the owner said "Kairu" was often not caught)
                         "kaira", "kairi", "kaiyu", "kairos", "karoo", "kyra", "kira", "kyrie", "kayro", "kairoh", "cairou"})
GREETINGS = frozenset({"hey", "hi", "hello", "ok", "okay", "oh", "o", "yo", "hay"})  # "Hey Kairu", "Okay Kairu"
KAIRU_END = frozenset({"ru", "roo", "rue", "rou", "ro"})


def tokens(text: str) -> list[str]:
    return re.sub(r"[^a-z0-9' ]", " ", text.lower().replace("-", " ")).split()


def split_wake(text: str) -> tuple[bool, list[str]]:
    """(did it begin with "Kairu", the words after it), for Whisper's whole sentences."""
    said = tokens(text)
    if len(said) >= 2 and said[0] in GREETINGS:  # "hey Kairu ...": the greeting goes, never into an order
        woke, rest = split_wake(" ".join(said[1:]))
        if woke:
            return True, rest
    if said and (said[0] in KAIRU_HEARD or difflib.SequenceMatcher(None, said[0], "kairu").ratio() >= 0.75):
        rest = said[1:]
        return True, rest[1:] if rest[:1] and rest[0] in KAIRU_END else rest  # "kai ru", "ky roo"
    if len(said) >= 2 and difflib.SequenceMatcher(None, said[0] + said[1], "kairu").ratio() >= 0.8:
        return True, said[2:]  # "car ooh"
    return False, said


# --- the hearing ------------------------------------------------------------------------------------------------------

class WhisperHearing:
    """Sound in, events out, as kairu/voice/hearing.py's Hearing: the listener uses either. `hear` is a Whisper (or the
    tests' stand-in); with background=True it hears in its own thread, so the microphone is read on time meanwhile."""

    def __init__(self, hear, rate: int = RATE, background: bool = True):
        self.hear, self.rate = hear, rate
        self.gate = SpeechGate(rate)
        self.session = False
        self.stopped = False
        self.talking = False
        self.clock = 0.0
        self.last_word = 0.0
        self._reply_from, self._reply_seconds = None, REPLY_SECONDS
        self.breath = 0
        self.heard_at = None  # when Whisper's words for the last utterance were ready (time.time())
        self.whisper_runs = 0
        self._asked = None  # (the order to say instead, when) after "Did you mean 30?"
        self._echo: tuple[set, float] | None = None  # voice.barge_in: (the words Kairu is saying, until when)
        self._waiting = 0  # utterances handed to Whisper and not heard yet
        self._results: queue.SimpleQueue = queue.SimpleQueue()
        self._work: queue.SimpleQueue | None = None
        if background:
            self._work = queue.SimpleQueue()
            threading.Thread(target=self._hearing, name="kairu-whisper", daemon=True).start()

    # --- what the listener asks ----------------------------------------------------------------------

    def start_session(self) -> list[dict]:
        if self.stopped:
            return []
        self.session = True
        self.last_word = self.clock
        self._reply_from = None
        return [{"wake": True, "alone": True}]

    def listen_for_reply(self, seconds: float = REPLY_SECONDS) -> list[dict]:
        """Kairu has just asked its follow-up question, with the mic already on: listen for your answer, without "Kairu",
        for this long (at most REPLY_SECONDS); once you speak, the session runs as usual. Never switches the mic on."""
        if self.stopped:
            return []
        self.session = True
        self.last_word = self.clock
        self._reply_from, self._reply_seconds = self.clock, min(float(seconds), REPLY_SECONDS)
        return [{"reply": True}]

    def _quiet_after(self) -> float:
        """SESSION_SECONDS, or the reply window's length while you have not spoken since Kairu asked."""
        if self._reply_from is not None and self.last_word <= self._reply_from:
            return self._reply_seconds
        return SESSION_SECONDS

    def feed(self, sound: bytes) -> list[dict]:
        if self.stopped or not sound:
            return []
        self.clock += len(sound) / (2 * self.rate)
        events: list[dict] = []
        self._collect(events)
        if self.stopped:
            return events
        happened, utterance = self.gate.feed(sound)
        if happened == "start":
            self.talking = True
            events.append({"talking": True})
        elif happened in ("end", "dropped"):
            self.talking = False
            events.append({"talking": False})
            if happened == "end":
                self._waiting += 1
                self.whisper_runs += 1
                if self._work is None:
                    self._results.put((self._heard(utterance), time.time()))
                    self._collect(events)
                else:
                    self._work.put(utterance)
        if self.session and not self.talking and not self._waiting and self.clock - self.last_word > self._quiet_after():
            self.session = False
            events.append({"quiet": True})
        return events

    def set_echo(self, speaking: str) -> None:
        """voice.barge_in: what Kairu is saying now ("" when it is quiet). Its words are left out for ECHO_GRACE after."""
        if speaking:
            self._echo = (set(tokens(speaking)), self.clock + ECHO_GRACE)
        elif self._echo:
            self._echo = (self._echo[0], min(self._echo[1], self.clock + ECHO_GRACE))

    def _echoing(self) -> set | None:
        if self._echo and self.clock <= self._echo[1] + END_CHUNKS * 0.1:
            return self._echo[0]
        self._echo = None
        return None

    def close(self) -> None:
        if self._work is not None:
            self._work.put(None)

    # --- Whisper, in its own thread ------------------------------------------------------------------

    def _hearing(self) -> None:
        while (utterance := self._work.get()) is not None:
            self._results.put((self._heard(utterance), time.time()))

    def _heard(self, utterance: bytes) -> Heard:
        try:
            return self.hear(utterance)
        except Exception as error:  # Whisper failing on one utterance must not end the listener
            print(f"voice.listen: Whisper could not hear that ({type(error).__name__})", file=sys.stderr, flush=True)
            return Heard("", False)

    def _collect(self, events: list[dict]) -> None:
        while not self.stopped:
            try:
                heard, at = self._results.get_nowait()
            except queue.Empty:
                return
            self._waiting -= 1
            self.heard_at = at
            self._utterance(heard, events)

    # --- what was heard, made into events, the same way as Vosk's ----------------------------------------

    def _utterance(self, heard: Heard, events: list[dict]) -> None:
        spoken = self._echoing()
        if spoken is not None:  # Kairu was speaking (voice.barge_in)
            words = tokens(heard.text)
            if not words or sum(word in spoken for word in words) >= ECHO_SHARE * len(words):
                return  # Kairu's own voice from the speakers: never an order, never shown
            first, _ = split_wake(heard.text)
            if heard.sure and (first or len(words) >= 2 or words[0] in BARGE_WORDS):
                events.append({"barge": True})  # you talked over Kairu: the bar ends voice.speak
                if len(words) <= 3 and set(words) <= BARGE_WORDS - {"stop", "no"}:
                    return  # "wait", "hold on": only to stop Kairu talking, never an order ("stop" is still the stop)
        woke, said = split_wake(heard.text)
        if not said and not woke:
            return
        self.breath += 1
        self.last_word = self.clock
        if not self.session and woke and not heard.sure and not said:
            # "Kairu" alone, and Whisper not quite sure: open a short window (REPLY_SECONDS) and say "Go ahead". Nothing it
            # half-heard ever becomes an order: only what you say next does, and silence closes it again.
            self.session = True
            self._reply_from, self._reply_seconds = self.clock, REPLY_SECONDS
            events.append({"wake": True, "alone": True})
            return
        if not self.session and (not woke or not heard.sure):
            return  # no "Kairu" (or Whisper not sure it heard one), no session: dropped, never shown or kept
        if woke and not self.session:
            self.session = True
            events.append({"wake": True, "alone": not w.clean(said)})
        text = w.clean(said)
        if not text:
            return
        if not w.is_yes_or_digits(text):
            events.append({"heard": text})  # what you said, in the bar's words line; never a PIN said aloud
        asked, self._asked = self._asked, None
        if w.is_stop(text):
            self.stopped, self.session = True, False
            events.append({"stop": True})
        elif w.is_thanks(text):
            self.session = False
            events.append({"thanks": True})
        elif w.is_yes_or_digits(text):
            if asked and self.clock - asked[1] < ASKED_SECONDS and text.split()[0] not in ("no", "nope"):
                events.append({"unclear": w.say_it_again(asked[0])})  # a spoken yes is still never an order
            else:
                events.append({"ignored": "yes or digits"})
        elif question := w.unclear(text, 1.0 if heard.sure else 0.0):
            instead = w.asked_instead(text)  # "Did you mean 30?", "Did you mean set the volume to 30?"
            if instead and question == instead[0]:
                self._asked = (instead[1], self.clock)
            events.append({"unclear": question})
        else:
            events.append({"order": text, "breath": self.breath})
