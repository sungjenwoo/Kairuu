"""tools/sprint_day2_gate.py: its checks, from audit rows; the spoken steps themselves are yours, on your PC."""

import importlib.util
import subprocess
import sys

from kairu.config import ROOT

spec = importlib.util.spec_from_file_location("sprint_day2_gate", ROOT / "tools" / "sprint_day2_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


def row(number, kind, action, decision="allow", **details):
    return {"id": number, "kind": kind, "action": action, "decision": decision, "details": details}


def test_both_steps_must_run_in_the_order_said():
    rows = [row(1, "check", "apps.open"), row(2, "run", "apps.open", "started"), row(3, "check", "system.volume"),
            row(4, "run", "system.volume", "started")]
    assert gate.in_order(rows, "apps.open", "system.volume")
    assert not gate.in_order(list(reversed(rows)), "apps.open", "system.volume")
    assert not gate.in_order(rows[:2], "apps.open", "system.volume")


def test_kairus_own_listening_and_speaking_are_not_orders():
    rows = [row(1, "check", "voice.speak"), row(2, "run", "voice.speak", "started"), row(3, "check", "voice.listen")]
    assert gate.orders_reaching_guardian(rows) == []
    assert gate.orders_reaching_guardian(rows + [row(4, "check", "apps.open")]) == ["apps.open"]


def test_an_answer_counts_as_spoken_only_when_voice_speak_ran_after_the_question():
    asked = [row(1, "check", "brain.ask"), row(2, "run", "brain.ask", "started")]
    assert not gate.spoken_after(asked, "brain.ask")
    assert gate.spoken_after(asked + [row(3, "run", "voice.speak", "started")], "brain.ask")
    assert not gate.spoken_after([row(1, "run", "voice.speak", "started"), *asked], "brain.ask")


def test_it_has_the_nine_steps_and_never_types_into_the_bar_or_hears_you_itself():
    assert all(hasattr(gate.Gate, f"step_{number}") for number in range(1, gate.STEPS + 1)) and gate.STEPS == 9
    code = (ROOT / "tools" / "sprint_day2_gate.py").read_text(encoding="utf-8")
    for word in ("SendInput", "keybd_event", "open_mic", "WaveIn", "yes_box", "pin_box", ".approve("):
        assert word not in code, word
    shown = subprocess.run([sys.executable, str(ROOT / "tools" / "sprint_day2_gate.py"), "--help"], cwd=ROOT, capture_output=True, text=True)
    assert "--step" in shown.stdout, shown.stderr
