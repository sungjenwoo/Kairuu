"""voice.speak, the Guardian action that answers aloud: one short line, in Piper's offline voice.

Piper (the MIT build of rhasspy/piper 2023.11.14-2, kairu/voice/models.py) runs as a separate program, piper.exe, started
by this action, so an emergency stop ends it mid-word with everything else. Kairu never imports or links it. It reads the
line as plain text (no markup), and its sound goes straight to Windows' own waveOut functions through ctypes, a little at a
time, as each sentence is ready, with a short pause between sentences. Nothing is written: not the text, not the sound.
The voice is voice.voice in Guardian's config.yaml, one of the three pinned in kairu/voice/models.py; a request never
chooses it.

Until `kairu voice setup` has put Piper and the voice in place, Windows' own voice (SAPI's SpVoice, through COM) speaks
instead, as plain text (SPF_IS_NOT_XML), so words in it can never change the voice or its volume.

While it speaks, the bar keeps the mic paused, so Kairu never hears itself.

    KAIRU_TEST_VOICE names a folder: the tests' stand-in writes the line to spoken.log there and waits as if speaking.
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

from kairu.worker import FAILED

TEST_VOICE = "KAIRU_TEST_VOICE"
LONGEST = 300  # characters: one short line
SENTENCE_PAUSE = 0.25  # seconds of quiet between sentences
SPF_IS_NOT_XML = 0x10
CLSID_SPVOICE = "{96749377-3391-11D2-9EE3-00C04F797396}"
IID_ISPVOICE = "{6C44DF74-72B9-4992-A1EC-EF996E0422D4}"
SPEAK, RELEASE = 20, 2  # places in ISpVoice's table of functions


def main(text: str, data_dir: str = "", voice_voice: str = ""):
    line = " ".join(text.split())[:LONGEST]
    if not line:
        return None
    if os.environ.get(TEST_VOICE):
        _stand_in(Path(os.environ[TEST_VOICE]), line)
        return None
    if sys.platform != "win32":
        print("voice.speak: Kairu's voice is built for Windows", file=sys.stderr, flush=True)
        return FAILED
    from kairu.voice import models
    try:
        piper = models.piper_ready(data_dir)
        onnx, config, speaker = models.voice_ready(data_dir, voice_voice or models.DEFAULT_VOICE)
    except (models.NotSetUp, KeyError) as error:
        print(f"voice.speak: {error}; Windows' own voice speaks instead", file=sys.stderr, flush=True)
        return speak(line)
    return say_with_piper(line, piper, onnx, config, speaker)


def piper_command(piper: Path, onnx: Path, speaker: int | None) -> list[str]:
    command = [str(piper), "--model", str(onnx), "--output-raw", "--sentence_silence", str(SENTENCE_PAUSE), "--quiet"]
    return command + (["--speaker", str(speaker)] if speaker is not None else [])


def sample_rate(config: Path) -> int:
    return int(json.loads(Path(config).read_text(encoding="utf-8"))["audio"]["sample_rate"])


def synthesize(line: str, piper: Path, onnx: Path, speaker: int | None):
    """Piper's sound for the line, 16-bit mono, piece by piece as it comes (the first piece within about a second)."""
    flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    process = subprocess.Popen(piper_command(piper, onnx, speaker), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, cwd=Path(piper).parent, creationflags=flags)
    try:
        process.stdin.write(line.encode("utf-8") + b"\n")
        process.stdin.close()
        while piece := process.stdout.read(8820):  # 0.2 s at 22050 Hz
            yield piece
        process.wait(10)
    finally:
        if process.poll() is None:
            process.kill()
        process.stdout.close()


def say_with_piper(line: str, piper: Path, onnx: Path, config: Path, speaker: int | None):
    try:
        out = WaveOut(sample_rate(config))
    except OSError as error:
        print(f"voice.speak: {error}", file=sys.stderr, flush=True)
        return FAILED
    try:
        for piece in synthesize(line, piper, onnx, speaker):
            out.play(piece)
        out.wait()
    finally:
        out.close()
    return None


