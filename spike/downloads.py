"""Every download the spike can make, in one place. Each one asks first.

Two things are ever downloaded, once each, into models/:
  - a Piper voice for speak.py      (from huggingface.co/rhasspy/piper-voices)
  - a Whisper model for listen.py   (from huggingface.co/Systran)
After that, speaking and listening load from models/ and use no network.
The local answer model is pulled by you with Ollama (see README), never by this code.

Run  python -m spike.downloads  to fetch both now (it asks before each).
"""

import os
import urllib.request
from pathlib import Path

from spike import consent, settings

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

PIPER_VOICES_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0"
WHISPER_SIZES = {"tiny.en": "75 MB", "base.en": "145 MB", "small.en": "485 MB", "medium.en": "1.5 GB"}


class DownloadDeclined(Exception):
    """You said no to a download, so the feature that needs it cannot run."""


def piper_voice_path(name: str = settings.PIPER_VOICE) -> Path:
    return settings.MODELS_DIR / "piper" / f"{name}.onnx"


def ensure_piper_voice(name: str = settings.PIPER_VOICE) -> Path:
    """Return the path to the Piper voice, downloading it first if you agree."""
    onnx = piper_voice_path(name)
    config = onnx.with_name(onnx.name + ".json")
    if onnx.exists() and config.exists():
        return onnx

    # "en_US-lessac-medium" lives at en/en_US/lessac/medium/ in the voices repository.
    lang_code, voice, quality = name.split("-")
    url = f"{PIPER_VOICES_URL}/{lang_code.split('_')[0]}/{lang_code}/{voice}/{quality}/{name}.onnx"
    if not consent.confirm(f"Download Piper voice {name} (about 60 MB) from huggingface.co into models/piper/?"):
        raise DownloadDeclined(f"Piper voice {name} is not downloaded")
    _fetch(url, onnx)
    _fetch(url + ".json", config)
    return onnx


def whisper_model_dir(name: str = settings.STT_MODEL) -> Path:
    return settings.MODELS_DIR / "whisper" / name


def ensure_whisper_model(name: str = settings.STT_MODEL) -> Path:
    """Return the folder holding the Whisper model, downloading it first if you agree."""
    folder = whisper_model_dir(name)
    if (folder / "model.bin").exists() and (folder / "tokenizer.json").exists():
        return folder

    size = WHISPER_SIZES.get(name, "a few hundred MB")
    if not consent.confirm(f"Download Whisper model {name} (about {size}) from huggingface.co into models/whisper/?"):
        raise DownloadDeclined(f"Whisper model {name} is not downloaded")
    from faster_whisper import download_model

    print(f"Downloading Whisper {name} ...")
    download_model(name, output_dir=str(folder))
    return folder


def _fetch(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    partial = dest.with_name(dest.name + ".part")
    print(f"Downloading {url}")
    urllib.request.urlretrieve(url, partial)
    partial.replace(dest)


if __name__ == "__main__":
    for ensure in (ensure_piper_voice, ensure_whisper_model):
        try:
            print("Ready:", ensure())
        except DownloadDeclined as declined:
            print("Skipped:", declined)
