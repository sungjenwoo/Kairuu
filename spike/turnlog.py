"""The turn log: one JSON line per turn in logs/turns.jsonl.

It records timings and exactly what was sent off the PC. It never holds
audio: write() refuses raw bytes and arrays, so a recording cannot slip in.
"""

import json
from pathlib import Path

from spike import settings

TURNS_FILE = settings.LOGS_DIR / "turns.jsonl"

# The fields the build plan asks for, then the extras this spike adds.
FIELDS = (
    "timestamp", "stt_model", "stt_seconds", "transcript", "search_query_sent", "model",
    "search_seconds", "model_seconds", "pages_used", "tts_backend", "time_to_first_audio",
    "total_seconds", "error",
    # extras
    "input",                  # "voice" or "typed"
    "approval_wait_seconds",  # time spent on your y/n before searching; left out of the timings
    "interrupted",            # you pressed Esc while it was speaking
    "esc_to_silence_seconds", # from noticing Esc to the sound stopping
    "rating",                 # your verdict with --rate: right, wrong or out of date
    "kind",                   # T3: research, lookup, computed, more, why, teach, simpler or teach_done
)


def write(turn: dict, path: Path = TURNS_FILE) -> None:
    for name, value in turn.items():
        if name not in FIELDS:
            raise ValueError(f"unknown log field {name!r}")
        if isinstance(value, (bytes, bytearray)) or hasattr(value, "dtype"):
            raise ValueError(f"log field {name!r} looks like audio; audio is never logged")
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {name: turn.get(name) for name in FIELDS}
    with open(path, "a", encoding="utf-8") as log:
        log.write(json.dumps(record, ensure_ascii=False) + "\n")


def read(path: Path = TURNS_FILE) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as log:
        return [json.loads(line) for line in log if line.strip()]