class WaveOut:
    """Windows' default speakers through winmm's waveOut: sound handed over piece by piece, played in order."""

    def __init__(self, rate: int):
        import ctypes
        from ctypes import wintypes
        self.ctypes = ctypes

        class Format(ctypes.Structure):
            _fields_ = [("wFormatTag", wintypes.WORD), ("nChannels", wintypes.WORD), ("nSamplesPerSec", wintypes.DWORD),
                        ("nAvgBytesPerSec", wintypes.DWORD), ("nBlockAlign", wintypes.WORD), ("wBitsPerSample", wintypes.WORD),
                        ("cbSize", wintypes.WORD)]

        class Header(ctypes.Structure):
            _fields_ = [("lpData", ctypes.c_void_p), ("dwBufferLength", wintypes.DWORD), ("dwBytesRecorded", wintypes.DWORD),
                        ("dwUser", ctypes.c_size_t), ("dwFlags", wintypes.DWORD), ("dwLoops", wintypes.DWORD),
                        ("lpNext", ctypes.c_void_p), ("reserved", ctypes.c_size_t)]

        self.Header = Header
        self.winmm = winmm = ctypes.WinDLL("winmm")
        winmm.waveOutOpen.argtypes = (ctypes.POINTER(ctypes.c_void_p), wintypes.UINT, ctypes.POINTER(Format), ctypes.c_size_t,
                                      ctypes.c_size_t, wintypes.DWORD)
        for name in ("waveOutPrepareHeader", "waveOutUnprepareHeader", "waveOutWrite"):
            getattr(winmm, name).argtypes = (ctypes.c_void_p, ctypes.POINTER(Header), wintypes.UINT)
        for name in ("waveOutReset", "waveOutClose"):
            getattr(winmm, name).argtypes = (ctypes.c_void_p,)
        self.handle = ctypes.c_void_p()
        failed = winmm.waveOutOpen(ctypes.byref(self.handle), 0xFFFFFFFF, ctypes.byref(Format(1, 1, rate, rate * 2, 2, 16, 0)),
                                   0, 0, 0)  # WAVE_MAPPER, PCM mono 16-bit, CALLBACK_NULL
        if failed:
            self.handle = None
            raise OSError(f"the speakers could not be opened (Windows error {failed})")
        self.playing: list = []

    def play(self, sound: bytes) -> None:
        buffer = self.ctypes.create_string_buffer(sound, len(sound))
        header = self.Header(self.ctypes.cast(buffer, self.ctypes.c_void_p), len(sound), 0, 0, 0, 0, None, 0)
        size = self.ctypes.sizeof(self.Header)
        self.winmm.waveOutPrepareHeader(self.handle, self.ctypes.byref(header), size)
        self.winmm.waveOutWrite(self.handle, self.ctypes.byref(header), size)
        self.playing.append((buffer, header))  # kept until played
        self._tidy()

    def _tidy(self) -> None:
        size = self.ctypes.sizeof(self.Header)
        while self.playing and self.playing[0][1].dwFlags & 0x1:  # WHDR_DONE
            _, header = self.playing.pop(0)
            self.winmm.waveOutUnprepareHeader(self.handle, self.ctypes.byref(header), size)

    def wait(self, seconds: float = 60) -> None:
        deadline = time.monotonic() + seconds
        while self.playing and time.monotonic() < deadline:
            self._tidy()
            time.sleep(0.02)

    def close(self) -> None:
        if self.handle:
            self.winmm.waveOutReset(self.handle)
            self._tidy()
            self.playing.clear()
            self.winmm.waveOutClose(self.handle)
            self.handle = None


def _stand_in(folder: Path, line: str) -> None:
    """The tests' speaker. With echo.wav in its folder, that sound also reaches the pretend mic while it "speaks", as Kairu's
    own voice reaches a real microphone, so a test can show the paused mic never hears it."""
    with open(folder / "spoken.log", "a", encoding="utf-8") as log:
        log.write(line + "\n")
    seconds, echo, mic = min(3.0, 0.04 * len(line)), folder / "echo.wav", os.environ.get("KAIRU_TEST_MIC")
    if echo.exists() and mic:
        import shutil
        import wave
        with wave.open(str(echo)) as sound:
            seconds = sound.getnframes() / sound.getframerate()
        heard = Path(mic) / f"zz{time.time_ns()}_echo.wav"
        shutil.copy(echo, heard.with_suffix(".part"))
        os.replace(heard.with_suffix(".part"), heard)  # whole, never half-copied
    time.sleep(seconds)


def speak(line: str, volume: int | None = None):
    """Say it with SpVoice and wait until it is said. volume (0-100) only for checks; None leaves Windows' own."""
    import ctypes
    from ctypes import wintypes

    class GUID(ctypes.Structure):
        _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD), ("Data3", wintypes.WORD), ("Data4", ctypes.c_ubyte * 8)]

    ole32 = ctypes.OleDLL("ole32")
    clsid, iid = GUID(), GUID()
    ole32.CLSIDFromString(CLSID_SPVOICE, ctypes.byref(clsid))
    ole32.CLSIDFromString(IID_ISPVOICE, ctypes.byref(iid))
    ole32.CoInitializeEx(None, 0x2)  # COINIT_APARTMENTTHREADED
    voice = ctypes.c_void_p()
    try:
        ole32.CoCreateInstance(ctypes.byref(clsid), None, 0x17, ctypes.byref(iid), ctypes.byref(voice))  # CLSCTX_ALL
    except OSError as error:
        print(f"voice.speak: Windows' voice could not start ({error})", file=sys.stderr, flush=True)
        ole32.CoUninitialize()
        return FAILED
    table = ctypes.cast(ctypes.cast(voice, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
    try:
        if volume is not None:
            set_volume = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.USHORT)(table[30])
            set_volume(voice, max(0, min(100, volume)))
        say = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_void_p)(table[SPEAK])
        result = say(voice, line, SPF_IS_NOT_XML, None)  # waits until it is said
        if result < 0:
            print(f"voice.speak: Windows' voice refused (HRESULT {result & 0xFFFFFFFF:#010x})", file=sys.stderr, flush=True)
            return FAILED
        return None
    finally:
        ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(table[RELEASE])(voice)
        ole32.CoUninitialize()
