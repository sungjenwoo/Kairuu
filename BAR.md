# The Kairu bar (Sprint Day 1: PC0 + PC1; Sprint Day 4: files, web, free-form orders)

A small dark bar at the top centre, over every app. You type an order, press Enter, and get one short line back. Guardian
decides every step: Low and Medium run, High waits for "yes" and your PIN on a card in the bar, Critical is refused, and an
unknown action is denied. The bar is its own program, so if it crashes, Guardian and running actions carry on.

Built per *Staged Implementation Plan v1.8* (section 4a, ADR-029) and the *App Master Plan v2.0*. How to try it: "The gate
test", below.

**Open the workspace (W2).** Type or say `open the workspace` in the bar: it opens the Kairu workspace, starting it if it
isn't running, the same as `kairu workspace` (WORKSPACE.md). It starts Kairu's own window and nothing else.

**Ember Glow (W2).** While Kairu works on an order, a thin red line of light with small embers drifting up shows under the
box; while it listens to you, it is blue; when there is no work, it is gone. The mic button is blue while on.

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
| `files.find` | Low, read-only | "find report", "find pdfs from today", "list my files" | Names in your work folder only; it never opens a file |
| `files.move` | Medium | "move a.txt to notes", "move *.pdf into pdfs" | Into a folder inside your work folder (made if missing); overwrites nothing; can be undone |
| `files.delete` | High | "delete a.txt", "delete the folder notes" | `yes` and your PIN; one file or folder to the Recycle Bin, never for good; "undo" brings it back |
| `files.write` | Medium | "make a file called notes.txt saying buy milk" | W2: a NEW text file (.txt .md .csv .json .html .css .xml .log .yaml) in your work folder; overwrites nothing; "undo" puts it in the Recycle Bin if you haven't changed it; its words stay out of the audit log (a hash only). `\n` in the words is a new line |
| `files.open` | Medium | "open notes.txt", "open the file report.pdf", "open the folder Reports" | W2: with its own app, through Explorer, inside your work folder only. Documents, pictures, sound, video, text and .zip only: a program, script or shortcut (.exe, .bat, .cmd, .ps1, .vbs, .js, .msi, .lnk, .url, .hta, a macro document, a name with no kind) is refused, so opening never runs code |
| `files.show` | Low | "show notes.txt in its folder", "open the folder of notes.txt" | W2: Explorer with it selected; any kind, since nothing is opened |
| `web.open` | Medium | "open github.com", "open youtube" | Only http and https, in Kairu's own browser profile; Kairu doesn't read the page |
| `web.search` | Medium | "google the weather in Hyderabad", "search ... on Google" | A Google search in Kairu's browser, after the privacy filter |
| `web.search_private` | High | (a search the filter calls personal) | `yes` and your PIN first; a secret is never searched |
| `task.wait` | Low, read-only | "wait 10 seconds" | 1 to 60 seconds, between the steps of a task |
| `brain.plan` | Low | (a free-form order about files or the web) | The free AI turns it into steps of the skills above; you see the plan first |
| `task.plan` | Low | (each plan you approve) | Keeps the plan and how you approved it, as a hash in the audit log, before any step runs |

**No Critical skill exists.** At load, a skill whose action is missing from `policy.yaml` or is Critical is refused, and a test
proves it. Bluetooth answers "not yet".

**A refusal is a refusal.** When a skill won't do what you asked (a name outside your work folder, a name that is taken, a
Store app it can't open), its reply starts with what it refused, and Guardian's audit log records the run as `refused`, not as a
normal finish. A skill that tried and could not is recorded as `failed`.

**Several orders in one line** run in order, one step each: "open Notepad and set volume to 20". If a step isn't done, the
ones after it don't run, and the line says so.

**Free-form orders (Sprint Day 4).** A PC order the rules don't know, about files, folders or the web ("put all the pdfs in
Kairu-files into a folder called pdfs"), goes to `brain.plan`: the free AI maps it to Kairu's known skills, and the bar shows
the plan before anything runs. You type `yes` to run it. If one step is High, the card asks once for `yes` and your PIN for the
whole plan, before any step runs; a plan with two High steps is refused whole (give them one at a time). Guardian still decides
every step. What a plan can never do, whatever the AI writes:

