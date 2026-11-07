# Kairu's light voice (Sprint Day 2)

You switch the mic on in the Kairu bar, say "Kairu" (or press Ctrl+Alt+V), and talk. Your words appear in the bar as you say
them, each order goes to the same task core as a typed one, Guardian decides every step, and Kairu answers aloud in one short
line. Everything runs on this PC, offline, on the current 7.7 GB of RAM: no sound and no words ever leave it.

Built per *Staged Implementation Plan v1.8* (section 4a) and ADR-029 item 1 ("voice before the RAM upgrade, light"). The full
voice (your-voice-only check, a bigger model) still comes after the RAM upgrade.

## Set it up (once)

In your Guardian folder:

```
kairu voice setup            downloads the small speech model (39.3 MiB) from alphacephei.com, checks its SHA-256
kairu voice status           the voice switch, the model, the key, and Windows' microphone setting
```

Setup is yours to run; it is never a Kairu action (no executor, skill or request can start it). It downloads from
`alphacephei.com` only, checks the file's SHA-256 against the value pinned in `kairu/voice/models.py`, unpacks it into
Guardian's data folder (`data/voice/`) and deletes the download. A file with the wrong hash is deleted and nothing is unpacked.
The model never goes into the repository (`.gitignore`).

Then turn voice on in `config.yaml` (it ships off) and restart Guardian and the bar:

```yaml
voice:
  enabled: true
  # model: small-en-us   # or small-en-in (then run `kairu voice setup` again)
  # key: V               # Ctrl+Alt+this letter starts listening; never K, and not tasks.bar_key
```

```
kairu guardian quit
kairu guardian run
kairu bar quit
kairu bar
```

## Using it

| You | Kairu |
| --- | --- |
| Click **Mic** in the bar, or press **Ctrl+Alt+V** | The mic comes on ("Mic on", green), the bar says and shows "Go ahead, I'm listening." |
| "Kairu" | Wakes up: the bar opens and says "Go ahead, I'm listening." |
| "Kairu, open Chrome and set volume to 30" | Both steps, in order, each through Guardian. One short line back, aloud and in the bar |
| Keep talking | Each order runs as soon as you pause (about half a second), while you say the next |
| "um", "okay so" | Ignored |
| "Kairu, open" | One short question ("Open what?"), never a guess |
| "Kairu, search the weather" | Goes to `brain.ask` (with web research if it is on); the short answer is spoken and shown |
| "Kairu, restart" | The approval card opens. Only your **typed** "yes" and PIN answer it. A spoken "yes" or PIN is ignored |
| "thank you" | "You're welcome." The session ends; Kairu waits for "Kairu" again |
| 30 seconds without a word | The session ends quietly |
| "Kairu, stop" (or "stop" in a session) | The same emergency stop as Ctrl+Alt+K and the bar's Stop: everything halts, the mic goes off, Safe Mode until `kairu resume` ("yes" + PIN typed) |
| Click **Mic on** again | The mic goes off |

**The mic is off** when the bar starts, and so after every restart and sign-in. It also goes off on every emergency stop,
when the PC locks or sleeps, when you sign out, and if the listener ends for any reason. Nothing turns it back on by itself.

**Only your own click or keystroke turns it on.** The mic button's own command and Ctrl+Alt+V's own handler are the only
code that calls it, and a test reads the code to check. No spoken order, Kairu action, phone message, web page or test switch
can: Guardian may be asked to run `voice.listen` by anything, but the listener first says hello to the bar with a session
token, and the bar makes a token only when you switch the mic on. A listener with any other token is refused before it opens
the microphone (a test proves it hears nothing).

**If Windows' microphone privacy setting blocks the mic,** the bar says so plainly ("Windows' privacy setting blocks the
microphone for desktop apps (Settings > Privacy & security > Microphone > ...)"). Kairu only reads the setting, never changes
it, and never tries another way in. If the microphone sends only silence (for example, its volume is at 0 %), the bar says that too.

## How it works

```
 the bar (kairu/bar/)                         Guardian                         voice.listen (kairu/voice/)
 ─────────────────────                        ────────                         ───────────────────────────
 your click / Ctrl+Alt+V ── run voice.listen {session token} ──▶ decides (Low) ──▶ starts it, in its job
 voice link (named pipe) ◀────────────── hello + token ─────────────────────────── connects; mic opens only if accepted
 shows live words        ◀────────────── what was heard, every 0.1 s ──────────── waveIn → Vosk (two recognizers)
 task core.handle(order) ── each step: check / run ──▶ decides, runs it
 voice.speak {line}      ── run ──▶ decides (Low) ──▶ Windows' own voice (SAPI)
 "paused" while speaking ────────────────────────────────────────────────────▶ hears silence instead of the mic
                                                                                "Kairu, stop" → the emergency stop
```

