# Kairu — Staged Implementation Plan v1.5

Oct 29, 2026 · @saitej

> **Superseded on 30 Oct 2026 by *Kairu - Staged Implementation Plan v1.6* (ADR-026).** Kept for its
> history; v1.6 governs. The text below is unchanged.

> **This is Kairu's governing build plan.** v1.5 records the owner's Phase C decisions of 29 Oct 2026
> (ADR-025): Phase C is built as described in LINK.md, and waking a sleeping PC moves out of Phase C
> to when the home Gate exists. Everything else is as in v1.4 (plan lock, 28 Oct 2026), which stays in
> the repository, marked superseded. v1.3.7 stays for its detail (tests, technologies, device and
> security rules); where an older version and this one differ, **this version wins**.

## 1. Order of authority

When two documents disagree, the higher one wins:

1. **Accepted ADRs** in *Kairu - Architecture Decision Records* (ADR-013 onwards are the newest).
2. **This plan, v1.5** — order of work, status, gate tests.
3. **Kairu Master Plan v2.0** — what Kairu is and how each part works.
4. **System Architecture v1.1** and **Staged Implementation Plan v1.3.7** — detailed design and tests,
   where they do not conflict with 1–3.
5. **Master Vision & Behavioral Blueprint v0.1** — the original requirements.

**Plan lock rule.** From 28 Oct 2026 this plan changes only when the owner approves the change.
Every approved change gets a new version of this file (v1.5, v1.6 …) and, for a design decision,
a new ADR. Claude Code builds only phases and parts that this plan lists, and never merges to `main`.

## 2. What is really built (29 Oct 2026)