- **invent a skill:** only `files.find`, `files.move`, `files.rename`, `files.delete`, `files.write`, `files.open`, `files.show`
  (W2), `web.open`, `web.search`, the apps skills,
  volume, brightness, status, lock and `task.wait`. Anything else, a skill refused at load, a wrong detail or more than 8 steps
  makes the whole plan void, and nothing runs. Power, Wi-Fi, undo and the brain are never in a plan;
- **raise or lower a tier:** a step has no tier; Guardian decides it by `policy.yaml`, as for a typed order;
- **leave the work folder:** the file skills' own fence refuses it, as for a typed order.

**Every plan is kept before it runs.** After your answer and before its first step, Kairu asks Guardian for `task.plan`
(Low, private): the plan's steps and how you approved it (`yes`, or `yes+PIN` with Guardian's approval request id). The audit
log keeps a hash of that, like every private action, and `data/tasks.db` keeps a readable line with the same hash: when,
from where (`pc`), how you approved it, and the skills' names (never the plan's words). For a plan with a PIN, Guardian's own
`approval granted` row has that same request id. If the plan can't be kept, nothing runs.

The AI sees only your order, after the privacy filter: never a file name, a title or a page. An order with personal words is
not sent to be planned (say it as separate orders), and nor is one with a path, a `%variable%` or `&`. Other free-form orders,
such as "tidy my desktop", still get `I can't do that yet`. Everything else goes to `brain.ask`, as if typed in `kairu ask`:
its privacy filter, web research if that is on, and the same card for a personal question.

**"search X" on its own still asks the brain** (with research on, it reads the web and answers in the bar, as since R1). To
open Google itself, say "google X", "search X on Google", or "open Chrome and search X".

**Stop.** Ctrl+Alt+K, the red Stop, and typing `stop` or `Kairu, stop` in the bar (even while a task runs) all end the running
step within a second, and the rest of the task or plan never runs: between steps the core asks Guardian whether a stop came.
Measured in the tests: a plan ended 0.06 to 0.08 s after the stop.

## The work folder

`tasks.work_folder` in Guardian's `config.yaml`. By default a new, empty `Kairu-files` in your user folder, made on first use.
Guardian passes it to the file skills as a supplied argument, like `data_dir`, so a request can never set or change it. Only
you change it, by editing `config.yaml` and restarting Guardian; no Kairu action can. It does not reuse the folders Guardian's
monitors watch, because monitors never act.

**Refused before Guardian is asked.** For `files.delete`, `files.move`, `files.write`, `files.open` and `files.show` (and their steps in a plan), the task core checks
every name with this same fence before it asks Guardian anything, so a name outside the work folder is refused at once, with
no card and no PIN. That check only ever refuses; the skill's own fence, inside Guardian's action, still checks every name
again, so a request that skips the core is refused there. `files.rename` keeps Sprint Day 1's way: it is Medium (never a PIN),
reaches Guardian, and its refusal is recorded as `refused`.

**The fence.** The real path is resolved first, and anything outside the folder is refused: `..`, symlinks and junctions that
lead out, other drives. Names Windows would treat as something else (`CON`, a trailing dot) are refused too, and so is any
name with `:` in it, on every system. So names are relative to the work folder: "rename a.txt to b.txt", not a whole
`C:\...` path, which is refused even when it points inside. Nothing is overwritten. `files.read` and `files.summarize` use this same fence when their code is added.

## Kairu's own browser (Sprint Day 4, light version)

`web.open` and `web.search` use your installed Chrome, or Edge if there is no Chrome, found only in App Paths and their usual
folders. They start it with **Kairu's own profile folder**, `browser-profile` in Guardian's data folder (`--user-data-dir`), so
your own browser profile, bookmarks and sign-ins are never touched; that profile starts empty and keeps what you do in it.
The browser is started through a shortcut that Explorer opens, as `apps.open` starts apps: the browser's found path, Kairu's
profile and the address as separate arguments, never a shell or a typed command line. Through Explorer, because Guardian
ends everything an action itself started, and the page must stay open. Only `http` and `https` addresses: `file:`,
`javascript:`, `data:` and anything else are refused, and so is an address with spaces, quotes or a user name in it. Kairu
doesn't read the page.

