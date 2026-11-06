"""voice.speak, the Guardian action that answers aloud: one short line, in Windows' own voice (SAPI, through ctypes and COM).

No package and no download: SAPI's SpVoice ships with Windows and speaks with the voice chosen in Windows' settings. The
text is spoken as plain text (SPF_IS_NOT_XML), so words in it can never change the voice, its volume or anything else.
Nothing is written: not the text, not the sound. An emergency stop ends it mid-word, with everything it started.

While it speaks, the bar keeps the mic paused, so Kairu never hears itself.

    KAIRU_TEST_VOICE names a folder: the tests' stand-in writes the line to spoken.log there and waits as if speaking.
"""

import os
import sys
import time
from pathlib import Path

from kairu.worker import FAILED

TEST_VOICE = "KAIRU_TEST_VOICE"
LONGEST = 300  # characters: one short line
SPF_IS_NOT_XML = 0x10
CLSID_SPVOICE = "{96749377-3391-11D2-9EE3-00C04F797396}"
IID_ISPVOICE = "{6C44DF74-72B9-4992-A1EC-EF996E0422D4}"
SPEAK, RELEASE = 20, 2  # places in ISpVoice's table of functions


def main(text: str):
    line = " ".join(text.split())[:LONGEST]
    if not line:
        return None
    if os.environ.get(TEST_VOICE):
        _stand_in(Path(os.environ[TEST_VOICE]), line)
        return None
    if sys.platform != "win32":
        print("voice.speak: Windows' voice is not on this system", file=sys.stderr, flush=True)
        return FAILED
    return speak(line)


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
