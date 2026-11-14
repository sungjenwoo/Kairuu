# Kairu "Ask Anything": speak, think, research, browse, remember (proposal, 14 Nov 2026)

**Status: a proposal for the owner.** It changes nothing in the plan or the ADR register. Stage R2 below is built on the
owner's GO of 14 Nov; each later stage needs its own GO, as every phase does.

## What the owner asked for (14 Nov 2026)

"Tenmin-like speak + browser agent (it answers every question I ask) + think + research + answers everything + a complete
useful brain." Choices made the same day:

| Question | Owner's choice |
| --- | --- |
| The browser agent | **Both**: Kairu's own browser reads, clicks and types on pages; and it can ask AI websites (Claude and others) when told to |
| Research depth | **Quick by default, deep on request** |
| Memory | **Yes, remember**: past talks and facts about the owner, on the PC only |
| Voice | "Build the top model" (whether the RAM upgrade is done was not said: see Open questions) |

## What Kairu already does (on `main`)

Hears "Kairu" and spoken orders (Whisper, offline), answers aloud in Tenmin's way (Piper), answers any question through free
cloud AI behind the privacy filter, searches the web and reads the top 3 pages, follows one follow-up, opens pages and
searches in its own browser profile, and runs PC, file and web skills through Guardian.

## Stages

| Stage | What it adds | Guardian | Size | Status |
| --- | --- | --- | --- | --- |
| **R2 Deep research** | "research deeply X": 3 searches, up to 9 pages, a report with numbered sources | No new action | S | **Built** (branch `deep-research`, RESEARCH.md); the owner's gate test is next |
| **M1 Memory** | Kairu remembers what the owner tells it ("remember that ...", "what do you remember", "forget ...") in `data/memory.db` on the PC, and answers "what is my ..." from it with no AI | New actions `memory.remember` (Low), `memory.forget` (Medium); hashes only in the audit log | M | **Built** (branch `memory-m1`, MEMORY.md; the owner chose option (a), 14 Nov); the owner's gate test is next |
| **M2 Talk history** | Kairu keeps the last talks on the PC, so "what did I ask yesterday" works | To decide | S | Proposed |
| **PC3 Browser eyes** | Kairu reads the page that is open in its own browser (text only), so "what does this page say" and research on script-built pages work | New Medium action `web.read_page`; page text is quoted data | M | Proposed |
| **PC4 Browser hands** | Click, type and scroll in Kairu's own browser, one step at a time, each shown before it runs | New actions: Medium for click and scroll, High for typing into a form or pressing a submit button | L | Proposed |
| **A1 Ask an AI website** | "ask Claude ..." opens the site in Kairu's own browser, types the question and reads the answer back | Uses PC3 and PC4; sending is High the first time for each site | M | Proposed, with the questions below |
| **E Top voice** | The expressive Tenmin-like voice, always listening for "Kairu", your-voice-only check, barge-in | As planned in Phase E | L | Waits for the RAM upgrade (plan, Phase E/K) |

Suggested order: R2, M1, PC3, PC4, A1, then E when the RAM is in.

## Decisions each stage needs from the owner

**M1 Memory.** Facts about the owner are personal data, and the standing rule is that personal data goes to a cloud AI only
after "yes" and the PIN. So either (a) memory answers on the PC only: questions about what Kairu remembers are answered by
rules with no AI, and memory is never added to a cloud question; or (b) the owner approves, once, a list of memory lines that
may go with cloud questions. (a) is safe and simple but less smart; (b) needs an ADR that changes ADR-005's rule. Recommended:
(a) first, then (b) with a local model after the RAM upgrade, when nothing has to leave the PC.

**PC4 and A1.** Kairu's browser profile starts empty, so an AI website needs the owner to sign in there once, by hand. Kairu
never types a password, an OTP or a CAPTCHA. Two things to know before a GO for A1:
- Some AI websites' terms do not allow automated use, and they may block or close an account that is driven by a program.
  The owner should read the terms of each site first. The free API providers Kairu already uses (Groq, Cloudflare) answer the
  same questions without that risk.
- A question typed into another AI's website leaves the PC, so it passes the privacy filter first, like any cloud question.

**E Top voice.** It needs about 16 GB of RAM (plan, Phase K). Until then the light voice stays.

## Open questions

1. Is the RAM upgrade done? If yes, stage E can be planned now.
2. For M1: (a) or (b) above?
3. For A1: which AI websites, and has the owner read their terms?
4. The teammate's branch `task-handling-hands` already has Kairu's hands (PC4, first part): `screen.read`, `screen.type`,
   `screen.press`, `screen.click` and `screen.confirm` in an app's window, Chrome included, each a Guardian action. So PC3,
   PC4 and A1 are not built a second way here: they are built **on that branch once it is merged**. On top of it, "ask
   Claude ..." is `web.open` the site, `screen.type` the question, `screen.confirm` to send it (High: "yes" and the PIN),
   then a page-text read for the answer, which is the one part still missing (PC3).
