"""Helpers for the Guardian-program tests: the real program started with `kairu guardian run`, raw frames, memory."""

import os
import signal
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

from kairu import channel, client
from kairu.config import Config
from tests_kairu.helpers import PIN, alive, kairu, wait_for


@dataclass
class Program:
    client: client.GuardianClient
    pid: int
    config: Config

    @property
    def data_dir(self) -> Path:
        return Path(self.config.data_dir)


def start(config) -> Program:
    started = kairu("guardian", "run", timeout=60)
    assert started.returncode == 0, started.stdout + started.stderr
    guardian = client.GuardianClient(config)
    return Program(guardian, guardian.status()["pid"], config)


def end(program: Program) -> None:
    try:
        client.quit_guardian(program.config)
    except channel.ChannelError:
        pass
    try:
        wait_for(lambda: not alive(program.pid), timeout=5)  # it may still be finishing; Windows refuses to end a process that is exiting
    except AssertionError:
        os.kill(program.pid, signal.SIGTERM)  # it did not quit: end it (on Windows, at once)
        wait_for(lambda: not alive(program.pid))


@pytest.fixture
def program(config, config_path):
    """The real Guardian program, in the background, for this test's own data folder."""
    running = start(config)
    yield running
    end(running)


@pytest.fixture
def program_with_pin(program):
    program.client.set_pin(PIN)
    return program


def frame(body: bytes, claimed: int | None = None) -> bytes:
    """A message as it travels on the channel: its length (or a false one), then its bytes."""
    return struct.pack(">I", len(body) if claimed is None else claimed) + body


def memory_mib(pid: int) -> tuple[float, float]:
    """(working set now, peak working set) of a process, in MiB. Linux: VmRSS and VmHWM."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                                     "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                                     "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.K32GetProcessMemoryInfo.argtypes = (wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD)
        handle = kernel32.OpenProcess(0x1000 | 0x0010, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ
        assert handle, ctypes.get_last_error()
        try:
            counters = Counters(cb=ctypes.sizeof(Counters))
            assert kernel32.K32GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb), ctypes.get_last_error()
        finally:
            kernel32.CloseHandle(wintypes.HANDLE(handle))
        return counters.WorkingSetSize / 2**20, counters.PeakWorkingSetSize / 2**20
    fields = dict(line.split(":", 1) for line in Path(f"/proc/{pid}/status").read_text().splitlines() if ":" in line)
    return int(fields["VmRSS"].split()[0]) / 1024, int(fields["VmHWM"].split()[0]) / 1024
