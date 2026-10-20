"""M4: the turn log holds timings and what was sent, never audio. M5: the report reads it."""

import json

import numpy as np
import pytest

from spike import report, turnlog

TURN = {
    "timestamp": "2026-10-21T20:00:00+05:30",
    "input": "voice",
    "stt_model": "base.en",
    "stt_seconds": 0.8,
    "transcript": "who won the match",
    "search_query_sent": "who won the match",
    "model": "llama3.2:3b",
    "search_seconds": 2.5,
    "model_seconds": 6.0,
    "pages_used": ["https://news.example/match"],
    "tts_backend": "piper",
    "time_to_first_audio": 9.7,
    "total_seconds": 16.0,
    "error": None,
}


def test_writes_one_json_line_with_every_field(tmp_path):
    path = tmp_path / "turns.jsonl"
    turnlog.write(TURN, path)
    turnlog.write(TURN, path)

    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert set(json.loads(lines[0])) == set(turnlog.FIELDS)


@pytest.mark.parametrize("audio", [b"\x00\x01", np.zeros(16000, dtype=np.float32)])
def test_refuses_audio(tmp_path, audio):
    with pytest.raises(ValueError, match="audio"):
        turnlog.write({**TURN, "transcript": audio}, tmp_path / "turns.jsonl")


def test_refuses_unknown_fields(tmp_path):
    with pytest.raises(ValueError, match="unknown"):
        turnlog.write({**TURN, "recording": "x"}, tmp_path / "turns.jsonl")


def test_report_lists_what_left_the_pc_and_the_slowest_stage():
    text = report.build([TURN, {**TURN, "model_seconds": 8.0, "time_to_first_audio": 11.7}])

    assert "html.duckduckgo.com | 2 |" in text
    assert "news.example" in text
    assert "Slowest stage by median: **Local model writes the answer** (7.00 s)" in text
    assert "Stop speaking -> transcript ready | 2 | 0.80 | 0.80 | under 1.5 s | 2 of 2 |" in text
