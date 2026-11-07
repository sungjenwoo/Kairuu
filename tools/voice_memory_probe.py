"""Diagnostic only (never merged): the listener's memory step by step, on Windows and Linux, with glibc's malloc as it is
and with settings that make it give freed memory back the way Windows' heap does."""
import os
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEP = r'''
import os, sys, wave
from pathlib import Path
sys.path.insert(0, sys.argv[1])
ROOT, DATA = Path(sys.argv[1]), sys.argv[2]

def mem():
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes
        class C(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [(n, ctypes.c_size_t) for n in (
                "Peak", "Now", "a", "b", "c", "d", "Private", "PeakPrivate")]
        c, k, p = C(cb=ctypes.sizeof(C)), ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
        k.GetCurrentProcess.restype = wintypes.HANDLE
        p.GetProcessMemoryInfo.argtypes = (wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD)
        assert p.GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return f"now {c.Now/2**20:6.1f} peak {c.Peak/2**20:6.1f} private {c.Private/2**20:6.1f}"
    f = dict(l.split(":", 1) for l in Path("/proc/self/status").read_text().splitlines() if ":" in l)
    g = lambda k: int(f[k].split()[0]) / 1024
    return f"now {g('VmRSS'):6.1f} peak {g('VmHWM'):6.1f} anon {g('RssAnon'):6.1f} file {g('RssFile'):6.1f}"

def show(what):
    print(f"  {what:34} {mem()}", flush=True)

trim = os.environ.get("PROBE_TRIM") == "1" and sys.platform != "win32"
if trim:
    import ctypes
    libc = ctypes.CDLL("libc.so.6")
show("python")
from kairu.voice import link, models  # what voice.listen imports
from kairu import worker
show("kairu imports")
from kairu.voice.listen import load_vosk; vosk = load_vosk() if os.environ.get("PROBE_PLAIN") != "1" else __import__("vosk")
vosk.SetLogLevel(-1)
show("import vosk")
model = vosk.Model(str(models.ready(DATA, "small-en-us")))
show("model")
if trim:
    libc.malloc_trim(0); show("model, malloc_trim")
from kairu.voice.hearing import Hearing
hearing = Hearing(model)
show("two recognizers")
hearing.start_session()
for name in ("kairu_open_chrome_and_volume", "kairu_stop", "kairu_open_chrome_and_volume"):
    with wave.open(str(ROOT / "tests_kairu" / "voice" / f"{name}.wav")) as sound:
        audio = sound.readframes(sound.getnframes()) + bytes(32000)
    for i in range(0, len(audio), 3200):
        hearing.feed(audio[i:i + 3200])
    show(f"heard {name}")
    if trim:
        libc.malloc_trim(0); show("  malloc_trim")
if sys.platform != "win32" and os.environ.get("PROBE_MAPS") == "1":
    sizes, name = {}, "?"
    for l in Path("/proc/self/smaps").read_text().splitlines():
        parts = l.split()
        if parts and "-" in parts[0] and len(parts) >= 5 and not parts[0].endswith(":"):
            name = parts[5] if len(parts) > 5 else "[anon]"
        elif parts and parts[0] == "Rss:":
            sizes[name] = sizes.get(name, 0) + int(parts[1])
    for n, kb in sorted(sizes.items(), key=lambda x: -x[1])[:12]:
        print(f"    {kb/1024:6.1f} MiB  {n}")
'''

VARIANTS = [("load_vosk (the fix)", {"PROBE_MAPS": "1"}), ("plain import vosk (before)", {"PROBE_PLAIN": "1"}),
            ("MALLOC_ARENA_MAX=1", {"MALLOC_ARENA_MAX": "1"}),
            ("fixed mmap/trim thresholds 128 KiB", {"MALLOC_MMAP_THRESHOLD_": "131072", "MALLOC_TRIM_THRESHOLD_": "131072"}),
            ("malloc_trim after the model and each utterance", {"PROBE_TRIM": "1"}),
            ("thresholds + arena 1 + trim", {"MALLOC_ARENA_MAX": "1", "MALLOC_MMAP_THRESHOLD_": "131072",
                                             "MALLOC_TRIM_THRESHOLD_": "131072", "PROBE_TRIM": "1"})]

data = ROOT / "data"
for label, env in VARIANTS[:2]:
    print(f"\n{sys.platform}: {label}", flush=True)
    subprocess.run([sys.executable, "-c", STEP, str(ROOT), str(data)], env={**os.environ, **env}, check=False)