**Searches pass the privacy filter first** (kairu/brain/privacy.py): public words go to Google at once; personal ones become
`web.search_private` (High), which waits for `yes` and your PIN, as `brain.send_private` does; a secret is never searched.
`web.search`'s own code reads the words again, so even a request that skips the bar can't search personal words at Medium.

## The Recycle Bin

`files.delete` never deletes for good: no such skill exists. Before it asks Windows (`SHFileOperationW` with "allow undo"),
it checks that the drive has a Bin that would take the item: a fixed drive, the Bin not switched off or set to delete at
once, the item not bigger than the Bin. If not, it refuses and nothing is deleted. Windows is also told to warn rather than
delete for good, as a last guard. "undo" reads the Bin's own record of the item and moves it back, as Explorer's Restore does,
through the same fence, overwriting nothing. If Windows can't restore it (the Bin was emptied, the name is taken, its folder
has gone), undo says so plainly. Tests use a pretend Bin; a Windows-only test puts its own file in your real Bin and takes it
straight back.

## How undo works

Each rename, move and delete is kept in `data/tasks.db` as names inside your work folder (a delete also keeps the Bin's
record name), with only the newest 20 kept. "undo" reverses the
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

## The Day 4 gate test (you, about 15 minutes, all typed)

Restart Guardian first, so it knows the new skills, then the bar. In your Guardian folder, with the charger in:

```
.venv-guardian\Scripts\python -m kairu guardian quit
.venv-guardian\Scripts\python -m kairu guardian run
.venv-guardian\Scripts\python -m kairu bar quit
.venv-guardian\Scripts\python -m kairu bar
.venv-guardian\Scripts\python tools\sprint_day4_gate.py
```

Eleven typed steps, each with a PASS or FAIL line, then a check of the audit log (its chain is whole, and none of the gate's
file names or search words is in it). It makes its own `gate-...` files in Kairu-files and takes away only those. Step 3
and 4 need your `yes` and PIN; step 8 you refuse; step 9 needs a free AI provider; step 10 asks you to press Ctrl+Alt+K
and then to leave Safe Mode with your PIN. `--step N` runs one again. The voice steps are a marked placeholder in the tool,
for after PR #16 merges; the phone's steps belong to the phone app.

## Not built yet, and known limits

- **Not tried for real:** `system.wifi`, `system.sleep`, `system.restart`, `system.shutdown`, `system.lock`. Tests ran them only on
  a pretend PC, because trying them would have cut your connection, locked your PC or restarted it. Gate step 6 refuses the restart.
- **Sleep on this PC.** It has Modern Standby, where Windows may refuse the usual sleep call; Kairu then turns the screen off,
  which leads to standby.
- **Apps installed as Store packages** with no shortcut or App Path, such as Camera, can't be opened yet.
- **Bringing a window to the front** can be refused by Windows when you are typing somewhere else.
- **Bluetooth and the phone** come on later days of the sprint. The voice came on Day 2 (VOICE.md): the bar has a mic button
  when voice is on. Kairu's browser is the light version: it opens pages and searches; reading or clicking pages is PC3
  and PC4, later.
- **Free-form plans** need a free AI provider (`kairu provider add groq`). Personal orders aren't planned yet.
- **The bar is plain Tkinter** (K-1), and it isn't scaled for high-DPI screens, so Windows scales it.

## Files

```
kairu/tasks/
  core.py     handle(order): understands an order, sends each step to Guardian, one short line back
  skills.py   the registry: each skill's action, executor and phrases; refuses Critical or unknown ones at load
  actions.py  the skills, as Guardian actions
  pc.py       the PC: Windows (ctypes, PowerShell scripts), a pretend PC for tests, "not on this system"
  fence.py    the work folder's fence; find and move
  plan.py     free-form orders: what the brain may use, how its plan is read, how it is shown
  recycle.py  the Recycle Bin: Windows' own, or a pretend one for the tests
  web.py      Kairu's own browser: addresses, the profile, the arguments
  store.py    data/tasks.db: replies until read, the undo log
kairu/bar/
  app.py      the window, Stop and the approval card
  hotkey.py   the show/hide key
  install.py  starting it at sign-in
tools/sprint_day1_gate.py   the Day 1 gate test, with pass and fail lines
tools/sprint_day4_gate.py   the Day 4 gate test: files, the browser, plans, a stop during a plan
```
