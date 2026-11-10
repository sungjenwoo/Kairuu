# The Kairu bar (Sprint Day 1: PC0 + PC1)

A small dark bar at the top centre, over every app. You type an order, press Enter, and get one short line back. Guardian
decides every step: Low and Medium run, High waits for "yes" and your PIN on a card in the bar, Critical is refused, and an
unknown action is denied. The bar is its own program, so if it crashes, Guardian and running actions carry on.

Built per *Staged Implementation Plan v1.8* (section 4a, ADR-029) and the *App Master Plan v2.0*. How to try it: "The gate
test", below.

## Start it

```
kairu bar                  start it and show it; Ctrl+Alt+Space shows and hides it
kairu bar quit             end it
kairu bar install          start it, hidden, when you sign in (Task Scheduler, normal rights)
kairu bar uninstall        stop starting it at sign-in
```

Restart Guardian after updating, so it knows the new skills: `kairu guardian quit`, then `kairu guardian run`.

**If another program holds Ctrl+Alt+Space,** the bar opens by itself and says so, because you could not find a hidden bar
otherwise. Some other programs use this key for themselves; on the PC this was built on, something already held it. Close
that program's shortcut, or choose another letter in `config.yaml`, then `kairu bar quit` and `kairu bar`:

```yaml
tasks:
  bar_key: Q     # Ctrl+Alt+Q; any letter but K. Ctrl+Alt+K stays Guardian's emergency stop, untouched
```

## In the bar

| Part | What it does |
| --- | --- |
| Text box | Enter sends the order; Esc hides the bar |
| Reply line | One short line. It grows only when an answer is longer |
| Red **Stop** | The same as `kairu stop`: every running action halts within a second, then Safe Mode until `kairu resume` |
| **–** | Hides the bar |
| Approval card | Opens inside the bar for a High step: the action, its details and tier, a `yes` box and a PIN box |

**The two boxes are filled only by your own keystrokes.** No code in Kairu writes into them or presses their buttons, and a test
reads the code to check. Your answer goes to Guardian, then the boxes are emptied. A card nobody answers ends as a refusal.

It says `Safe Mode` and refuses in Safe Mode, and `Guardian is not running` if Guardian is down.

## Skills and tiers

| Skill | Tier | Say | What it does |
| --- | --- | --- | --- |
| `apps.list_open` | Low, read-only | "what's open?" | The visible windows' apps and titles |
| `apps.open` | Low | "open Chrome" | Only an app found in your Start Menu shortcuts or App Paths; never a typed path or command line |
| `apps.arrange` | Low | "put Chrome on the left half", "maximize Chrome", "minimize ...", "bring ... to the front" | Moves that app's window |
| `apps.close` | Medium | "close Notepad" | Asks politely (WM_CLOSE). It never kills a program, so an app may ask you to save first |
| `files.rename` | Medium | "rename a.txt to b.txt" | Inside your work folder only; overwrites nothing; can be undone |
| `task.undo` | Medium | "undo" | Reverses the newest change and says what it undid |
| `system.volume` | Low | "volume 30", "volume up", "mute", "unmute" | 0 to 100 |
| `system.brightness` | Low | "brightness 50", "brightness down" | The built-in screen, 0 to 100 |
| `system.wifi` | Medium | "wifi off", "wifi on" | Turning it off warns first, and needs your `yes`: your phone can't reach the PC while it is off |
| `system.status` | Low, read-only | "how much RAM is free?", "battery" | Free RAM, battery, CPU, what uses the most memory |
| `system.lock` | Low | "lock" | Locks the PC |
| `system.sleep` | High | "sleep" | `yes` and your PIN |
| `system.restart` | High | "restart" | `yes` and your PIN; restarts 5 seconds later |
| `system.shutdown` | High | "shut down" | `yes` and your PIN; shuts down 5 seconds later |

**No Critical skill exists.** At load, a skill whose action is missing from `policy.yaml` or is Critical is refused, and a test
proves it. Bluetooth answers "not yet".

**A refusal is a refusal.** When a skill won't do what you asked (a name outside your work folder, a name that is taken, a
Store app it can't open), its reply starts with what it refused, and Guardian's audit log records the run as `refused`, not as a
normal finish. A skill that tried and could not is recorded as `failed`.

**Several orders in one line** run in order, one step each: "open Notepad and set volume to 20". If a step isn't done, the
ones after it don't run, and the line says so.

