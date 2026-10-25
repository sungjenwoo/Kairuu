# Kairu Guardian core

Guardian is the only authority in Kairu (Architecture §10). This is its core: the policy, the
tiers, approvals with your PIN, the emergency stop, Safe Mode and the audit log. No AI model is
used anywhere in it: the same request always gets the same answer. Python 3.12, SQLite, and two
packages: PyYAML and argon2-cffi. Windows parts (Job Objects, DPAPI, the hotkey) use ctypes.

Kairu does not import the voice and research prototype, and `config.yaml` switches voice and
research off.

## Check everything on your PC: one command

In PowerShell, in the project folder:

```
py -3.12 tools\check_guardian.py
```

The first run makes a private environment in `.venv-guardian` and installs Kairu, PyYAML,
argon2-cffi and pytest into it (from PyPI). Then it runs every Guardian test and ends with a
summary like this:

```
  Result: PASSED   97 passed, 0 failed, 2 skipped
  Real Ctrl+Alt+K test: passed
  Stop timings:
    stop -> action, child and grandchild gone in 0.0xx s
    ...
  Full output: ...\guardian-check-report.txt
```

One test presses Ctrl+Alt+K for you, so do not type while it runs (about a minute). If anything
fails, send me `guardian-check-report.txt`. `py -3.12` needs Python 3.12 from python.org; if
`py` says 3.12 is not installed, install it and run the command again.

## Use it

After the check, the `kairu` command is in the private environment. In each new PowerShell
window, in the project folder, put it on the path first (this works without changing
PowerShell's script policy):

```
$env:Path = "$PWD\.venv-guardian\Scripts;" + $env:Path
kairu pin set
kairu status
```

| Command | What it does |
|---|---|
| `kairu status` | Normal or Safe Mode, PIN set or not, the policy, the voice and research switches, the audit log check |
| `kairu request ACTION [key=value ...]` | Asks Guardian about one action. High tier shows the details and asks for `yes` and your PIN. Nothing is run: there are no executors yet, apart from the demo |
| `kairu stop` | Emergency stop: every running Kairu action, and every program it started, ends within 1 second; then Safe Mode |
| Ctrl+Alt+K | The same stop, from any window, while `kairu hotkey` or `kairu demo` is running (Windows only) |
| `kairu resume` | Leaves Safe Mode after `yes` and your PIN |
| `kairu pin set` | Sets your PIN (at least 6 characters), or changes it (needs the current one) |
| `kairu audit verify` | Checks the hash chain and compares it with the anchor. Exit code 0 if all is well; 1 and what is wrong if not |
| `kairu audit reanchor` | After a problem you have looked into: accepts the audit log as it is now (`yes` and your PIN); the problem stays on record |
| `kairu audit show -n 20` | The newest audit rows |
| `kairu demo --seconds 60` | Runs a harmless counting action so you can try the stop and the hotkey |
| `kairu hotkey` | Holds Ctrl+Alt+K until you press Ctrl+C here |

## Test Ctrl+Alt+K by hand

1. Open PowerShell in the project folder and run `$env:Path = "$PWD\.venv-guardian\Scripts;" + $env:Path`.
2. Run `kairu status`. If it says Safe Mode, run `kairu resume` first (`yes`, then your PIN).
3. Run `kairu demo --seconds 120`. It prints `demo.count is running ...` and then
   `demo.count: 1 s`, `2 s`, ... once a second. It should also say
   `Press Ctrl+Alt+K anywhere ...`. If it says Ctrl+Alt+K is taken by another program, close
   that program (or use `kairu stop`), and tell me which program it was.
4. Click on a different window, for example Notepad or your browser, so PowerShell is not in front.
5. Press Ctrl+Alt+K once.
6. Look at PowerShell. The counting stops and it prints
   `Halted 0.xx s after the stop request. Kairu is now in Safe Mode`. The number should be under 1.
7. Run `kairu status`. It shows `mode: Safe Mode (emergency stop (Ctrl+Alt+K))`.
8. Run `kairu demo` again. It is refused: `Guardian refused demo.count: Safe Mode ...`.
9. Run `kairu resume`, type `yes`, then your PIN. `kairu status` shows `mode: normal` again.
10. Optional, the stop from another terminal: start `kairu demo --seconds 120` again, open a
    second PowerShell window in the same folder, run the same `$env:Path = ...` line there, then
    `kairu stop`. The first window prints `Halted ...` the same way.
11. Optional, to see that child programs end too: open Task Manager, Details tab, sort by name.
    While the demo runs you see its `python.exe` processes; after the stop they are gone.

## The rules

`policy.yaml` lists every action with a tier. Guardian applies these in order:

1. The policy could not be read, or the action is not in it: **deny**.
2. Critical: **deny**, always. There is no approval request, no PIN, no setting and no flag that unlocks it (D4).
3. The action belongs to a feature that is off in `config.yaml` (`voice.*`, `research.*`): **deny**.
4. Safe Mode is on and the action is not `read_only`: **deny**.
5. High: **needs_approval**.
6. Low and Medium: **allow**.

If a decision cannot be written to the audit log, the answer is deny.

**High tier.** You see the action, what it does and its details, then type `yes`, then your PIN
(not shown as you type). The approval is good once, for that action with exactly those details,
for 2 minutes. It is checked again just before the action runs (`authorize`), so a stop or
Safe Mode in between cancels it. Approvals live in memory only, so a restart drops them.

**PIN.** Only an Argon2id hash is stored (RFC 9106 low-memory profile: 3 passes, 64 MiB).
After 5 wrong PINs in a row Kairu enters Safe Mode and refuses every PIN for 60 seconds; each
further wrong PIN starts the 60 seconds again. The count survives a restart, and is written
before anything else, so it holds even if the audit log cannot be written.

**Emergency stop.** `kairu stop`, Ctrl+Alt+K and `Runner.stop()` all write one stop into
`guardian.db`, before anything else. Every running action runner reads it every 0.1 s, then ends
each action together with every program it started:

- **Windows:** each action runs inside its own Job Object, set to "kill on job close". Kairu
  creates the action's process suspended, puts it in the job, and only then lets it start, so
  it cannot start a child outside the job. Ending the job ends the whole family at once. If
  Kairu itself crashes, Windows closes the job and ends them too.
- **Linux:** each action starts a new session, so it and its children share one process group.
  The group is asked to end (SIGTERM), and killed (SIGKILL) 0.3 s later at most.

When an action ends by itself, anything it left running is ended too. After a stop, Kairu stays
in Safe Mode (read-only actions only) until you resume. The stop needs only the database, not
the policy or the PIN, so it works when they are broken.

**Audit log.** Every request and decision, every approval and refusal, every PIN set, change
and refused change, every stop, Safe Mode change, resume, re-anchor, and every action started,
finished or halted is one row in the `audit` table. Each row stores the hash of the row before
it; its own hash covers its id, its contents and that previous hash. The database refuses
UPDATE and DELETE on the table, so Kairu can only add rows. The PIN is never written to it.

**Audit anchor.** A separate file, `data/audit.anchor`, holds the number of rows and the newest
row's hash. It is rewritten in the same database transaction as every new row, atomically (a new
file is written and flushed to disk, then renamed over the old one), so the two always move
together. On Windows it is sealed with DPAPI for your Windows account; on Linux only you can read
or change it (permissions 600). Before rewriting it, Kairu compares the old anchor with the
database; anything wrong is kept inside the anchor as an alert, so the evidence is not lost when
Kairu carries on. `kairu audit verify` reports:

| What it says | What happened |
|---|---|
| `TAMPERED at row N` | a row inside the log was changed, inserted, removed or swapped |
| `newest rows deleted` | the anchor says there were more rows than there are now |
| `database file missing` | `guardian.db` is gone, but the anchor shows it existed |
| `anchor missing` | `audit.anchor` is gone (or was gone at some point) while the log has rows |
| `anchor tampered` | the anchor was edited, cannot be unsealed, or (Linux) other users can read or change it |
| `anchor and database do not match` | the anchor's newest row is not the database's: one of them was rewritten, or an older anchor was put back |

Kairu also refuses to start with a new, empty `guardian.db` while an anchor exists: that would
quietly reset Safe Mode, the PIN and the log. Running actions halt on their own if `guardian.db`
disappears, because they can no longer read the stop flag.

After you have looked into a problem, `kairu audit reanchor` accepts the log as it is now, with
`yes` and your PIN, and adds a row saying what was accepted. It refuses if rows inside the log
were changed: keep that file as it is, as evidence.

**Starting again.** To throw away all Guardian state (Safe Mode, PIN, audit log), delete both
`data\guardian.db` and `data\audit.anchor`. Kairu then starts as on its first run.

**What survives a restart:** Safe Mode and its reason, the stop count, the PIN hash, the
wrong-PIN count and lock, the audit log and its anchor. **What does not:** approval requests and approvals.

## Measured while building

Measured on 25 Oct 2026, Python 3.12. Windows: a GitHub Actions machine (Windows Server 2025,
the same Windows core as Windows 11 24H2), not your PC yet. Linux: the 4-CPU build machine.