| Part | Status | Evidence |
| --- | --- | --- |
| Guardian core: risk tiers, deny by default, approvals with "yes" + PIN, Critical always blocked, emergency stop, Safe Mode, hash-chained audit log with anchor | **Verified** (tested on the owner's PC, merged) | PR #1; `GUARDIAN.md`; `tools/check_guardian.py` |
| Guardian as its own program: starts at sign-in, holds Ctrl+Alt+K, tray icon with Stop, sign-out/restart handling | **Verified** (hand-tested, merged 27 Oct) | PR #2; `GUARDIAN.md` |
| Phase A — plan lock: Master Plan v2.0, this plan, the decision register | **Done** (merged 28 Oct) | PR #6 |
| Phase J1 — Guardian monitors: Gmail (read-only) and deadlines | **Verified** (gate test on the owner's PC, merged 28 Oct) | PR #3; `PROTECTION.md` |
| Phase J2 — Guardian monitors: Downloads folder, devices, Windows Security | **Verified** (merged 28 Oct) | PR #4, PR #5; `PROTECTION.md` |
| Phase C — Kairu Gate & Link: Link messages, QR pairing, the Gate client (ntfy.sh), Mission Mode, the queue | **Built** (checks pass on the owner's PC and in CI; the gate test is next; not merged) | PR #7; `LINK.md`; ADR-025 |
| Research & speak prototype (voice in/out, web research) | **Prototype, paused** — worked, but slow on the current RAM; not part of `main`; Kairu does not import it | `research_voice/` notes |
| Everything else in section 4 | **Planned** | — |

CI runs the Guardian checks on every pull request (`.github/workflows/guardian.yml`).

## 3. What changed

| Version | Change | Why |
| --- | --- | --- |
| **v1.5** | Phase C's four built choices are accepted: old messages and the queue, Mission Mode off without a PIN, the two Guardian core changes, PyNaCl and segno | ADR-025 (owner, 29 Oct 2026) |
| **v1.5** | "Wake-up" leaves Phase C; **Wake a sleeping PC** waits for the home Gate (old phone at home) | ADR-025 (owner, 29 Oct 2026) |
| **v1.5** | Gate start option chosen: ntfy.sh (free limits checked 28 Oct 2026: 250 messages a day per IP, kept 12 hours) | Owner's Phase C brief; `LINK.md` |
| v1.4 | Stages 0–8 are replaced by **Phases A–K** in six stages (section 4); section 5 maps old to new | Master Plan v2.0, approved 27 Oct |
| v1.4 | Kairu becomes a family: Main Kairu (PC), Phone Guardian with its own small brain, Kairu Gate, Shadow | ADR-014 (amends ADR-000) |
| v1.4 | L0–L4 and the five planes are defined | ADR-015 (resolves D23) |
| v1.4 | Phase J was started early; J1 and J2 are done; J3 waits for the phone app | ADR-021 |
| v1.4 | The hackathon sprint is set aside (owner's exams) | ADR-022 |
| v1.4 | Guardian Part 4 (audit improvements) moves to Phase K | ADR-022 |
| v1.4 | "Laptop" in the Master Plan means the owner's one PC | Owner, 25 Oct |
| v1.4 | Status table rewritten: the v1.3.7 table said nothing was built, which is no longer true | Section 2 |

## 4. Build order — Phases A to K

Each stage ends with a gate test that must pass before the next stage starts. Sizes at about
2–3 hours a day: S ≈ 1 week, M ≈ 2–3 weeks, L ≈ 4–6 weeks.

| Stage | Phase | What gets built | Done when (gate test) | Size | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | **A** — Guardian program + plan lock | Guardian at sign-in, tray Stop, logs; Master Plan v2.0 approved; plan merged into the repo | Restart: Guardian starts by itself, Stop works, every action is logged; the plan merged into `main` | S | **Done** (PR #6) |
| 2 | **B** — Brain & AI routing | Model Gateway (L0–L4), free providers with automatic switching, privacy filter, usage display, Mission Card store with checkpoints | 20 test requests go to the right level; private test data never reaches the cloud without approval; a mission resumes after a forced restart | M | Planned |
| 2 | **C** — Kairu Gate & Link | Gate (start option: free encrypted relay, ntfy.sh), Kairu Link messages, QR pairing, Mission Mode switch, the Gate's queue | With the lid closed in Mission Mode, the PC receives a phone message and replies within seconds; a replayed old message is rejected | M | **Built (PR #7); gate test next** |
| 3 | **D** — Phone Guardian app (+ J3) | Android app: L0/L1/L3 brain, SMS, WhatsApp, apps, calls, research, policy pack, fingerprint approvals, memory sync; J3 phone notifications | With the PC off: a WhatsApp message, "open YouTube", a call and a research question all work; a Critical request is refused | L | Planned |
| 3 | **E** — Voice & Tenmin style | Wake word "Kairu", Tenmin persona, Explain Mode, research-and-speak loop, low-RAM voice | From across the room, "Kairu, who is the prime minister of India?" gets a short, correct spoken answer and one follow-up offer | M | Planned (prototype paused) |
| 4 | **F** — Presence, Kairu Call, face check | Presence engine, speak-or-call rules, Kairu Call, face check on phone and PC, fingerprint/PIN for High | At the PC Kairu speaks and never calls; away, the phone rings within a minute; someone else unlocking the phone gets Guest Mode | M | Planned |
| 4 | **G** — Builder powers | The Agency agent squad, coding engine behind the gateway, test ladder, Presenter and World Brief, deep research | From a one-paragraph idea Kairu builds a small website with login, passes its tests, deploys it free, makes 5 slides and explains them | L | Planned |
| 5 | **H** — Shadow Missions | Repo Mode first, then Shadow app and Guide Mode, Shadow Manager, folder fence, self-removal | Repo Mode PR accepted on a test project; Shadow app finishes a test project, refuses a file outside the folder, Stop works instantly, nothing left behind | L | Planned |
| 5 | **I** — Trip & long missions | Call-me request, mission by voice, OTP hand-off, page watching, grouped doubts, callbacks, confirmed submission | The "trip test" on a mock hackathon page | M | Planned |
| 6 | **J** — Guardian wider protection | J1 Gmail + deadlines, J2 folders/devices/Windows Security, J3 phone | A test phishing email, a deadline tomorrow and an unknown device each create a clear alert; nothing changes without approval | M | **J1, J2 done; J3 with D** |
| 6 | **K** — Hardening | Security tests of every part, speed, Guardian Part 4 (audit improvements), local models (L2) and better voice after the RAM upgrade, backups | Every earlier gate test passes again; answers are faster than before the upgrade | M | Planned (local AI needs RAM) |

**Wake a sleeping PC: with the home Gate (old phone at home).** Moved out of Phase C by ADR-025 (owner,
29 Oct 2026); it gets its phase when the home Gate is planned. Until then Mission Mode keeps the PC
awake while it charges, and messages wait in the Gate's queue.

### Order from now

1. **A** — done (plan lock, PR #6).
2. **C** — Gate & Link (connects the PC and the phone; every phone feature waits on it): built, gate test next.
3. **D** — Phone app, with J3.
4. **F** — Kairu Call, presence and face check.
5. **I** — a short trip mission (the whole "phone asks, PC calls, PC works, PC calls back" story).
6. Then **B, E, G, H** in that order, completing I.
7. **K** — after the RAM upgrade (16 GB or more).

B is pulled forward if C, D or I need the Model Gateway sooner; that is a plan change and needs approval.

### How every phase runs

1. Claude Chat writes the phase plan; the owner approves it and says **GO**.
2. Claude Code builds it on a branch in `sungjenwoo/Kairuu` and runs the checks.
3. The owner tests it on their own PC.
4. The owner merges it into `main`.
5. The progress chart is updated (with the four bars added by Master Plan v2.0: Gate & Link, Calls &
   presence, Shadow Missions, Trip & long missions).

## 5. Old stages → new phases

| v1.3.7 stage | Now |
| --- | --- |
| Stage 0 — setup and decisions | Done in practice: repository, CLAUDE.md rules, CI, Master Plan approval, the plan lock (Phase A) |
| Stage 1a — safe skeleton | Guardian core + Guardian program (done); grants and sessions come with B |
| Stage 1b — Kairu 0.1 text companion | B (Model Gateway, privacy filter, usage display) |
| Stage 2 — reliable single-device tasks | B (Mission Cards) and G |
| Stage 2.5 — secure remote access | C (Gate, Link, pairing) |
| Stage 3 — memory and RecallOps | B (Mission Cards, checkpoints) and D (memory sync); RecallOps detail in K |
| Stage 4 — voice | E |
| Stage 5 — Auto Mode | I (long missions) |
| Stage 6 — device expansion | D (phone); the laptop is the PC, so no second computer |
| Stage 7 — recognition, proactive help, Guardian monitors | F (face check), J (monitors) |
| Stage 8 — performance | K |

Tests from v1.3.7 (T-numbers, G-numbers) still apply to the phase that now holds their feature.

## 6. Rules that do not change

- Guardian is the only authority. Monitors watch and report; they never act, approve or change rules.
- Low and Medium go ahead within scope; High needs "yes" + PIN (later: fingerprint on the phone);
  Critical is always blocked, with no approval path on any device.
- Secrets and sensitive data stay local; other private data goes to cloud AI only after approval.
- Free to run: no paid Claude API, free-only calls, no hidden limits, no spending cap unless set.
- Low RAM for now: RAM-heavy parts wait for the upgrade.
- Two brains: Reasoning & Decision separate from Orchestration.

## 7. Open decisions

| Decision | Status | Needed by |
| --- | --- | --- |
| D1c — what happens to repositories `kairu` and `kairu-claude` | Open; any archiving needs separate approval | Any time |
| D18 — disk-encryption method | Open; meanwhile Phase C seals the PC's pairing keys with DPAPI, as its brief asked (LINK.md) | Before C stores pairing keys |
| D26 — audit-log retention after memory deletion | Open; interim rule: hashes only, never content | Phase B |
| D27 — The Agency personas | Recorded as runtime agents under Guardian by the Master Plan approval; owner to confirm (ADR-012, ADR-016) | Phase G |
| Gate start option (which free relay) | **Chosen: ntfy.sh** (section 3); a home ntfy server can replace it (`link.relay`) | Done |
| Free cloud providers | Chosen in Phase B after checking current free limits | Phase B |
| Phone offline model (about 1–3B, compressed) | Chosen in Phase D after testing on the phone | Phase D |
| Wake a sleeping PC | With the home Gate (old phone at home), ADR-025 | When the home Gate is planned |
