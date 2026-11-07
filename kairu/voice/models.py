"""The small offline speech models, and `kairu voice setup`, which you run yourself to download one.

Setup is never a Kairu action: no executor, skill or request can start it, and Guardian does not know it. It downloads
from alphacephei.com only (the address is built here, never taken from a setting), checks the file's SHA-256 against
the value pinned below, unpacks it into Guardian's data folder (data/voice/NAME), and deletes the download. A file whose
hash is wrong is deleted and nothing is unpacked. The models never go into the repository (.gitignore).

    small-en-us   vosk-model-small-en-us-0.15, US English, 39.3 MiB: the default (VOICE.md says why)
    small-en-in   vosk-model-small-en-in-0.4, Indian English, 35.8 MiB: the other choice, voice.model in config.yaml
"""

import json
import os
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




def setup(data_dir, key: str, say=print, opener=None) -> Path:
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
        _fetch(model.url, model.sha256, model.size, model.name, download, opener, say, (HOST,))
        say("SHA-256 checked. Unpacking ...")
        _unpack(model.name, download, target)
        (target / MARK).write_text(json.dumps({"name": model.name, "sha256": model.sha256}), encoding="utf-8")
    finally:
        download.unlink(missing_ok=True)
    return ready(data_dir, key)


# --- Piper, the offline voice Kairu answers with ---------------------------------------------------------------------
#
# The MIT build of rhasspy/piper, release 2023.11.14-2, for Windows: piper.exe with onnxruntime (MIT) and espeak-ng
# (GPL-3.0), run as a separate program by voice.speak; nothing of it is imported or linked into Kairu. Its voices come from
# the official voice collection, rhasspy/piper-voices on Hugging Face, at its release v1.0.0. Each file's SHA-256 is pinned.

PIPER_RELEASE = "2023.11.14-2"
PIPER_HOSTS = ("github.com", ".githubusercontent.com")  # GitHub hands release files out from its own download hosts
VOICE_HOSTS = ("huggingface.co", ".hf.co")  # and Hugging Face from its own
VOICES_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/"


@dataclass(frozen=True)
class Piece:
    """One file to download: where from, its pinned SHA-256 and size, and the hosts it may come from."""
    name: str
    url: str
    sha256: str
    size: int
    hosts: tuple[str, ...]

    @property
    def mib(self) -> float:
        return self.size / 2**20


PIPER = Piece(f"piper-{PIPER_RELEASE}", f"https://github.com/rhasspy/piper/releases/download/{PIPER_RELEASE}/piper_windows_amd64.zip",
              "f3c58906402b24f3a96d92145f58acba6d86c9b5db896d207f78dc80811efcea", 22477236, PIPER_HOSTS)


@dataclass(frozen=True)
class Voice:
    key: str
    name: str  # the voice's file name, without .onnx
    path: str  # where it sits in the collection
    label: str
    onnx: Piece
    config: Piece  # its .onnx.json
    speaker: int | None = None  # for a voice with many speakers: which one


def _voice(key, path, label, onnx_sha, onnx_size, json_sha, json_size, speaker=None) -> Voice:
    name = path.rsplit("/", 1)[-1]
    return Voice(key, name, path, label,
                 Piece(f"{name}.onnx", f"{VOICES_BASE}{path}.onnx", onnx_sha, onnx_size, VOICE_HOSTS),
                 Piece(f"{name}.onnx.json", f"{VOICES_BASE}{path}.onnx.json", json_sha, json_size, VOICE_HOSTS), speaker)


VOICES = {  # the three the owner chose to pick from in the gate test (7 Nov 2026)
    "indian-svbi": _voice("indian-svbi", "en_US/l2arctic/medium/en_US-l2arctic-medium",
                          "Indian English, female (speaker SVBI of L2-ARCTIC)",
                          "d89f6f124bf1e7735b2179d2141b8001c3e19169d5e743ed6e35624f4c76f044", 76778673,
                          "a97e2ba653e9efcdc1bdcec64a398c8beb19ae5e8dfdbfe4ad6841983e56c07c", 5252, speaker=2),
    "uk-jenny": _voice("uk-jenny", "en_GB/jenny_dioco/medium/en_GB-jenny_dioco-medium", "British English, female (Jenny (Dioco))",
                       "469c630d209e139dd392a66bf4abde4ab86390a0269c1e47b4e5d7ce81526b01", 63201294,
                       "a9a7a93a317c9a3cb6563e37eb057df9ef09c06188a8a4341b0fcb58cba54dd4", 4895),
    "us-hfc-female": _voice("us-hfc-female", "en_US/hfc_female/medium/en_US-hfc_female-medium", "US English, female (HFC)",
                            "914c473788fc1fa8b63ace1cdcdb44588f4ae523d3ab37df1536616835a140b7", 63201294,
                            "03f1fa0622b80463283592d97aca9f6e89aec345a5c56b7257723e0093c58b6c", 5033),
}
DEFAULT_VOICE = "indian-svbi"  # config.VOICE_VOICES lists the same keys, this one first
PIPER_MARK, VOICE_FOLDER = "kairu-piper.json", "piper-voices"


def piper_folder(data_dir) -> Path:
    return Path(data_dir) / FOLDER / PIPER.name


