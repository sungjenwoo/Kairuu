"""M2: transcription runs locally on audio held in memory."""

import numpy as np
import pytest

from spike import downloads, listen, settings, speak

needs_models = pytest.mark.skipif(
    not (downloads.whisper_model_dir() / "model.bin").exists() or not downloads.piper_voice_path().exists(),
    reason="Whisper or Piper model not downloaded (python -m spike.downloads)",
)


def test_very_short_audio_is_not_transcribed():
    assert listen.transcribe(np.zeros(1000, dtype=np.float32)) == ""


@needs_models
def test_silence_gives_no_words():
    silence = np.zeros(settings.SAMPLE_RATE * 2, dtype=np.float32)
    assert listen.transcribe(silence) == ""


@needs_models
def test_round_trip_speech_to_text():
    """Piper says a sentence; Whisper should hear the same words. All in memory."""
    samples, rate = speak.render("The quick brown fox jumps over the lazy dog.", "piper")
    audio = samples.astype(np.float32) / 32768
    at_16k = np.interp(
        np.arange(0, len(audio) * settings.SAMPLE_RATE / rate) * rate / settings.SAMPLE_RATE,
        np.arange(len(audio)),
        audio,
    ).astype(np.float32)

    text = listen.transcribe(at_16k).lower()

    assert "quick brown fox" in text
    assert "lazy dog" in text
