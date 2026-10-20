# kairu-spike-voice

**This is a prototype, not Kairu. Nothing here is approved for Kairu Stage 1.**
Its code is never copied into Kairuu. If Kairu builds voice later, it is rebuilt inside the Guardian and D5 rules, using what this spike teaches.

You hold a key and speak. It transcribes on this PC, searches the web for free, has a local model write a short answer, and speaks it. Every turn logs its timings and exactly what left the PC.

It does **not** act on anything, touch files outside this folder, remember anything between turns or sessions, run in the background, or authorize anything.

## The three questions this spike answers

1. Does a voice round-trip on this PC feel fast enough to use every day?
2. Which speech-to-text and text-to-speech tools actually work well on Windows 11 Home?
3. Can it all run free on this PC, and what leaves the PC on each turn?

The answers go in `REPORT.md` after M5, from 20 or more real turns.

## What leaves the PC (D5)

| Data | Leaves? | Where to |
|---|---|---|
| Your voice | Never | Transcribed in memory by faster-whisper, then dropped |
| Your question, as a search query | Yes, after you press `y` | html.duckduckgo.com |
| A request for the top 2 result pages | Yes | Those websites see a normal page request from your PC, with no question in it |
| Page text, the answer | Never | Ollama on 127.0.0.1 only; cloud models and remote hosts are refused in code |

## Ollama and the models (done 21 Oct 2026)

Ollama 0.40.6 is installed per-user from the official release (checksum and signature verified), and both answer models are pulled:

- `llama3.2:3b` (2.0 GB): the default in `spike/settings.py`
- `gemma3:4b` (3.4 GB): use it with `--model gemma3:4b`

Ollama must be running (its tray icon) before M3 or M4. The spike never pulls a model itself. The Whisper `base.en` model (141 MB) and the Piper voice `en_US-lessac-medium` (61 MB) are in `models/`.

## Run it

Open PowerShell (or the VS Code terminal) in this folder and activate the venv first:

```
.venv\Scripts\Activate.ps1
```

| Milestone | Command | What you should see |
|---|---|---|
| M0 Check | `python -m spike.check` | Python 3.13.x in the venv, your mic and speakers, 7.7 GB RAM, Ollama status, both speech models present |
| M1 Speak | `python -m spike.speak "Hello there" --backend piper` (or `windows`) | It speaks; prints time to first audio and total time. Esc stops it |
| M2 Listen | `python -m spike.listen` (or `--model small.en`) | Enter, speak, Enter. Prints the transcript and stop-to-transcript time, asks if it was right, totals your score at `q` |
| M3 Research | `python -m spike.research "your question"` | Shows the exact query and asks y/n; prints answer, search time, model time, sources |
| M4 Full loop | `python -m spike.main --rate` | Enter to talk (or type), y/n to search, "Let me check", then the answer aloud. Esc stops it. Say or type `quit` to end |
| M5 Report | `python -m spike.report` | Writes `REPORT-data.md`: median and worst time per stage, targets met, what left the PC |
| Tests | `python -m pytest -q` | 30 passed (no test uses the network or Ollama) |

`--rate` asks after each answer whether it was right, wrong or out of date, and stores that in the log for the report. `--no-confirm` skips the y/n before each search; your y/n time is never counted in the timings either way.

Settings (models, voice, beam size, page length) are in `spike/settings.py`, or set as environment variables, for example `$env:SPIKE_STT_MODEL = "small.en"`.

## Measured while building (21 Oct 2026)

These come from tests run while building, not from your real turns:

| Measure | Result | Proposed target |
|---|---|---|
| Stop speaking to transcript ready, base.en, 3 to 5 s phrases | 0.9 to 1.2 s | under 1.5 s |
| Piper: text to first audio | 0.17 s | |
| Windows voice: text to first audio | 0.18 s | |
| Esc to silence (simulated key press) | 0.12 s | about 0.5 s |
| Search plus reading 2 pages | median 2.8 s (2.1 to 3.9 s) | |
| Local model, llama3.2:3b (5 questions, warm) | median 30.9 s, worst 42.7 s | |
| Local model, gemma3:4b (same evidence) | median 43.8 s, worst 66.4 s | |
| Loading a model the first time in a session | 14.3 s (llama3.2:3b) | |
| Transcript accuracy on your voice | not measured yet: needs you | 8 of 10 |

So time to first audio is about 35 s with llama3.2:3b, against the 12 s research target. The model is the slowest stage, and **reading** the evidence is 70 to 76 % of its time: it reads about 50 to 60 tokens a second and writes about 5 to 6. A prompt with 2 pages is about 2,000 tokens, about 34 s just to read. When no page could be read (snippets only) it was 550 to 830 tokens and 14 to 22 s with llama3.2:3b. Ollama runs on the CPU only ("100% CPU"); the Iris Xe graphics are not used.

One early warning: base.en heard the synthetic voice's "Hyderabad" as "height or a bod". Place names may need `small.en`.

## Where this differs from the build plan, and why

- **Python 3.13, not 3.12.** The plan said to use 3.13 if it was already installed, and it was.
- **The Windows voice runs through comtypes, not pyttsx3.** On this PC, pyttsx3 2.99's `save_to_file` wrote empty WAV files. `speak.py` calls the same Windows voice (SAPI) directly through comtypes, which is what pyttsx3 uses underneath, and keeps the audio in memory.
- **One audio output stays open for the session.** Opening a stream took 0.45 to 0.8 s on this PC, so opening one per sentence made first audio take about 1 s and left gaps between sentences.
- **Microphone fallback.** In some contexts Windows' classic audio API (MME) lists no devices; then the spike uses the WASAPI default device (`spike/devices.py`).
- **A short "Let me check." is spoken while researching.** The plan's 12-second research target is "acceptable only if it says it is checking". It is not counted as first audio.
- **The log has a few extra fields:** `input`, `approval_wait_seconds`, `interrupted`, `esc_to_silence_seconds`, `rating`. Audio is refused by the log writer.
- **An empty search is retried once.** DuckDuckGo sometimes throttles a request, and ddgs reports that as "no results".
- **Numbers stay as digits.** The plan asked the model to write numbers "to be read aloud". llama3.2:3b then turned 8,848.86 into "eight thousand eight hundred eighty-eight point eighty-six", a wrong answer. Piper reads digits correctly (Whisper heard "8,848.86" back exactly), so the prompt now says to copy numbers as digits, and to start with the answer itself (gemma3:4b had opened with "Okay, here's an answer…").
- **Fetching the 2 pages is listed as data leaving the PC.** The plan's diagram counts only the query; the page requests carry no question, but they do reveal your IP address to those sites.

## Layout

```
spike/
  check.py      M0  report on this PC (reads only)
  speak.py      M1  Piper and Windows voices, one open audio output, Esc to stop
  listen.py     M2  push-to-talk recording in memory, faster-whisper on the CPU
  research.py   M3  ddgs search, page text, local model through Ollama, D5 checks
  main.py       M4  the loop, one JSON line per turn
  report.py     M5  measured data for the report
  turnlog.py        the turn log (refuses audio)
  consent.py        every y/n before a download or a search
  downloads.py      every download the spike can make, each asking first
  devices.py        microphone and speaker choice
  keys.py           Esc detection
  settings.py       every setting
tests/          30 tests; no network, no Ollama
models/         Whisper and Piper files (not in Git)
logs/           turns.jsonl (not in Git)
```
