"""data/memory.db: the lines you told Kairu to remember, on this PC only (MEMORY.md).

    facts     one line each, exactly as you said it; the same line is never kept twice
    outcome   what a memory action did, for the question that asked for it to read once

Nothing here is ever sent anywhere: no cloud AI, no search, no phone sync, and Guardian's audit log keeps only hashes.
A line that holds a secret (a password, an OTP, a card number) is never kept: the action reads it with the privacy
filter first. Matching is by words, with rules only: the same question always finds the same lines.
"""

import json
import re
import sqlite3
import time
from contextlib import closing
from pathlib import Path

DB_NAME = "memory.db"
MOST_FACTS = 500
LONGEST_FACT = 300
OUTCOME_MINUTES = 10
WORD = re.compile(r"[a-z0-9]+")
COMMON = {"my", "your", "our", "the", "a", "an", "is", "are", "was", "were", "am", "be", "what", "who", "when", "where", "which",
          "how", "do", "does", "did", "you", "remember", "know", "about", "me", "i", "of", "that", "this", "it", "to", "in",
          "on", "at", "and", "or", "for", "have", "has", "tell", "told", "say", "said", "please", "kairu", "s"}
SOFT = {"name", "names", "called", "date", "day", "number", "time"}  # "my sister's name" finds "my sister is Anu"

SCHEMA = """
CREATE TABLE IF NOT EXISTS facts (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    at     REAL NOT NULL,
    text   TEXT NOT NULL UNIQUE COLLATE NOCASE,
    source TEXT NOT NULL            -- pc, or a paired device's id
);
CREATE TABLE IF NOT EXISTS outcome (
    job  TEXT PRIMARY KEY,
    at   REAL NOT NULL,
    body TEXT NOT NULL
);
"""


def words(text: str) -> set[str]:
    """The words of a line that say what it is about: lower case, no "'s", no plural s, no common words."""
    found = WORD.findall(text.lower().replace("’", "'").replace("'s", " "))
    return {word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word
            for word in found if word not in COMMON}


def tidy(text: str) -> str:
    return " ".join(text.split()).strip(" .!,;:\"'`")


def exists(data_dir) -> bool:
    return (Path(data_dir) / DB_NAME).exists()


class MemoryStore:
    def __init__(self, data_dir):
        self.path = Path(data_dir) / DB_NAME
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.executescript(SCHEMA)

    def connect(self):
        return sqlite3.connect(self.path, timeout=10)

    # --- the lines ---------------------------------------------------------------------------------

    def add(self, text: str, source: str) -> str:
        """Keep a line: "saved", "known" (you told me this already) or "full"."""
        with closing(self.connect()) as db, db:
            if db.execute("SELECT 1 FROM facts WHERE text = ?", (text,)).fetchone():
                return "known"
            if db.execute("SELECT COUNT(*) FROM facts").fetchone()[0] >= MOST_FACTS:
                return "full"
            db.execute("INSERT INTO facts (at, text, source) VALUES (?, ?, ?)", (time.time(), text, source))
        return "saved"

    def all(self, most: int = MOST_FACTS) -> list[dict]:
        """The newest lines first."""
        with closing(self.connect()) as db:
            rows = db.execute("SELECT id, at, text FROM facts ORDER BY id DESC LIMIT ?", (most,)).fetchall()
        return [{"id": row[0], "at": row[1], "text": row[2]} for row in rows]

    def find(self, about: str) -> list[dict]:
        """The lines about these words, newest first: every telling word must be in the line."""
        wanted = words(about)
        needed = (wanted - SOFT) or wanted
        if not needed:
            return []
        return [fact for fact in self.all() if needed <= words(fact["text"])]

    def remove(self, ids: list[int]) -> int:
        with closing(self.connect()) as db, db:
            return sum(db.execute("DELETE FROM facts WHERE id = ?", (number,)).rowcount for number in ids)

    def clear(self) -> int:
        with closing(self.connect()) as db, db:
            return db.execute("DELETE FROM facts").rowcount

    # --- what an action did ---------------------------------------------------------------------------

    def put(self, job: str, body: dict) -> None:
        with closing(self.connect()) as db, db:
            db.execute("DELETE FROM outcome WHERE at < ?", (time.time() - OUTCOME_MINUTES * 60,))
            db.execute("INSERT OR REPLACE INTO outcome (job, at, body) VALUES (?, ?, ?)", (job, time.time(), json.dumps(body)))

    def take(self, job: str) -> dict | None:
        with closing(self.connect()) as db, db:
            row = db.execute("SELECT body FROM outcome WHERE job = ?", (job,)).fetchone()
            db.execute("DELETE FROM outcome WHERE job = ?", (job,))
        return json.loads(row[0]) if row else None
