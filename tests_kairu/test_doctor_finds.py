"""`kairu doctor` finds Kairu's programs however they were started (laptop, 24 Nov 2026).

Guardian and the bar started with `py -3.12 -m kairu ...` run on the Python installed for everyone, outside Kairu's folder,
and doctor said "Kairu uses 0 MB in 0 programs" while Guardian ran. Now a Python program whose command line runs Kairu
counts too, and Guardian's own process number from its status, each with what it started.
"""

import subprocess
import sys
import time
from types import SimpleNamespace

import pytest

from kairu import doctor


@pytest.mark.parametrize("command, kairu", [
    ("py -3.12 -m kairu guardian run", True),
    ('"C:\\Program Files\\Python312\\pythonw.exe" -m kairu bar', True),
    ("pythonw.exe -m kairu.voice.kokoro_worker", True),
    (f'python "{doctor.KAIRU_FOLDER}\\tools\\show_pill.py"', True),
    ("python -m pytest tests", False),
    ("python -m kairuish", False),
    ("python C:\\Users\\someone\\other\\kairu_notes.py", False),
    ("", False),
])
def test_runs_kairu(command, kairu):
    assert doctor.runs_kairu(command) is kairu


def test_the_report_asks_for_guardians_own_process_too(monkeypatch, tmp_path):
    asked = []
    monkeypatch.setattr(doctor, "kairu_processes", lambda also=(): asked.append(also) or [(also[0], "pythonw.exe", 80.0)])
    lines = doctor.report(SimpleNamespace(data_dir=tmp_path), status={"mode": "normal", "pid": 12400})
    assert asked == [(12400,)]
    assert any("pid 12400" in line for line in lines) and any("Kairu uses 80 MB in 1 programs" in line for line in lines)


def test_no_pid_in_the_status_asks_for_none(monkeypatch, tmp_path):
    asked = []
    monkeypatch.setattr(doctor, "kairu_processes", lambda also=(): asked.append(also) or [])
    doctor.report(SimpleNamespace(data_dir=tmp_path), status={"error": "ChannelError"})
    doctor.report(SimpleNamespace(data_dir=tmp_path), status={"mode": "normal", "pid": "12400"})
    assert asked == [(), ()]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' process list")
def test_on_windows_a_python_running_kairu_from_anywhere_is_counted():
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)", "-m", "kairu"])
    try:
        time.sleep(1.5)
        assert child.pid in {pid for pid, _, _ in doctor.kairu_processes()}
    finally:
        child.kill()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' process list")
def test_on_windows_a_given_process_is_counted_and_doctor_never_counts_itself():
    import os
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        time.sleep(1.5)
        found = {pid for pid, _, _ in doctor.kairu_processes(also=(child.pid,))}
        assert child.pid in found and os.getpid() not in found
    finally:
        child.kill()