- **Hearing** (`kairu/voice/hearing.py`): one small Vosk model, two recognizers on the same sound. The word recognizer has the
  whole vocabulary. The wake recognizer has a tiny grammar: `cairo`, `kai ru`, `kai rue`, `carew`, `stop` and `[unk]` for
  everything else. "Kairu" is not in the model's vocabulary; these are the words it hears for it. When an utterance ends, the
  wake recognizer says whether it began with "Kairu" and where "Kairu" ended, and the words after that are the order.
- **Outside a session, an utterance without "Kairu" is dropped at once**: nothing is shown, kept or sent.
- **Words** (`kairu/voice/words.py`): fillers out, levels as digits ("thirty" → 30), the small model's usual mishearings put
  right ("said volume" → "set volume", "note pad" → "notepad"). A lone verb gets one short question. A free-form sentence that
  is neither a skill nor a question gets "Sorry, I didn't catch that", never a guess.
- **Speaking** (`kairu/voice/speak.py`): SpVoice through ctypes and COM, as plain text (words in it can never change the voice).
  One short line: the first sentence of the reply; the whole reply is shown. Kairu waits until you have been quiet for 0.6 s.
- **The mic pauses while Kairu speaks**: the bar tells the listener, which feeds the model silence instead of the microphone
  until 0.4 s after Kairu has finished, so Kairu never hears or obeys itself.
- **The microphone** (`kairu/voice/mic.py`): Windows' own waveIn functions through ctypes; 16 kHz mono, a tenth of a second at a
  time, in memory only, and wiped when it closes.

## How the safety rules are kept

- **Every spoken order goes through Guardian exactly like a typed one**: the same task core, the same `GuardianClient.run`.
  Nothing in Guardian's decisions changed.
- **Voice can never approve.** A High step (sleep, restart, shutdown) opens the bar's card, answered only by your typed "yes"
  and PIN. Orders said while the card is open are dropped; a spoken "yes", "no" or string of digits is never an order. No voice
  code touches the card (a test reads the code to check).
- **Critical stays blocked.** `voice.listen` and `voice.speak` are Low, `feature: voice`, `private: true`; any other `voice.*`
  action is not in `policy.yaml`, so it is denied.
- **No sound is ever written to disk**, and no sound or transcript leaves the PC. Transcripts never reach the audit log: the
  orders' skills, `brain.ask`, `voice.listen` (its session token) and `voice.speak` (its line) are all `private: true`, so only
  hashes are kept. Tests check both, after a whole spoken session.
- **The listener runs nothing itself.** Its one deed is "Kairu, stop", which it writes straight to Guardian's database (the
  same function as the bar's Stop), so it works even while the bar is busy.
- **Its processes belong to Guardian**: an emergency stop ends `voice.listen` and `voice.speak` with everything they started.
- **The emergency stop is still under 1 second**, and Ctrl+Alt+K is untouched.

## Honest limits

- **No your-voice-only check yet.** Spoken words are data, and an order spoken by someone else, or by a video, is treated like
  yours: decided by Guardian with the same tiers (so High still needs your typed PIN). The check comes with the full voice
  after the RAM upgrade.
- **The small model can mishear**, especially names it does not know and fast speech. It was chosen and tested with Windows'
  own (US English) voices, not yours: your gate test is the real measure. If it hears you badly, try `voice.model: small-en-in`.
- **"Kairu" is heard as a sound-alike**, so a name like "Kai" or "Kyra" at the start of a sentence can wake it (see below).
- **No barge-in**: while Kairu speaks the mic is paused, so words you say over it are not heard.
- **"Kairu, stop" is heard at the end of the utterance**, about 0.9 s after you finish the word; the stop itself then takes
  under 0.1 s. Ctrl+Alt+K and the bar's Stop are still the fastest.
- **Voice is built for Windows.** On Linux the listener says there is no microphone; the tests run there with recorded sounds.

## Measured while building (6-7 Nov 2026, the owner's PC, i5-1135G7, 7.7 GB, Python 3.12)

