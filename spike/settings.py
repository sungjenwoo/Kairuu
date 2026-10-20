"""Every setting the spike has, in one place.

Change a value here, or set the environment variable named next to it
(for example in PowerShell:  $env:SPIKE_STT_MODEL = "small.en").
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "models"
LOGS_DIR = ROOT / "logs"

# M1 speak
TTS_BACKEND = os.environ.get("SPIKE_TTS_BACKEND", "piper")  # "piper" or "windows"
PIPER_VOICE = os.environ.get("SPIKE_PIPER_VOICE", "en_US-lessac-medium")

# M2 listen
STT_MODEL = os.environ.get("SPIKE_STT_MODEL", "base.en")  # try "small.en" if fewer than 8 of 10 phrases are right
STT_BEAM_SIZE = int(os.environ.get("SPIKE_STT_BEAM_SIZE", "5"))  # 1 is faster, 5 is a little more accurate
SAMPLE_RATE = 16_000  # Whisper expects 16 kHz mono

# M3 research
OLLAMA_HOST = "http://127.0.0.1:11434"  # this PC only; research.py refuses anything else (D5)
LLM_MODEL = os.environ.get("SPIKE_LLM_MODEL", "llama3.2:3b")
SEARCH_RESULTS = 5
PAGES_TO_READ = 2
PAGE_CHARS = int(os.environ.get("SPIKE_PAGE_CHARS", "3000"))  # fewer characters = faster model, less evidence
