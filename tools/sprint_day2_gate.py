"""The Sprint Day 2 gate test (the light voice): you speak to Kairu, and this tool checks and prints pass or fail.

On Windows, in your Guardian folder, with voice on, the model set up and the bar running (VOICE.md, "The gate test"):
    .venv-guardian\\Scripts\\python tools\\sprint_day2_gate.py              all 9 steps (about 15 minutes)
    .venv-guardian\\Scripts\\python tools\\sprint_day2_gate.py --step 5     only that step

    1  the mic starts off; Ctrl+Alt+V and the mic button start listening with "Go ahead, I'm listening"
    2  "Kairu, open Chrome and set volume to 30", hands-free: both steps through Guardian, in order
    3  your words appear live in the bar
    4  "Kairu, search the weather": a short spoken answer
    5  "Kairu, restart": the card appears, a spoken "yes" is ignored, you click Refuse, nothing restarts
    6  a sentence without "Kairu" runs nothing, and Kairu's own spoken answer never wakes it
    7  "Kairu, stop" during kairu demo: halted in under 1 second, the mic off
    8  "thank you" ends the session
    9  the voice process stays under 300 MB

It asks for one spoken order at a time and waits until it reaches Guardian, however long you take. It reads Guardian's
audit log and Windows to check each step; where only you can hear or see it, it asks. It never hears you itself, never
types into the bar, and never sees your PIN; what you type into this window is never taken as an answer to a question it has
not asked yet. It puts your volume back afterwards.
"""

import argparse
import ctypes
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from sprint_day1_gate import LIMIT, VENV_PYTHON, Gate as Day1Gate  # noqa: E402 (the same reading and asking)

QUIET_SECONDS = 15  # after a sentence without "Kairu": nothing may reach Guardian in this long
MOST_MB = 300
SENTENCE = "The weather was lovely yesterday, so we walked to the market and bought some fruit and fresh bread."
STEPS = 9


def spoken_after(rows: list[dict], action: str) -> bool:
    """A voice.speak run started after the first check of `action`: the answer was said aloud."""
    asked = next((row["id"] for row in rows if row["kind"] == "check" and row["action"] == action), None)
    return asked is not None and any(row["id"] > asked and row["kind"] == "run" and row["action"] == "voice.speak"
                                     and row["decision"] == "started" for row in rows)


def orders_reaching_guardian(rows: list[dict]) -> list[str]:
    """What reached Guardian as an order: every check, except the voice's own listening and speaking."""
    return [row["action"] for row in rows if row["kind"] == "check" and not row["action"].startswith("voice.")]


def in_order(rows: list[dict], first: str, second: str) -> bool:
    started = [row["action"] for row in rows if row["kind"] == "run" and row["decision"] == "started" and row["action"] in (first, second)]
    return started[:2] == [first, second]


