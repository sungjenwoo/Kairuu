"""Ask before anything leaves the PC or is downloaded.

Every download and every web search goes through confirm(), so there is one
place to check that nothing happens without a yes. Just pressing Enter means no.
"""


def confirm(question: str) -> bool:
    while True:
        reply = input(f"{question} [y/N] ").strip().lower()
        if reply in ("y", "yes"):
            return True
        if reply in ("", "n", "no"):
            return False
