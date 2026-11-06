"""The fence around your work folder (tasks.work_folder in config.yaml; BAR.md, "The work folder").

Guardian hands the folder to a file skill as a supplied argument, like data_dir, so a request can never set or change
it. A path is taken apart only after resolving its real location: anything outside the folder is refused, including
"..", symlinks and junctions that lead out, and other drives. A name with ":" is refused on every system: on Windows it
is a drive or a hidden stream, and Linux would take it as a plain name. So names are relative to the folder: a whole
Windows path is refused, even one inside it. files.read and files.summarize use this same fence when their code is added.
The word for a refusal is OutsideFolder; its text names the path you gave, never anything else.
"""

import os
import re
from pathlib import Path

RESERVED = re.compile(r"(?:con|prn|aux|nul|com\d|lpt\d)(?:\..*)?", re.IGNORECASE)


class OutsideFolder(Exception):
    pass


def work_folder(folder) -> Path:
    """The folder itself, made on first use, with its real location."""
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=True)
    return Path(os.path.realpath(path))


def inside(folder: Path, name: str) -> Path:
    """Where this name really is, if that is inside the folder. Relative names start at the folder.

    The real path is resolved all the way through existing symlinks and junctions. Raises OutsideFolder otherwise.
    """
    if not name or not name.strip():
        raise OutsideFolder("no file was named")
    for part in re.split(r"[\\/]", name):
        if part.rstrip(" .") != part and part not in ("", ".", ".."):
            raise OutsideFolder(f"'{name}' has a name Windows would change")
        if RESERVED.fullmatch(part):
            raise OutsideFolder(f"'{name}' has a name Windows keeps for itself")
    if ":" in name:  # a drive, a hidden stream, or a name Windows reads as either: never, on any system
        raise OutsideFolder(f"'{name}' is outside your work folder: a name with ':' is never taken")
    real = Path(os.path.realpath(folder / name))
    try:
        common = os.path.commonpath([str(folder), str(real)])
    except ValueError:  # another drive
        raise OutsideFolder(f"'{name}' is outside your work folder") from None
    if os.path.normcase(common) != os.path.normcase(str(folder)) or os.path.normcase(str(real)) == os.path.normcase(str(folder)):
        raise OutsideFolder(f"'{name}' is outside your work folder")
    return real


def rename(folder: Path, source: str, target: str) -> tuple[str, str]:
    """Rename inside the folder and overwrite nothing: (old name, new name), both relative to the folder.

    Raises OutsideFolder, or FileNotFoundError / FileExistsError / OSError for what is wrong with the files.
    """
    old, new = inside(folder, source), inside(folder, target)
    if not os.path.lexists(old):
        raise FileNotFoundError(f"there is no '{source}' in your work folder")
    if os.path.lexists(new) and not _same_file_new_case(old, new):
        raise FileExistsError(f"'{target}' already exists, and Kairu overwrites nothing")
    if not new.parent.is_dir():
        raise FileNotFoundError(f"the folder for '{target}' does not exist")
    os.rename(old, new)
    return str(old.relative_to(folder)), str(new.relative_to(folder))


def _same_file_new_case(old: Path, new: Path) -> bool:
    """Only the capitals change, on a system that does not tell them apart: the same file, not an overwrite."""
    return old != new and str(old).lower() == str(new).lower() and os.path.samefile(old, new)