class Gate(Day1Gate):
    def speak(self, words: str, action: str | None, seconds: float = 600) -> int | None:
        """Ask you to say one order, and wait until it reaches Guardian as `action`. The row it was decided at, or None."""
        before = self.newest()
        self.say(f'  >>> Say:  "{words}"')
        if action is None:
            return before
        started = reminded = time.monotonic()
        while time.monotonic() - started < seconds:
            decided = [row for row in self.rows(before, "check") if row["action"] == action]
            if decided:
                return decided[0]["id"]
            if not self.catch_stray_typing() and time.monotonic() - reminded > 60:
                self.say(f'  Still waiting for "{words}" to reach Guardian. Is the mic on (the button says "Mic on")? '
                         f'Say it again, a little slower, or press Ctrl+Alt+{self.cfg.voice_key} first.')
                reminded = time.monotonic()
            time.sleep(0.2)
        self.say(f'  Nothing reached Guardian for "{words}".')
        return None

    def listening(self) -> list[dict]:
        try:
            return [run for run in self.client.status()["running"] if run["action"] == "voice.listen"]
        except Exception:
            return []

    def ready(self) -> bool:
        from kairu.voice import models
        fine = super().ready()
        problems = []
        if not self.cfg.voice_enabled:
            problems.append("voice is off: set voice.enabled: true in config.yaml, then restart Guardian and the bar (VOICE.md)")
        try:
            models.ready(self.cfg.data_dir, self.cfg.voice_model)
        except models.NotSetUp as error:
            problems.append(str(error))
        for problem in problems:
            self.say(f"  NOT READY: {problem}")
        return fine and not problems

    # --- the steps ---------------------------------------------------------------------------------------

    def step_1(self) -> None:
        key = f"Ctrl+Alt+{self.cfg.voice_key}"
        self.say(f"Step 1: the mic is off at first; {key} and the mic button start listening")
        off_first = not self.listening()
        if not off_first:
            self.say('  The mic is on now. Click the mic button in the bar once, so it says "Mic" (off).')
            self.wait_until(lambda: not self.listening(), 120)
        before = self.newest()
        self.press_the_key(f"Press {key} (no need to click the bar first).")
        by_key = self.wait_until(lambda: self.listening() and self.started(before, "voice.speak"), 60)
        heard_key = by_key and self.yes('Did the bar open and say "Go ahead, I\'m listening." aloud?')
        self.say('  >>> Now click the mic button in the bar: it goes off ("Mic").')
        went_off = self.wait_until(lambda: not self.listening(), 60)
        before = self.newest()
        self.say('  >>> Click the mic button again: it comes on ("Mic on").')
        by_button = self.wait_until(lambda: self.listening() and self.started(before, "voice.speak"), 60)
        heard_button = by_button and self.yes('Did it say "Go ahead, I\'m listening." again?')
        self.mark(1, bool(off_first and heard_key and went_off and heard_button),
                  f"off at first: {off_first}; {key}: {bool(heard_key)}; button off: {went_off}; button on: {bool(heard_button)}")

    def step_2(self) -> None:
        self.say("Step 2: two orders in one breath, hands-free. Leave the keyboard and mouse alone.")
        self.volume_before = self.pc.volume()[0] if self.volume_before is None else self.volume_before
        before = self.newest()
        reached = self.speak("Kairu, open Chrome and set volume to 30", "system.volume") is not None
        volume = reached and self.wait_until(lambda: self.pc.volume()[0] == 30)
        chrome = reached and self.wait_until(lambda: self.window_of("chrome") is not None)
        rows = self.rows(before)
        ordered = in_order(rows, "apps.open", "system.volume")
        self.mark(2, bool(volume and chrome and ordered), f"Chrome open: {bool(chrome)}; volume 30: {bool(volume)} "
                                                           f"(read {self.pc.volume()[0]}); apps.open then system.volume: {ordered}")

    def step_3(self) -> None:
        self.say("Step 3: your words, live. Watch the bar's second line while you speak.")
        reached = self.speak("Kairu, set volume to 40", "system.volume") is not None
        self.wait_until(lambda: self.pc.volume()[0] == 40, 30)
        seen = reached and self.yes("Did your words appear in the bar as you said them, word by word?")
        self.mark(3, bool(seen), "words shown live" if seen else "not seen live")

    def step_4(self) -> None:
        self.say("Step 4: a question, answered aloud")
        before = self.newest()
        reached = self.speak("Kairu, search the weather", "brain.ask") is not None
        answered = reached and self.wait_until(lambda: self.ended(before, "brain.ask") is not None, 180)
        aloud = answered and self.wait_until(lambda: spoken_after(self.rows(before), "brain.ask"), 60)
        heard = aloud and self.yes("Did Kairu say a short answer about the weather, and show it in the bar?")
        self.mark(4, bool(heard), f"brain.ask: {self.ended(before, 'brain.ask')}; spoken: {bool(aloud)}")

    def step_5(self) -> None:
        self.say('Step 5: restart asks first. When the card is up, SAY "yes" (it must be ignored), then click Refuse. Do not type your PIN.')
        before = self.newest()
        self.speak("Kairu, restart", "system.restart")
        asked = self.wait_until(lambda: any(row["action"] == "system.restart" and row["decision"] == "needs_approval"
                                            for row in self.rows(before, "check")), 60)
        self.say('  >>> Now say:  "yes"   (out loud; do not type it)')
        time.sleep(8)
        approved_by_voice = any(row["decision"] == "granted" for row in self.rows(before, "approval"))
        self.say("  >>> Now click Refuse on the card.")
        refused = self.wait_until(lambda: any(row["action"] == "system.restart" and row["decision"] == "refused"
                                              for row in self.rows(before, "approval")), 180)
        ran = self.started(before, "system.restart")
        said = refused and self.yes('After your spoken "yes", did the bar say it never takes a yes or a PIN by voice?')
        self.mark(5, bool(asked and refused and not approved_by_voice and not ran and said),
                  f"card: {asked}; approved by voice: {approved_by_voice}; refused: {refused}; restarted: {bool(ran)}")

    def step_6(self) -> None:
        self.say('Step 6: a sentence without "Kairu" does nothing, and Kairu\'s own voice never wakes it.')
        self.say('  >>> First say "thank you", so Kairu stops listening for orders.')
        before = self.newest()
        self.wait_until(lambda: self.started(before, "voice.speak"), 60)
        time.sleep(3)
        before = self.newest()
        self.say(f'  >>> Read this aloud, at your normal pace:\n      "{SENTENCE}"')
        time.sleep(QUIET_SECONDS)
        woken = orders_reaching_guardian(self.rows(before))
        self.say('  >>> Now say "Kairu" alone, and listen: Kairu answers aloud. Then stay quiet for a few seconds.')
        spoke = self.wait_until(lambda: self.started(before, "voice.speak"), 60)
        time.sleep(8)
        echoed = orders_reaching_guardian(self.rows(before))
        self.mark(6, not woken and spoke and not echoed,
                  f"orders from the sentence: {woken or 'none'}; Kairu spoke: {spoke}; orders after its own voice: {echoed or 'none'}")

    def step_7(self) -> None:
        self.say('Step 7: "Kairu, stop" during kairu demo')
        before = self.newest()
        demo = subprocess.Popen([sys.executable, "-m", "kairu", "demo", "--seconds", "120"], cwd=ROOT, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        try:
            if not self.wait_until(lambda: self.started(before, "demo.count"), 30):
                self.mark(7, False, "kairu demo did not start")
                return
            self.speak("Kairu, stop", None)
            halted = []

            def stopped() -> bool:
                halted[:] = [row for row in self.rows(before, "run") if row["action"] == "demo.count" and row["decision"] == "halted"]
                return bool(halted)

            if not self.wait_until(stopped, 120):
                self.mark(7, False, "no stop came within 2 minutes")
                return
            took = halted[0]["details"].get("seconds_since_stop")
            mic_off = self.wait_until(lambda: not self.listening(), 10)
            by_voice = any(row["kind"] == "emergency_stop" and "voice" in str(row["details"].get("source", "")) for row in self.rows(before))
            ok = isinstance(took, (int, float)) and took < LIMIT and mic_off and by_voice
            self.mark(7, ok, f"kairu demo halted {took} s after the stop (limit {LIMIT:g}); the stop came from your voice: {by_voice}; "
                             f"mic off: {mic_off}")
        finally:
            demo.terminate()
            demo.wait(10)
        self.leave_safe_mode()

    def step_8(self) -> None:
        self.say('Step 8: "thank you" ends the session')
        if not self.listening():
            before = self.newest()
            self.say('  >>> Click the mic button to switch the mic on (it said "Go ahead, I\'m listening.").')
            self.wait_until(lambda: self.listening() and self.started(before, "voice.speak"), 120)
            time.sleep(3)
        before = self.newest()
        self.say('  >>> Say:  "thank you"')
        thanked = self.wait_until(lambda: self.started(before, "voice.speak"), 60)
        time.sleep(3)
        after = self.newest()
        self.say('  >>> Now say, without "Kairu":  "open Notepad"')
        time.sleep(QUIET_SECONDS)
        ran = orders_reaching_guardian(self.rows(after))
        self.mark(8, bool(thanked) and not ran, f"Kairu answered the thanks: {thanked}; orders after it: {ran or 'none'}")

    def step_9(self) -> None:
        self.say("Step 9: the voice process's memory")
        if not self.listening():
            self.say("  >>> Click the mic button to switch the mic on.")
            self.wait_until(lambda: bool(self.listening()), 120)
        time.sleep(5)
        runs = self.listening()
        if not runs:
            self.mark(9, False, "the mic is not on")
            return
        used = family_mb(runs[0]["pid"])
        self.mark(9, used < MOST_MB, f"voice.listen with its model: {used:.0f} MB (limit {MOST_MB})")
        self.say("  You can switch the mic off now (the mic button).")

    def run(self, only: int | None = None) -> int:
        self.say("Kairu Sprint Day 2 gate test (the light voice)")
        if not self.ready():
            self.say("\n  Result: NOT RUN  fix what is listed above, then run this again.")
            return 1
        try:
            for step in [only] if only else range(1, STEPS + 1):
                getattr(self, f"step_{step}")()
        finally:
            self.put_back()
        self.say("The gate test:")
        for step in sorted(self.results):
            ok, why = self.results[step]
            self.say(f"  {step}  {'PASS' if ok else 'FAIL'}  {why}")
        passed = sum(ok for ok, _ in self.results.values())
        complete = len(self.results) == STEPS
        verdict = "PASSED" if complete and passed == STEPS else "PART PASSED" if passed == len(self.results) else "FAILED"
        self.say(f"\n  Result: {verdict}  {passed} of {len(self.results)} steps run pass{'' if complete else f' (the gate needs all {STEPS})'}")
        if complete:
            self.say("  Please send me this output and `kairu audit show -n 80`.")
        return 0 if passed == len(self.results) else 1

    def put_back(self) -> None:
        if self.volume_before is not None:
            self.pc.set_volume(level=self.volume_before)
            self.say(f"  Your volume ({self.volume_before}) is back.")


def family_mb(pid: int) -> float:
    """Working set of a process and the processes it started, in MB (Windows; a venv's python.exe starts the real one)."""
    if sys.platform != "win32":
        return 0.0
    from ctypes import wintypes

    class Entry(ctypes.Structure):
        _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                    ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                    ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", wintypes.LONG), ("dwFlags", wintypes.DWORD),
                    ("szExeFile", wintypes.WCHAR * 260)]

    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
            (name, ctypes.c_size_t) for name in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
                                                 "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.K32GetProcessMemoryInfo.argtypes = (wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD)
    family, snapshot = [pid], kernel32.CreateToolhelp32Snapshot(0x2, 0)
    try:
        entry = Entry(dwSize=ctypes.sizeof(Entry))
        more = kernel32.Process32FirstW(wintypes.HANDLE(snapshot), ctypes.byref(entry))
        while more:
            if entry.th32ParentProcessID == pid:
                family.append(entry.th32ProcessID)
            more = kernel32.Process32NextW(wintypes.HANDLE(snapshot), ctypes.byref(entry))
    finally:
        kernel32.CloseHandle(wintypes.HANDLE(snapshot))
    total = 0
    for member in family:
        handle = kernel32.OpenProcess(0x1000 | 0x0010, False, member)
        if not handle:
            continue
        counters = Counters(cb=ctypes.sizeof(Counters))
        if kernel32.K32GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
            total += counters.WorkingSetSize
        kernel32.CloseHandle(wintypes.HANDLE(handle))
    return total / 1e6


def main() -> int:
    if VENV_PYTHON.exists() and Path(sys.executable).resolve() != VENV_PYTHON.resolve() and sys.prefix == sys.base_prefix:
        return subprocess.call([str(VENV_PYTHON), __file__, *sys.argv[1:]])
    parser = argparse.ArgumentParser(description="The Sprint Day 2 gate test: the light voice, by voice, on your own PC.")
    parser.add_argument("--step", type=int, choices=range(1, STEPS + 1), help="only this step")
    return Gate().run(parser.parse_args().step)


if __name__ == "__main__":
    sys.exit(main())