**Anything else.** A PC order the rules don't know, such as "tidy my desktop", gets `I can't do that yet` (free-form planning
comes later). Everything else goes to `brain.ask`, as if typed in `kairu ask`: its privacy filter, web research if that is on,
and the same card for a personal question.

## The work folder

`tasks.work_folder` in Guardian's `config.yaml`. By default a new, empty `Kairu-files` in your user folder, made on first use.
Guardian passes it to the file skills as a supplied argument, like `data_dir`, so a request can never set or change it. Only
you change it, by editing `config.yaml` and restarting Guardian; no Kairu action can. It does not reuse the folders Guardian's
monitors watch, because monitors never act.

**The fence.** The real path is resolved first, and anything outside the folder is refused: `..`, symlinks and junctions that
lead out, other drives. Names Windows would treat as something else (`CON`, a trailing dot) are refused too, and so is any
name with `:` in it, on every system. So names are relative to the work folder: "rename a.txt to b.txt", not a whole
`C:\...` path, which is refused even when it points inside. Nothing is overwritten. `files.read` and `files.summarize` use this same fence when their code is added.

## How undo works

Each rename is kept as two names inside your work folder, in `data/tasks.db`, with only the newest 20 kept. "undo" reverses the
newest, then the one before, and says what it undid. It goes through the same fence and overwrites nothing, so a changed
entry cannot lead outside, and if the old name is taken it says so. An entry that can't be undone is dropped, so the next undo
goes on to the one before.

## How the safety rules are kept

- **One task system for every way in.** `kairu/tasks/core.py`: `handle(order)` is what voice and the phone call later.
- **The core runs nothing itself.** Every step goes to Guardian with `GuardianClient.run`. `kairu/tasks/` and `kairu/bar/` hold no
  authority, and tests read their code to check.
- **Your words stay out of the audit log.** All the skills are `private: true`: their details are kept as a hash.
- **Titles, file names and page text are data.** A window's title is only shown. Closing and arranging go by the program's
  name, never its title, so a page titled "Notepad" cannot get Chrome closed.
- **An app you open stays open.** Guardian ends everything an action started when the action ends, so apps start through
  Explorer and belong to your desktop. A stop therefore ends Kairu's actions, not the apps you asked it to open.
- **Ctrl+Alt+K is untouched.** The bar holds another key, in another program.

## Measured while building (4 Nov 2026, the owner's PC, Windows 11, i5-1135G7, Python 3.12)

| Measure | Result |
| --- | --- |
| The bar's own program, with its starter process (limit 60 MB) | **48.0 MB** (45.8 MiB), at most, in 10 starts |
| Starting and ending the real bar | 10 of 10 |
| Stop in the bar during `kairu demo`, through a real Guardian | halted in 0.11 s |
| A real key press (Ctrl+Alt+Q, as Ctrl+Alt+Space is held on this PC) | opens and hides it |
| Through a private test Guardian with the real Windows layer | "what's open?", "how much RAM is free?", volume, brightness, open, arrange and close Notepad, one line of two orders, rename, undo: all worked; volume and brightness were set to what they already were |
| A rename of `C:\\Windows\\win.ini` | refused, file untouched |

The real Ctrl+Alt+Space, and real Chrome, come from your gate test.

## The gate test (you, about 10 minutes)

In your Guardian folder, with the bar running:

```
.venv-guardian\Scripts\python tools\sprint_day1_gate.py
```

It lists every skill with its tier, then walks you through 8 steps, checking Windows and the audit log, and prints a PASS or
FAIL line for each. `--step N` runs one again. You type the orders in the bar, and your own `yes` and PIN. It puts your volume
and brightness back afterwards. Please send me its output and `kairu audit show -n 80`.

It asks for one order at a time and waits until that order reaches Guardian, however long you take, reminding you each
minute. If you type an order into its own window instead of the bar, it says so at once, and that typing never becomes the
answer to one of its questions. (The first gate run, 6 Nov, failed steps 2 and 4 this way: one order went into the gate's
window, and the gate had stopped waiting for another before it was typed.)

## Not built yet, and known limits

- **Not tried for real:** `system.wifi`, `system.sleep`, `system.restart`, `system.shutdown`, `system.lock`. Tests ran them only on
  a pretend PC, because trying them would have cut your connection, locked your PC or restarted it. Gate step 6 refuses the restart.
- **Sleep on this PC.** It has Modern Standby, where Windows may refuse the usual sleep call; Kairu then turns the screen off,
  which leads to standby.
- **Apps installed as Store packages** with no shortcut or App Path, such as Camera, can't be opened yet.
- **Bringing a window to the front** can be refused by Windows when you are typing somewhere else.
- **Bluetooth, files beyond rename, the browser and the phone** come on later days of the sprint. The voice came on Day 2 (VOICE.md): the bar has a mic button when voice is on.
- **The bar is plain Tkinter** (K-1), and it isn't scaled for high-DPI screens, so Windows scales it.

## Files

```
kairu/tasks/
  core.py     handle(order): understands an order, sends each step to Guardian, one short line back
  skills.py   the registry: each skill's action, executor and phrases; refuses Critical or unknown ones at load
  actions.py  the skills, as Guardian actions
  pc.py       the PC: Windows (ctypes, PowerShell scripts), a pretend PC for tests, "not on this system"
  fence.py    the work folder's fence
  store.py    data/tasks.db: replies until read, the undo log
kairu/bar/
  app.py      the window, Stop and the approval card
  hotkey.py   the show/hide key
  install.py  starting it at sign-in
tools/sprint_day1_gate.py   the gate test, with pass and fail lines
```
