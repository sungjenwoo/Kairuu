"""Split text into sentences without breaking "J.K. Rowling" or "Dr. Rao" in two."""

import re

# A piece ending like this is an initial or a short title, not the end of a sentence.
_ABBREVIATION = re.compile(r"(?:\b[A-Z]|\b(?:Mr|Mrs|Ms|Dr|Prof|St|Mt|Jr|Sr|Lt|Col|Gen|vs|No))\.$")


def split(text: str) -> list[str]:
    sentences = []
    for piece in re.split(r"(?<=[.!?])\s+", text.strip()):
        if sentences and _ABBREVIATION.search(sentences[-1]):
            sentences[-1] += " " + piece
        elif piece:
            sentences.append(piece)
    return sentences
