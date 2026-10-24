"""M4 — The full loop: talk, wait, hear the answer. Every turn is measured.

  listen (push-to-talk, on this PC) -> dialogue (sums, lookups, lessons, approved
  search and local model) -> speak (on this PC)

Press Enter to talk, or type a question instead. Esc stops the answer while
it is being spoken. Say or type "quit" to end. Each turn adds one line to
logs/turns.jsonl. Only the last topic is kept between turns, in memory, for
"tell me more", "why?" and lessons (T3); nothing is kept between sessions.

Run:  python -m spike.main
      python -m spike.main --backend windows --model gemma3:4b --rate
"""

import argparse
import time
from datetime import datetime

from spike import dialogue, listen, research, settings, speak, turnlog

QUIT_WORDS = {"quit", "exit"}
SAY_NOT_HEARD = "I didn't catch that. Please try again."
CUE = "Let me check."  # said while researching, so the wait does not feel like it did not hear you
RATINGS = {"r": "right", "w": "wrong", "o": "out of date"}


def is_quit(text: str) -> bool:
    return text.lower().strip(" .!?,") in QUIT_WORDS


def seconds(value: float | None) -> float | None:
    return None if value is None else round(value, 3)


def take_turn(args, cue, session: dialogue.Session) -> bool:
    """Run one turn. Returns False when you ask to quit."""
    line = input('\n[Enter] talk  |  or type a question  |  "quit" to end: ').strip()
    turn = {"timestamp": datetime.now().astimezone().isoformat(timespec="seconds"), "tts_backend": args.backend}

    if line:
        if is_quit(line):
            return False
        question, stopped = line, time.perf_counter()
        turn["input"] = "typed"
    else:
        audio = listen.record_until_enter()
        stopped = time.perf_counter()  # every timing below counts from the moment you stop speaking
        print("  ... transcribing")
        question = listen.transcribe(audio, args.stt_model)
        del audio  # the recording is gone from here on
        turn.update(input="voice", stt_model=args.stt_model, stt_seconds=seconds(time.perf_counter() - stopped))
        print(f"  you said: {question or '(nothing heard)'}")
        if is_quit(question):
            return False
    turn["transcript"] = question

    if question:
        reply = dialogue.respond(question, session, on_wait=lambda: (print("  ... working"), speak.play_nowait(*cue)))
    else:
        reply = research.Answer(spoken_text=SAY_NOT_HEARD, model=args.model, error="nothing_heard")

    print(f"\n  answer: {reply.spoken_text}")
    for url in reply.sources:
        print(f"  source: {url}")
    print("  ... speaking (Esc stops it)")
    speech = speak.speak(reply.spoken_text, args.backend)
    if speech.interrupted:
        print("  (stopped)")

    waited = reply.approval_seconds  # your y/n time is not the spike's latency
    first_audio = None if speech.first_audio_at is None else speech.first_audio_at - stopped - waited
    turn.update(
        kind=reply.kind,
        search_query_sent=reply.query_sent,
        model=reply.model,
        search_seconds=seconds(reply.search_seconds),
        model_seconds=seconds(reply.model_seconds),
        pages_used=reply.pages_used,
        time_to_first_audio=seconds(first_audio),
        total_seconds=seconds(speech.finished_at - stopped - waited),
        error=reply.error,
        approval_wait_seconds=seconds(waited),
        interrupted=speech.interrupted,
        esc_to_silence_seconds=seconds(speech.esc_to_silence),
    )
    if args.rate and (reply.query_sent or reply.kind in ("computed", "more", "why", "simpler")):
        verdict = input("  Rate it: [r]ight, [w]rong, [o]ut of date, Enter to skip: ").strip().lower()
        turn["rating"] = RATINGS.get(verdict[:1])
    turnlog.write(turn)
    print(f"  logged: first audio {turn['time_to_first_audio']} s, total {turn['total_seconds']} s")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Talk to the voice spike.")
    parser.add_argument("--backend", choices=speak.BACKENDS, default=settings.TTS_BACKEND)
    parser.add_argument("--stt-model", default=settings.STT_MODEL)
    parser.add_argument("--model", default=settings.LLM_MODEL, help="an Ollama model you have pulled")
    parser.add_argument("--no-confirm", action="store_true", help="do not ask before each search")
    parser.add_argument("--rate", action="store_true", help="after each answer, ask whether it was right")
    args = parser.parse_args()

    print("kairu-spike-voice - a prototype, not Kairu.")
    print("Loading speech, the voice and the local model (once per session) ...")
    listen.load(args.stt_model)
    speak.prepare(args.backend)
    cue = speak.render(CUE, args.backend)
    problem = research.warm_up(args.model)
    if problem:
        print("  warning:", problem)
    print(f"Ready. Listening with {args.stt_model}, thinking with {args.model}, speaking with {args.backend}.")

    session = dialogue.Session(model=args.model, confirm=not args.no_confirm)
    while take_turn(args, cue, session):
        pass
    print("Bye. Turns are in", turnlog.TURNS_FILE)


if __name__ == "__main__":
    main()