| Measure | Result |
| --- | --- |
| The voice process (`voice.listen`, the model, two recognizers), limit 300 MB | **183 MiB** (192 MB) |
| The bar's own process with voice on, limit 60 MB | 45 MiB |
| "Kairu, stop" during `kairu demo`, through a real test Guardian | halted **0.069 s** after the stop; the mic off |
| "Kairu, stop" heard after the word ended | 0.87 s (sound time) |
| Wake word, 180 synthetic clips (3 Windows voices × 4 ways of saying "Kairu" × 3 speeds × 5 follow-ups) | **179 woke, 1 missed** |
| "Kairu, stop", 36 of those clips | 36 stopped; **0 false stops** in the other 144 and in 120 sentences without "Kairu" |
| False wakes, 120 synthetic sentences without "Kairu" (40 × 3 voices) | **7**, all on look-alike names at the start ("Kai went…", "Kyra and Cyrus…", "Carry the bags…"); **0 of the 81 ordinary sentences** |
| Orders understood exactly after "Kairu" ("open notepad", "what time is it", "set volume to 20") | 91 of 108 (84 %); the misses are the model mishearing one synthetic voice |
| `kairu voice setup`, real download from alphacephei.com | 36 s, SHA-256 checked |
| Windows' voice (SAPI through ctypes) | works; a short line takes about 3.5 s with start-up |

None of these used your voice: the microphone here was only opened for a 2-second level check, which read 0 % input volume (see
"Your microphone", below). The gate test measures the real thing.

## Your microphone

On 6 Nov 2026 the default microphone, "Microphone (Realtek(R) Audio)", was **not muted but its input volume was at 0 %**, so it
sent silence. Please raise it before the gate test: Settings > System > Sound > Input > Volume. Kairu never changes it.
Windows' privacy setting allowed desktop apps to use the microphone.

## Proposed ADR items (for you to accept or change; the ADR register is not edited)

1. **Model: `small-en-us` (vosk-model-small-en-us-0.15) by default, `small-en-in` the other choice.** You preferred the Indian
   English model. Both exist and both were tried on this PC, with the same hearing code and the same 300 synthetic clips:

   | | small-en-us | small-en-in |
   | --- | --- | --- |
   | "Kairu" woke it (of 180) | **179** | 106 |
   | "Kairu, stop" stopped it (of 36) | **36** | 22 |
   | False wakes (of 120 sentences without "Kairu") | **7** | 50 |

   The Indian model also lacks words Kairu needs, such as "notepad". The test voices are Windows' US English ones, which
   favours the US model, so this is the less certain half of the choice: your gate test decides. `voice.model: small-en-in`
   switches, after `kairu voice setup`.
2. **Wake method: a second recognizer with a small grammar** of the model's sound-alikes for "Kairu" (`cairo`, `kai ru`,
   `kai rue`, `carew`) plus `stop` and `[unk]`, on the same sound as the word recognizer; "Kairu" must begin the utterance, and
   word times say where it ends.
3. **Key: Ctrl+Alt+V**, as asked; it was free on this PC. `voice.key` (any letter but K and the bar's) if it is taken.
4. **No audio-capture package.** The microphone is read with Windows' waveIn functions through ctypes; Vosk is the only new package.
5. **"stop" alone, said within a session, is the emergency stop too**, like "Kairu, stop". Outside a session only "Kairu, stop" is.
6. **A session ends after 30 seconds without a word**, as well as on "thank you", so the mic does not keep taking orders forever.
7. **Free-form words that are neither a skill nor a question** ("to you", "go ahead") get "Sorry, I didn't catch that",
   instead of going to `brain.ask` as typed ones do: by voice, a misheard order must not become a question to the cloud.
8. **`voice.speak` is `private: true` too** (you asked it for `voice.listen`): its line may repeat your words.
9. **The listener writes "Kairu, stop" itself**, with the same function as the bar's Stop, rather than through the bar.

## The gate test (you, about 15 minutes)

After `kairu voice setup`, voice on, Guardian and the bar restarted, your microphone volume up:

```
.venv-guardian\Scripts\python tools\sprint_day2_gate.py
```

It walks you through 9 steps, one spoken order at a time, waiting until each reaches Guardian, and prints PASS or FAIL for each.
`--step N` runs one again. It never hears you itself and never types into the bar; typing into its window never answers a
question. It puts your volume back afterwards. Step 7 ends in Safe Mode, and it asks for your typed "yes" and PIN to leave it.

## Files

```
kairu/voice/
  hearing.py   sound in, events out: the two recognizers, the wake word, sessions, "thank you", "Kairu, stop"
  words.py     what was heard, made into an order: fillers, numbers, mishearings, the one short question
  listen.py    voice.listen: the mic, the model and the voice link; opens the mic only for the bar's token
  speak.py     voice.speak: Windows' own voice
  mic.py       waveIn through ctypes, Windows' privacy setting (read only), the tests' pretend mic
  link.py      the bar's private line to its listener
  models.py    the two models, pinned, and `kairu voice setup`
kairu/bar/
  voice.py          the mic switch, orders one at a time, answers aloud, mic off on every stop
  session_watch.py  lock, sign-out and sleep turn the mic off
tests_kairu/voice/  the recorded test sounds (Windows' own voices; make.ps1 makes them)
tools/sprint_day2_gate.py   the gate test
```