def piper_ready(data_dir) -> Path:
    """piper.exe, if `kairu voice setup` put it there and checked it. Raises NotSetUp otherwise."""
    place = piper_folder(data_dir)
    try:
        mark = json.loads((place / PIPER_MARK).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        mark = None
    if not isinstance(mark, dict) or mark.get("sha256") != PIPER.sha256 or not (place / "piper.exe").is_file():
        raise NotSetUp(f"Piper ({PIPER.name}) is not set up: run `kairu voice setup` (VOICE.md)")
    return place / "piper.exe"


def voice_ready(data_dir, key: str) -> tuple[Path, Path, int | None]:
    """(the voice's .onnx, its .onnx.json, its speaker), if set up and checked. Raises NotSetUp otherwise."""
    voice = VOICES[key]
    place = Path(data_dir) / FOLDER / VOICE_FOLDER
    try:
        mark = json.loads((place / f"{voice.name}.kairu.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        mark = None
    files = (place / voice.onnx.name, place / voice.config.name)
    if (not isinstance(mark, dict) or mark.get("sha256") != [voice.onnx.sha256, voice.config.sha256]
            or not all(file.is_file() for file in files)):
        raise NotSetUp(f"the voice {key} ({voice.name}) is not set up: run `kairu voice setup` (VOICE.md)")
    return files[0], files[1], voice.speaker


def setup_piper(data_dir, say=print, opener=None) -> Path:
    try:
        return piper_ready(data_dir)
    except NotSetUp:
        pass
    target = piper_folder(data_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    download = target.parent / f"{PIPER.name}.zip.part"
    try:
        say(f"Downloading Piper {PIPER_RELEASE} for Windows ({PIPER.mib:.1f} MiB) from github.com/rhasspy/piper ...")
        _fetch(PIPER.url, PIPER.sha256, PIPER.size, PIPER.name, download, opener, say, PIPER.hosts)
        say("SHA-256 checked. Unpacking ...")
        _unpack("piper", download, target)
        (target / PIPER_MARK).write_text(json.dumps({"name": PIPER.name, "sha256": PIPER.sha256}), encoding="utf-8")
    finally:
        download.unlink(missing_ok=True)
    return piper_ready(data_dir)


def setup_voice(data_dir, key: str, say=print, opener=None) -> Path:
    try:
        return voice_ready(data_dir, key)[0]
    except NotSetUp:
        pass
    voice = VOICES[key]
    place = Path(data_dir) / FOLDER / VOICE_FOLDER
    place.mkdir(parents=True, exist_ok=True)
    say(f"Downloading the voice {key}: {voice.label} ({voice.onnx.mib:.1f} MiB) from huggingface.co/rhasspy/piper-voices ...")
    for piece in (voice.onnx, voice.config):
        part = place / f"{piece.name}.part"
        try:
            _fetch(piece.url, piece.sha256, piece.size, piece.name, part, opener, say, piece.hosts)
            os.replace(part, place / piece.name)
        finally:
            part.unlink(missing_ok=True)
    mark = {"name": voice.name, "sha256": [voice.onnx.sha256, voice.config.sha256]}
    (place / f"{voice.name}.kairu.json").write_text(json.dumps(mark), encoding="utf-8")
    say("SHA-256 checked.")
    return voice_ready(data_dir, key)[0]


# --- the download and the unpacking, for every piece ------------------------------------------------------------------

def _host_allowed(host: str | None, hosts: tuple[str, ...]) -> bool:
    return bool(host) and any(host == allowed or (allowed.startswith(".") and host.endswith(allowed)) for allowed in hosts)


def _fetch(url: str, sha256: str, size: int, name: str, path: Path, opener, say, hosts: tuple[str, ...]) -> None:
    """Download url to path, checking where it really came from, its size and its SHA-256. SetupError, path deleted, if not.

    The download code is loaded only here, so voice.listen and voice.speak, which only read the files, stay small."""
    import hashlib
    import urllib.parse
    import urllib.request
    opener = opener or urllib.request.urlopen
    digest, got = hashlib.sha256(), 0
    try:
        response = opener(url, timeout=60)
    except OSError as error:
        raise SetupError(f"{url} could not be reached ({error})") from None
    try:
        with response:
            final = urllib.parse.urlparse(response.geturl())
            if final.scheme != "https" or not _host_allowed(final.hostname, hosts):
                raise SetupError(f"the download was sent elsewhere ({final.scheme}://{final.hostname}); nothing was kept")
            with open(path, "wb") as out:
                while chunk := response.read(READ):
                    got += len(chunk)
                    if got > size:
                        raise SetupError(f"the download is larger than {name} ({size} bytes); it was deleted")
                    digest.update(chunk)
                    out.write(chunk)
                    if got // (8 * 2**20) != (got - len(chunk)) // (8 * 2**20):
                        say(f"  {got / 2**20:.0f} of {size / 2**20:.0f} MiB")
        if digest.hexdigest() != sha256:
            raise SetupError(f"the download's SHA-256 is {digest.hexdigest()}, not the pinned {sha256}: it was deleted, and "
                             "nothing was unpacked")
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def _unpack(top: str, archive: Path, target: Path) -> None:
    """Every file must sit inside the archive's own top folder: no absolute names, no "..", no links, a size limit."""
    import shutil
    import zipfile
    staging = target.with_name(target.name + ".unpacking")
    shutil.rmtree(staging, ignore_errors=True)
    total = 0
    try:
        with zipfile.ZipFile(archive) as packed:
            for member in packed.infolist():
                parts = PurePosixPath(member.filename.replace("\\", "/")).parts
                if (not parts or parts[0] != top or any(part in ("", ".", "..") or ":" in part for part in parts)
                        or member.filename.startswith(("/", "\\"))):
                    raise SetupError(f"the archive holds a file outside {top}/ ({member.filename[:80]!r}); nothing was kept")
                if (member.external_attr >> 16) & 0o170000 == 0o120000:
                    raise SetupError(f"the archive holds a link ({member.filename[:80]!r}); nothing was kept")
                total += member.file_size
                if total > MOST_UNPACKED:
                    raise SetupError("the archive unpacks to more than it should; nothing was kept")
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
