"""M5 — Turn logs/turns.jsonl into the measured half of the report.

Writes REPORT-data.md: median and worst time for each stage and the whole
turn, how often the proposed targets were met, your answer ratings, and every
distinct kind of data the spike sent off the PC.

The finished REPORT.md (your accuracy notes, your voice choice, answers to the
three spike questions, suggestions for D22a, ADR-002 and D3) is written in the
M5 session from this file plus your notes.

Run:  python -m spike.report
"""

from collections import Counter
from statistics import median
from urllib.parse import urlparse

from spike import settings, turnlog

OUT_FILE = settings.ROOT / "REPORT-data.md"

# (log field, what it measures, proposed target in seconds or None)
STAGES = (
    ("stt_seconds", "Stop speaking -> transcript ready", 1.5),
    ("search_seconds", "Web search + reading 2 pages", None),
    ("model_seconds", "Local model writes the answer", None),
    ("tts_seconds", "Voice starts the first sentence", None),
    ("time_to_first_audio", "Stop speaking -> first audio of the answer", 12.0),
    ("total_seconds", "Whole turn, until speech ends", None),
    ("esc_to_silence_seconds", "Esc noticed -> silence", 0.5),
)


def with_tts_seconds(turn: dict) -> dict:
    """Time the voice took to start = first audio minus every stage before it."""
    if turn.get("time_to_first_audio") is None:
        return turn
    before = sum(turn.get(name) or 0 for name in ("stt_seconds", "search_seconds", "model_seconds"))
    return {**turn, "tts_seconds": round(turn["time_to_first_audio"] - before, 3)}


def stage_rows(turns: list[dict]) -> list[str]:
    rows = ["| Stage | Turns | Median (s) | Worst (s) | Proposed target | Met |", "|---|---|---|---|---|---|"]
    for name, label, target in STAGES:
        values = [t[name] for t in turns if t.get(name) is not None]
        if not values:
            rows.append(f"| {label} | 0 | - | - | {target or '-'} | - |")
            continue
        met = f"{sum(v <= target for v in values)} of {len(values)}" if target else "-"
        rows.append(
            f"| {label} | {len(values)} | {median(values):.2f} | {max(values):.2f} | "
            f"{f'under {target} s' if target else '-'} | {met} |"
        )
    return rows


def slowest_stage(turns: list[dict]) -> str:
    medians = {}
    for name, label, _ in STAGES[:4]:
        values = [t[name] for t in turns if t.get(name) is not None]
        if values:
            medians[label] = median(values)
    if not medians:
        return "No timed turns yet."
    label = max(medians, key=medians.get)
    return f"Slowest stage by median: **{label}** ({medians[label]:.2f} s)."


def egress_rows(turns: list[dict]) -> list[str]:
    queries = [t["search_query_sent"] for t in turns if t.get("search_query_sent")]
    pages = [url for t in turns for url in (t.get("pages_used") or [])]
    domains = sorted({urlparse(url).hostname or url for url in pages})
    return [
        "| What left the PC | Where to | Times | Detail |",
        "|---|---|---|---|",
        f"| The search query (your question tidied, plus the year for current questions) | html.duckduckgo.com | {len(queries)} | after your y/n unless --no-confirm |",
        f"| A normal page request (no question in it) | {len(domains)} websites | {len(pages)} | {', '.join(domains) or '-'} |",
        "| Audio | nowhere | 0 | transcribed on the PC from memory, never saved |",
        "| The answer and page text given to the model | nowhere | 0 | Ollama on 127.0.0.1 only; cloud models are refused |",
    ]


def build(turns: list[dict]) -> str:
    turns = [with_tts_seconds(t) for t in turns]
    voice = [t for t in turns if t.get("input") == "voice"]
    ratings = Counter(t.get("rating") for t in turns if t.get("rating"))
    errors = Counter(t.get("error") for t in turns if t.get("error"))
    kinds = Counter(t.get("kind") for t in turns if t.get("kind"))
    interrupted = sum(bool(t.get("interrupted")) for t in turns)

    lines = [
        "# Voice spike - measured data",
        "",
        f"Generated from {len(turns)} turns in logs/turns.jsonl ({len(voice)} spoken, {len(turns) - len(voice)} typed).",
        "Measured on this PC; your y/n wait before each search is left out of every timing.",
        "",
        "## Time per stage",
        "",
        *stage_rows(turns),
        "",
        slowest_stage(turns),
        "",
        "Quick-question target (under 4 s to first audio): "
        + _share(turns, "time_to_first_audio", 4.0)
        + ". Which turns were quick is in your notes.",
        "",
        "## Answers",
        "",
        "Your ratings: " + (", ".join(f"{name} {count}" for name, count in ratings.items()) or "none recorded (use --rate)"),
        "",
        "Errors: " + (", ".join(f"{name} {count}" for name, count in errors.items()) or "none"),
        "",
        "Kinds of turn: " + (", ".join(f"{name} {count}" for name, count in kinds.items()) or "not recorded")
        + ". Sums, \"tell me more\", \"why?\" and \"say it more simply\" send nothing off the PC.",
        "",
        f"Stopped with Esc: {interrupted} turns.",
        "",
        "## What left the PC",
        "",
        *egress_rows(turns),
        "",
        "This comes from what the spike's own code recorded sending; it is not a network capture. "
        "One-time downloads (packages, the Whisper model, the Piper voice, the Ollama models) are not turns and are not listed, "
        "and neither is the Ollama app's own update check with ollama.com, which carries no question.",
        "",
        "## Models used",
        "",
        "- Speech to text: " + (", ".join(sorted({t['stt_model'] for t in voice if t.get('stt_model')})) or "-"),
        "- Answer model: " + (", ".join(sorted({t['model'] for t in turns if t.get('model')})) or "-"),
        "- Voice: " + (", ".join(sorted({t['tts_backend'] for t in turns if t.get('tts_backend')})) or "-"),
        "",
    ]
    return "\n".join(lines)


def _share(turns: list[dict], name: str, limit: float) -> str:
    values = [t[name] for t in turns if t.get(name) is not None]
    return f"{sum(v <= limit for v in values)} of {len(values)} turns" if values else "no turns yet"


def main() -> None:
    turns = turnlog.read()
    OUT_FILE.write_text(build(turns), encoding="utf-8")
    print(f"Wrote {OUT_FILE.name} from {len(turns)} turns.")
    if len(turns) < 20:
        print(f"The spike asks for 20 or more real turns; {20 - len(turns)} to go.")


if __name__ == "__main__":
    main()
