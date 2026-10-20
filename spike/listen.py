"""M2 — Listen. Push-to-talk speech-to-text, entirely on this PC.

Press Enter to start talking and Enter again to stop. The recording is
16 kHz mono, held in memory only, transcribed by faster-whisper on the CPU,
then dropped. Audio is never written to disk, never logged, never sent.

Run:  python -m spike.listen             (uses the model in settings.py, base.en)
      python -m spike.listen --model small.en
"""

import argparse
import time

import numpy as np
import sounddevice as sd

from spike import devices, downloads, settings

_model = None
_model_name = None


def record_until_enter() -> np.ndarray:
    """Record from the default microphone until you press Enter. Returns float32 samples."""
    chunks: list[np.ndarray] = []

    def keep(indata, frames, time_info, status):  # called by sounddevice for each block of audio
        chunks.append(indata[:, 0].copy())

    microphone = devices.input_settings()
    with sd.InputStream(samplerate=settings.SAMPLE_RATE, channels=1, dtype="float32", callback=keep, **microphone):
        input("  * listening - press Enter when you finish speaking ")
    return np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.float32)


def load(model_name: str = settings.STT_MODEL):
    """Load the Whisper model from models/ (downloading it once, after asking)."""
    global _model, _model_name
    if _model is None or _model_name != model_name:
        from faster_whisper import WhisperModel

        folder = downloads.ensure_whisper_model(model_name)
        # Loading from a local folder means faster-whisper never contacts the internet.
        _model = WhisperModel(str(folder), device="cpu", compute_type="int8")
        _model_name = model_name
    return _model


def transcribe(audio: np.ndarray, model_name: str = settings.STT_MODEL) -> str:
    """Turn 16 kHz mono float32 audio into text. Returns "" for silence or very short audio."""
    if len(audio) < settings.SAMPLE_RATE * 0.3:  # under 0.3 s: nothing worth transcribing
        return ""
    segments, _info = load(model_name).transcribe(
        audio,
        language="en",
        beam_size=settings.STT_BEAM_SIZE,
        vad_filter=True,  # skip the silence before and after you speak
        condition_on_previous_text=False,
        without_timestamps=True,
    )
    return " ".join(segment.text.strip() for segment in segments).strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Push-to-talk speech-to-text test.")
    parser.add_argument("--model", default=settings.STT_MODEL, help="base.en (default), small.en, tiny.en ...")
    args = parser.parse_args()

    print(f"Loading Whisper {args.model} on the CPU ...")
    loaded = time.perf_counter()
    load(args.model)
    print(f"  loaded in {time.perf_counter() - loaded:.2f} s")
    print("Microphone:", devices.name(devices.input_settings(), "input"))

    right = tried = 0
    while True:
        if input("\nPress Enter to talk (q then Enter to finish): ").strip().lower() == "q":
            break
        audio = record_until_enter()
        stopped = time.perf_counter()
        text = transcribe(audio, args.model)
        ready = time.perf_counter() - stopped
        seconds = len(audio) / settings.SAMPLE_RATE
        del audio  # the recording is gone from here on
        print(f"  you said:  {text or '(nothing heard)'}")
        print(f"  {seconds:.1f} s of speech; stop -> transcript ready: {ready:.2f} s")
        verdict = input("  Was that right? [y/n, Enter to skip] ").strip().lower()
        if verdict in ("y", "n"):
            tried += 1
            right += verdict == "y"

    if tried:
        print(f"\n{right} of {tried} phrases came out right with {args.model}.")
        if right / tried < 0.8:
            print("Below 8 of 10: try  python -m spike.listen --model small.en  and compare.")


if __name__ == "__main__":
    main()
