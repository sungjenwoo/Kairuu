# Kairu Clones: Main Kairu and its team (ADR-043, proposed)

A **Clone** is a full Kairu on a teammate's laptop. **Main Kairu** (the manager's PC) splits a project into tasks, hands
each Clone its orders, follows what each Clone says, hands the next task on when the ones it waits for are done, and shows
the manager one board with progress and the tasks that are slipping.

```
Main Kairu (manager)                         Clone (Ravi's laptop)                     Clone (Anu's laptop)
kairu team split "brief" --hours 6           its own Guardian, bar, PIN                its own Guardian, bar, PIN
kairu team start ──── order [K1.1.1] ──────▶ task core ─▶ Guardian decides each step
       ▲  board  ◀── "[K1.1.1 finished] …" ─ link.send                                ◀── same, for Anu's tasks
       └─ task 3 waits for 1 and 2, then goes to Anu ─────────────────────────────────▶
```

## How it is safe

- **Towards a Clone, Main Kairu is a paired device, exactly like your phone.** The Clone's owner pairs it at the Clone with
  `kairu device pair` and its 6-digit code. Every order is a D4 mission (`task.order`): a *request* that the Clone's own
  Guardian decides step by step. Low and Medium go; **High waits for "yes" and the PIN typed on that laptop**
  (`kairu link approve N` there); Critical is refused there as everywhere. Main Kairu can never approve anything on a Clone.
- **A Clone's words are data.** Its reports are kept in Main Kairu's `data/team.db` for the board, never handed to Guardian, to
  an AI or to another Clone. A report moves a task only when its tag names that Clone's running task and step.
- **The split is only words until you start it.** `team.split` uses the brain like a free-form plan: the same privacy filter
  (a secret is never sent, a brief with personal words is not sent), free providers only. The answer is read strictly
  (kairu/team/split.py): JSON only, at most 8 tasks of at most 4 short orders, only Clones you added, a task may wait only for
  earlier tasks, and no order may carry a PIN, a password or a "yes".
- `team.add` is High ("yes" and your PIN on Main Kairu), `team.run` and `team.remove` are Medium, `team.split` is Low.
- `kairu stop`, Ctrl+Alt+K and the tray's STOP end a running project with everything else. On a Clone, its own stop ends
  its part.
- The `kairu` command and the Guardian program still never load PyNaCl: Main Kairu's side uses kairu/link/testclient.py's
  standard-library crypto. Its keys for each Clone are in `data/team/<name>.json` (readable by you only).

## Set it up (about 5 minutes per Clone)

On the **Clone's laptop** (Kairu installed, Guardian running, `link.enabled: true` in its config.yaml):

```
kairu device pair
```

It shows a `kairu-pair:1:...` line and a 6-digit code (valid 10 minutes). On **Main Kairu**:

```
kairu team add Ravi-laptop "kairu-pair:1:..." 123456            yes and your PIN
kairu team add Anu-laptop  "kairu-pair:1:..." 654321 --share 2   Anu's laptop is stronger: twice the work
kairu team list
```

**One laptop only (for a demo):** Main Kairu can also be its own Clone: run `kairu device pair` in one PowerShell and
`kairu team add Me "kairu-pair:1:..." CODE` in another, on the same PC. Its orders then run in your own bar's task core.

## Run a project

```
kairu team split "Build a one-page website for Fresh Bakes: a homepage text, three menu items, research two competitor sites" --hours 4
kairu team show          the plan: each task, its Clone, its orders, what "done" means
kairu team start         the Clones get their orders
kairu team show          or the workspace's Clones page: it updates every 3 seconds
```

Each Clone does one order at a time. A task's next order goes when its last one finished; a task that waits for others
starts when they are done (the hand-off). A finished step whose words say it was refused or not done marks its task
**blocked**; `kairu team start` again tries it once more from that order. A run ends by itself when every task is done
(**done**) or nothing more can go on (**stuck**), and after 12 hours at most.

**Slipping.** The plan: from the start, each Clone does its tasks in order, each takes its minutes, and a task starts when
the ones it waits for are done. A task that isn't done is *slipping* when its planned end has passed, or when at its pace it
would end after the deadline. The project is *at risk* when the expected end is after the deadline.

## What the orders can be

The orders are the bar's own orders, the ones it already knows: open or close an app, type in an app, save in an app, make a
text file, open a file, google something, open a site, research or ask a question. A free-form order that needs a plan is
not run on a Clone (a plan needs a "yes" at that laptop's bar, which a request from another PC can't give); it comes back
as "Not done" and the task is blocked.

## The Clones test (you, about 15 minutes; one laptop is enough)

1. On the laptop: `kairu device pair`; in a second PowerShell: `kairu team add Me "<offer>" <code>` → yes + PIN → "Me is now a Clone".
2. `kairu team split "Make a short note about Hyderabad's best bakeries and open it" --hours 1` → a plan with 1–3 tasks for Me.
3. `kairu team start`, then open the workspace (`kairu workspace`) → **Clones** page: the tasks go ▶ working → ✓ done, the
   bar shows the steps as they run, and each task shows what the Clone last said.
4. Split something with a High step (e.g. "… then delete the note"): the step waits; `kairu link waiting` and
   `kairu link approve N` with yes + PIN on the Clone let it go on; refusing blocks the task.
5. `kairu stop` while a project runs: everything ends; `kairu resume`, `kairu team start` goes on.
6. With a second laptop: the same with `kairu team add Ravi ...` there, and watch the hand-off on the board.

## Files

| File | What |
| --- | --- |
| kairu/team/store.py | data/team.db: Clones, projects, tasks, what each Clone last said |
| kairu/team/split.py | the brain's instructions for a split, and the strict reading of its answer |
| kairu/team/peer.py | Main Kairu's side of the Link to one Clone (pair, send an order, read its news), the step tags |
| kairu/team/conduct.py | the actions team.add, team.remove, team.split, team.run (the Runner) |
| kairu/team/board.py | the team board: progress, slipping, at risk |
| kairu/team/commands.py | `kairu team ...` |
| kairu/tasks/remote.py | the Clone's side: takes the tag off an order and puts it back on its reports |
| kairu/workspace/page.html | the Clones page |
| tests_kairu/test_team.py | the split, the tags, the runner, the board, and an order over the stand-in Gate |

## Not built yet, and known limits

- The Clones talk through Main Kairu (the hub), not directly to each other.
- A Clone's own workspace doesn't show the team board yet; it shows the orders as they run in its bar.
- Plans (free-form orders) don't run on a Clone, as above.
- Main Kairu's keys for a Clone are a file readable by you only, not DPAPI-sealed yet (Link's own keys are).
