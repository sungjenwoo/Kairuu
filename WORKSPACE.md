# The Kairu workspace (W1, Plan v1.9 section 4b, ADR-030)

One home window for everything Kairu does, inspired by Claude's own app. All your projects and missions are on the left,
the mission you have open is in the middle, and the steps that run and Guardian's approval card are beside it. The bar
stays the quick way in; the workspace is where the work lives.

It holds no authority. An order typed here goes to the same task core as the bar, so Guardian decides every step: Low
and Medium run, High waits for `yes` and your PIN on the card, Critical is refused, and an unknown action is denied.

## Start it

```
kairu workspace            start it and open its window (if it already runs: one more window)
kairu workspace quit       end it; Guardian and running actions carry on
kairu workspace status     is it running?
```

Guardian must be running for orders to run (`kairu guardian run`); without it, the window opens and says
`Guardian off`. The window is your installed Chrome or Edge as an app window, with a profile of its own
(`workspace-profile` in Guardian's data folder): never your own browser profile, and not the profile `web.open` uses.
With neither installed, your default browser opens it. `workspace.log` in Guardian's data folder says what went wrong
if it doesn't start.

## In the window

| Part | What it does |
| --- | --- |
| **New mission** | A fresh start. Type an order and press Enter; the mission takes its first words as its title |
| **Search** (Ctrl+K) | Finds missions by their title or anything said in them |
| **Projects** | Each project with its missions (the arrow opens it). **+ New** makes one. A project has a name, your own notes, and its missions; you can rename it, archive it or delete it (its missions stay, under Recent) |
| **Recent** | Your newest missions, in any project or none. A red dot shows the one that's running |
| **Guardian, Clones, Shadows, Devices** | Guardian's state, how it decides, and its monitors' open alerts and deadlines; what a Clone and a Shadow are (they do nothing yet); your paired phones |
| **Stop** (top right) | The same as `kairu stop` and Ctrl+Alt+K: every running action halts within a second, then Safe Mode until `kairu resume`. Typing `stop` or `Kairu, stop` does the same |
| Middle | Your orders, each finished step with a tick or a cross, and Kairu's short answer |
| **Progress** (right) | The steps of the order that runs, as they run |
| **The card** | Above the box you type in, when Guardian asks: the action, its details and tier, a `yes` box and, for High, a PIN box |
| **No project / In …** | Under the box you type in: which project a new mission goes in, or, in a mission, move it to another |

Kairu works on one order at a time, as in the bar. Another order while one runs gets "Kairu is still on the last order";
`stop` always works.

**The card's two boxes are filled only by your own typing.** The page's code only reads them and empties them, and never
presses their buttons; a test reads the code to check. Your answer goes to Guardian with `GuardianClient.approve`, as in
the bar, and then the server forgets it; it never keeps or shows what you typed. A card nobody answers in 110 seconds
ends as a refusal. The PIN box shows dots, and the browser isn't asked to remember it.

## What is kept, and where

Projects, missions and what was said in them are in `data/workspace.db` on this PC (readable by you only on Linux). They
never go into Guardian's audit log and are never sent anywhere. Deleting a mission deletes what was said in it. Nothing
in this file is a permission: Guardian never reads it.

## Who can talk to it

The server listens on 127.0.0.1 only, on a port picked at each start. Every API call must carry the key made for that
start, and its Host must be the server's own address, so no web page in any browser can reach it, even through a name
that points at 127.0.0.1. The key is in `workspace.json` in Guardian's data folder (yours only) and in the window's
address after the `#`, which never goes over the network; the page hides it from the address bar at once. The page has a
strict Content Security Policy (its own script and style only, nothing from the internet) and shows every name, order and
answer as plain text, never as markup.

It does not keep out a program that already runs as you, which could also type into the bar. That is why the PIN stays
Guardian's: a request with the key still can't approve anything without your PIN.

## Built with

The standard library only: `http.server` for the server, `sqlite3` for the store, and the browser Windows already has
for the window. No new dependency (no Tauri, Electron or pywebview). The task core gained an optional `progress` hook that
the workspace uses to show steps; it only hears, so it can never change what runs.

## Later in the app (not W1)

The Ember Glow bar (the bar's new look), files a mission made shown on the right, voice inside the workspace, Clones and
Shadows working, and opening the workspace by saying "Kairu, open the workspace".

## The gate test (W1)

On your PC, with Guardian running (`kairu guardian run`):

1. `kairu workspace`: the window opens and shows `Guardian on` at the bottom left.
2. **Projects → + New**: make "Gate test". It shows on the left. Rename it to "Gate test 2": the left side follows.
3. In the project, type `open Notepad and set volume to 20`: Notepad opens, the volume is 20, both steps show with a
   tick, and the mission shows under the project on the left.
4. Type `close Notepad` in the same mission: Notepad closes (if it asks to save, that's Notepad).
5. Type `restart`: the card opens. Press **Refuse**: "Not done: you refused it." and nothing restarts.
6. Press **Stop**: Guardian goes to Safe Mode (`Safe Mode` at the bottom left). Run `kairu resume`.
7. Close the window, then `kairu workspace` again: every project and message is still there.
8. In PowerShell, `curl.exe http://127.0.0.1:<port>/api/state` (the port is in `workspace.json`): it answers
   `401`, because it has no key.
9. `kairu workspace quit`, then `py -3.12 tools\check_guardian.py`: every test passes.