| Measure | Windows | Linux |
|---|---|---|
| Tests (`tools/check_guardian.py`) | 97 passed, 2 skipped (Linux-only tests) | 97 passed, 2 skipped (Windows-only tests) |
| Real Ctrl+Alt+K press | passed | not available |
| Stop: action, child and grandchild all gone | 0.06 s | 0.01 s |
| Stop: a family that ignores the request to end | 0.08 s | 0.31 s (killed after the 0.3 s grace) |
| `kairu stop` in another terminal, whole family gone | 0.27 s | 0.41 s; 0.43 s at worst with all CPUs busy |
| `kairu stop` in another terminal, 3 actions | 0.27 s | 0.50 s; 0.55 s at worst with all CPUs busy |
| `kairu stop` while `kairu demo` runs | 0.03 s after the stop is written | 0.01 to 0.07 s |

Memory (Linux; Windows uses somewhat more per Python process):

| Measure | Peak |
|---|---|
| `kairu stop`, `kairu status`, `kairu audit verify` | 21 to 22 MiB each |
| Kairu with Guardian loaded, after 2,000 checks | 23 MiB |
| Checking or setting the PIN | +64 MiB for a moment (Argon2id), peak 87 MiB, back to 23 MiB after |
| Each running action's own process | 11 MiB |
| The whole test run (main process) | 101 MiB |

Each Guardian decision takes about 2 ms, including the anchor update and its flush to disk.

## Files

```
policy.yaml          every action and its tier
config.yaml          voice.enabled: false, research.enabled: false, where the policy, data and anchor are
kairu/
  guardian.py        check, approve, authorize, emergency_stop, resume
  policy.py          reads policy.yaml; refuses mistakes and duplicate actions; read-only once loaded
  config.py          reads config.yaml
  approval.py        the terminal prompt: details, "yes", PIN
  pin.py             Argon2id hash, wrong-PIN lock
  safemode.py        the stop count and Safe Mode, in guardian.db
  runner.py          runs authorized actions; halts them on a stop
  processes.py       keeps each action with its child programs: Job Object (Windows), process group (Linux)
  worker.py          the process one action runs in
  hotkey.py          Ctrl+Alt+K through the Windows RegisterHotKey function
  audit.py           the hash-chained log, its check against the anchor, reanchor
  anchor.py          the audit anchor: atomic writes, DPAPI on Windows, mode 600 on Linux
  store.py           guardian.db; moves the anchor with every audit row
  demo.py            the harmless counting action
  cli.py             the kairu command
tests_kairu/         the Guardian tests
tools/check_guardian.py   install, run all tests, print a short summary
.github/workflows/guardian.yml   the same check on Windows and Linux in GitHub Actions
data/                guardian.db and audit.anchor, created on first run; not in Git
```

## Not built yet, and known limits

- **Deleting both `guardian.db` and `audit.anchor`** (or the whole `data` folder) cannot be told
  apart from a first run. Neither can putting back an older copy of both files together. Keeping
  the anchor in another folder (`guardian.anchor` in `config.yaml`) makes this harder, not
  impossible. Catching it for sure needs a copy of the newest hash somewhere Kairu's own files
  cannot reach, such as another device; not built yet.
- **A program running as you can still forge the anchor.** DPAPI stops other Windows accounts
  and copies taken to another PC, but any program running under your own account can ask
  Windows to seal a new anchor. On Linux, anything running as you can rewrite the file. The
  same goes for the PIN: a program that can read `guardian.db` can try PINs against its hash
  without the 5-try limit. The PIN protects against someone using Kairu, not against malware
  already running as you.
- **A crash at the exact moment between writing the anchor and committing its row** makes
  `kairu audit verify` report one newest row deleted. Check the log with `kairu audit show`, then
  `kairu audit reanchor`.
- **On Linux, a program that starts its own new session** (`setsid`) leaves the action's process
  group and escapes the stop. Windows Job Objects do not have this gap. On Linux the action's
  programs also outlive Kairu if Kairu itself is killed; on Windows they end with it.
- **Guardian runs inside the Kairu process** as a library, sharing state through `guardian.db`.
  Architecture §10 wants it as its own process with its own store; that is a later step.
- **Ctrl+Alt+K works only on Windows**, and only while a Kairu process holding it is running.
- **No executors.** Only `demo.count` really runs. `kairu request` decides and approves but runs nothing.
- **No grants, sessions or devices yet** (plan-bound signed grants, AAL levels, per-device
  permissions): Stage 1a and later.
- **A forgotten PIN** cannot be reset without the old one; see "Starting again".
