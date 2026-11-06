"""The small offline speech models, and `kairu voice setup`, which you run yourself to download one.

Setup is never a Kairu action: no executor, skill or request can start it, and Guardian does not know it. It downloads
from alphacephei.com only (the address is built here, never taken from a setting), checks the file's SHA-256 against
the value pinned below, unpacks it into Guardian's data folder (data/voice/NAME), and deletes the download. A file whose
hash is wrong is deleted and nothing is unpacked. The models never go into the repository (.gitignore).

    small-en-us   vosk-model-small-en-us-0.15, US English, 39.3 MiB: the default (VOICE.md says why)
    small-en-in   vosk-model-small-en-in-0.4, Indian English, 35.8 MiB: the other choice, voice.model in config.yaml
"""

import hashlib
import json
import shutil
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

HOST = "alphacephei.com"
BASE = f"https://{HOST}/vosk/models/"
FOLDER = "voice"  # inside Guardian's data folder
MARK = "kairu-model.json"  # written last, once the model is unpacked and checked
MOST_UNPACKED = 300 * 2**20  # bytes; the small models unpack to under 70 MiB
READ = 64 * 1024


@dataclass(frozen=True)
class Model:
    key: str
    name: str  # the archive's name and its top folder
    sha256: str
    size: int  # bytes of the archive
    language: str

    @property
    def url(self) -> str:
        return f"{BASE}{self.name}.zip"

    @property
    def mib(self) -> float:
        return self.size / 2**20


MODELS = {
    "small-en-us": Model("small-en-us", "vosk-model-small-en-us-0.15",
                         "30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498", 41205931, "US English"),
    "small-en-in": Model("small-en-in", "vosk-model-small-en-in-0.4",
                         "20663dcac4d5cb783a579c54d98339344a688e4ec6e1b4a4b059fd1235454cc7", 37573330, "Indian English"),
}
DEFAULT = "small-en-us"  # config.VOICE_MODELS lists the same names, this one first


class SetupError(Exception):
    pass


class NotSetUp(Exception):
    pass


def folder(data_dir, key: str) -> Path:
    return Path(data_dir) / FOLDER / MODELS[key].name


def ready(data_dir, key: str) -> Path:
    """The model's folder, if `kairu voice setup` put it there and checked it. Raises NotSetUp otherwise."""
    model = MODELS[key]
    place = folder(data_dir, key)
    try:
        mark = json.loads((place / MARK).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        mark = None
    if not isinstance(mark, dict) or mark.get("sha256") != model.sha256 or mark.get("name") != model.name:
        raise NotSetUp(f"the voice model ({model.name}) is not set up: run `kairu voice setup` (VOICE.md)")
    return place


def setup(data_dir, key: str, say=print, opener=urllib.request.urlopen) -> Path:
    """Download, check and unpack one model. Returns its folder. Raises SetupError; then nothing is left half-done."""
    model = MODELS[key]
    target = folder(data_dir, key)
    try:
        return ready(data_dir, key)
    except NotSetUp:
        pass
    target.parent.mkdir(parents=True, exist_ok=True)
    download = target.parent / f"{model.name}.zip.part"
    try:
        say(f"Downloading {model.name} ({model.mib:.1f} MiB) from {HOST} ...")
        digest = _download(model, download, opener, say)
        if digest != model.sha256:
            raise SetupError(f"the download's SHA-256 is {digest}, not the pinned {model.sha256}: it was deleted, and "
                             "nothing was unpacked")
        say("SHA-256 checked. Unpacking ...")
        _unpack(model, download, target)
        (target / MARK).write_text(json.dumps({"name": model.name, "sha256": model.sha256}), encoding="utf-8")
    finally:
        download.unlink(missing_ok=True)
    return ready(data_dir, key)


def _download(model: Model, path: Path, opener, say) -> str:
    digest, got = hashlib.sha256(), 0
    try:
        response = opener(model.url, timeout=60)
    except OSError as error:
        raise SetupError(f"{model.url} could not be reached ({error})") from None
    with response:
        final = urllib.parse.urlparse(response.geturl())
        if final.scheme != "https" or final.hostname != HOST:
            raise SetupError(f"the download was sent elsewhere ({final.scheme}://{final.hostname}); nothing was kept")
        with open(path, "wb") as out:
            while chunk := response.read(READ):
                got += len(chunk)
                if got > model.size:
                    raise SetupError(f"the download is larger than {model.name} ({model.size} bytes); it was deleted")
                digest.update(chunk)
                out.write(chunk)
                if got // (8 * 2**20) != (got - len(chunk)) // (8 * 2**20):
                    say(f"  {got / 2**20:.0f} of {model.mib:.0f} MiB")
    return digest.hexdigest()


def _unpack(model: Model, archive: Path, target: Path) -> None:
    """Every file must sit inside the model's own top folder: no absolute names, no "..", no links, a size limit."""
    staging = target.with_name(target.name + ".unpacking")
    shutil.rmtree(staging, ignore_errors=True)
    total = 0
    try:
        with zipfile.ZipFile(archive) as packed:
            for member in packed.infolist():
                parts = PurePosixPath(member.filename.replace("\\", "/")).parts
                if (not parts or parts[0] != model.name or any(part in ("", ".", "..") or ":" in part for part in parts)
                        or member.filename.startswith(("/", "\\"))):
                    raise SetupError(f"the archive holds a file outside {model.name}/ ({member.filename[:80]!r}); nothing was kept")
                if (member.external_attr >> 16) & 0o170000 == 0o120000:
                    raise SetupError(f"the archive holds a link ({member.filename[:80]!r}); nothing was kept")
                total += member.file_size
                if total > MOST_UNPACKED:
                    raise SetupError("the archive unpacks to more than a small model should; nothing was kept")
                inside = staging.joinpath(*parts[1:]) if len(parts) > 1 else staging
                if member.is_dir():
                    inside.mkdir(parents=True, exist_ok=True)
                    continue
                inside.parent.mkdir(parents=True, exist_ok=True)
                with packed.open(member) as source, open(inside, "wb") as out:
                    shutil.copyfileobj(source, out, READ)
        shutil.rmtree(target, ignore_errors=True)
        staging.rename(target)
    except zipfile.BadZipFile as error:
        raise SetupError(f"the download is not a usable archive ({error}); nothing was kept") from None
    finally:
        shutil.rmtree(staging, ignore_errors=True)
