"""M1: both voices can synthesize to a temporary WAV file, without playing it."""

import pytest

from spike import downloads, speak


@pytest.mark.parametrize("backend", speak.BACKENDS)
def test_synthesizes_to_a_temporary_wav(backend, tmp_path):
    if backend == "piper" and not downloads.piper_voice_path().exists():
        pytest.skip("Piper voice not downloaded (python -m spike.downloads)")
    wav = tmp_path / "hello.wav"

    speak.synthesize_to_wav("Hello there. This is a test.", wav, backend)
    samples, rate = speak.read_wav(wav)

    assert rate == 22050
    assert len(samples) / rate > 1.0  # more than a second of speech
    assert abs(samples).max() > 1000  # not silence
    wav.unlink()
    assert not wav.exists()


def test_splits_text_into_sentences():
    assert speak.split_sentences("One. Two? Three!  ") == ["One.", "Two?", "Three!"]
