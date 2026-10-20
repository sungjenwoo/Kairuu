"""M0 — Check this PC for the spike.

Reports: Python in the venv, Git, audio devices, RAM, GPU, Ollama, and which
speech models are already in models/. Reads only; changes nothing.

Run:  python -m spike.check
"""

import ctypes
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

from spike import downloads, settings


def python_info() -> str:
    in_venv = sys.prefix != sys.base_prefix
    return f"{sys.version.split()[0]} ({'venv ' + sys.prefix if in_venv else 'NOT in a venv'})"


def git_info() -> str:
    try:
        return subprocess.run(["git", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "not found"


def audio_devices() -> list[str]:
    import sounddevice as sd

    from spike import devices

    # Windows lists each device once per audio API; WASAPI matches the list in Windows Sound settings.
    wasapi = next(api for api in sd.query_hostapis() if api["name"] == "Windows WASAPI")
    lines = []
    for index in wasapi["devices"]:
        device = sd.query_devices(index)
        kinds = []
        if device["max_input_channels"]:
            kinds.append("input" + (" (Windows default)" if index == wasapi["default_input_device"] else ""))
        if device["max_output_channels"]:
            kinds.append("output" + (" (Windows default)" if index == wasapi["default_output_device"] else ""))
        lines.append(f"[{index}] {device['name']} - {', '.join(kinds)}")
    for kind, settings_for in (("input", devices.input_settings), ("output", devices.output_settings)):
        try:
            lines.append(f"The spike will use for {kind}: {devices.name(settings_for(), kind)}")
        except RuntimeError as problem:
            lines.append(f"The spike has no {kind} device: {problem}")
    return lines


def ram_gb() -> float:
    class MemoryStatus(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [
            (name, ctypes.c_ulonglong)
            for name in ("total", "avail", "totalPage", "availPage", "totalVirtual", "availVirtual", "availExtended")
        ]

    status = MemoryStatus()
    status.dwLength = ctypes.sizeof(MemoryStatus)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    return status.total / 1024**3


def gpu_names() -> list[str]:
    command = "(Get-CimInstance Win32_VideoController).Name"
    powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    try:
        out = subprocess.run([str(powershell), "-NoProfile", "-Command", command], capture_output=True, text=True, timeout=30)
        return [line.strip() for line in out.stdout.splitlines() if line.strip()] or ["unknown"]
    except (OSError, subprocess.TimeoutExpired):
        return ["unknown"]


def ollama_info() -> str:
    exe = shutil.which("ollama") or _first_existing(Path.home() / "AppData/Local/Programs/Ollama/ollama.exe")
    if not exe:
        return "not installed (get it from ollama.com)"
    try:
        with urllib.request.urlopen(settings.OLLAMA_HOST + "/api/version", timeout=3) as response:
            return f"installed at {exe}, running: {response.read().decode()}"
    except OSError:
        return f"installed at {exe}, not running (start the Ollama app)"


def model_files() -> list[str]:
    voice = downloads.piper_voice_path()
    whisper = downloads.whisper_model_dir()
    return [
        f"Piper voice {settings.PIPER_VOICE}: {'present' if voice.exists() else 'not downloaded'}",
        f"Whisper {settings.STT_MODEL}: {'present' if (whisper / 'model.bin').exists() else 'not downloaded'}",
    ]


def model_size_advice(ram: float) -> str:
    if ram < 12:
        return "about 8 GB: only small 2B-4B models will run comfortably"
    if ram < 16:
        return "12-16 GB: 4B models comfortably, 7B-8B models tight"
    return "16 GB or more: 7B-9B models are comfortable"


def _first_existing(path: Path) -> str | None:
    return str(path) if path.exists() else None


def main() -> None:
    ram = ram_gb()
    print("Python :", python_info())
    print("Git    :", git_info())
    print(f"RAM    : {ram:.1f} GB - {model_size_advice(ram)}")
    print("GPU    :", "; ".join(gpu_names()))
    print("Ollama :", ollama_info())
    print("Models :")
    for line in model_files():
        print("   ", line)
    print("Audio devices (WASAPI):")
    for line in audio_devices():
        print("   ", line)


if __name__ == "__main__":
    main()
