"""Pick the microphone and speakers.

Normally these are Windows' defaults. On some setups the classic Windows audio
API (MME) lists no devices, so PortAudio has no default; then the spike uses
the WASAPI default device and lets Windows convert the sample rate.
"""

import sounddevice as sd


def _wasapi(kind: str) -> dict:
    for api in sd.query_hostapis():
        if api["name"] == "Windows WASAPI" and api[f"default_{kind}_device"] >= 0:
            return {"device": api[f"default_{kind}_device"], "extra_settings": sd.WasapiSettings(auto_convert=True)}
    raise RuntimeError(f"No default {kind} device found. Check Windows Sound settings.")


def input_settings() -> dict:
    """Keyword arguments for sd.InputStream that select the microphone."""
    return {} if sd.default.device[0] >= 0 else _wasapi("input")


def output_settings() -> dict:
    """Keyword arguments for sd.play that select the speakers."""
    return {} if sd.default.device[1] >= 0 else _wasapi("output")


def name(settings: dict, kind: str) -> str:
    index = settings.get("device", sd.default.device[0 if kind == "input" else 1])
    return sd.query_devices(index)["name"]
