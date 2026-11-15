# Kairu "Ask Anything": run it on your laptop

One page to try everything built for the Tenmin use case (14 Nov 2026): speak, think, research, browse, remember.
Each part has its own page with the full rules and gate test: RESEARCH.md, MEMORY.md, ASK.md, BAR.md, VOICE.md.

## 1. Get it

After you merge the pull request "Tenmin use case: everything in one branch", on your PC:

```
cd C:\Users\saitej\Kairu-guardian
git pull
py -3.12 -m pip install -e .
py -3.12 tools\check_guardian.py
```

Then restart Kairu (tray > Stop, then sign out and in, or start Guardian and the bar as you usually do).
`kairu status` should say `research: on`. If it says off: `research.enabled: true` in config.yaml.

## 2. Try it (type in the bar, or mic on and start with "Kairu, ...")

| Say | What you should see |
| --- | --- |
| who is the prime minister of India | A short answer, then one follow-up question (Tenmin) |
| what is the weather in Hyderabad today | A web search, then a short answer with sources |
| research deeply how solar panels work | 3 searches, then a short report with [1] [2] sources. "sources?" shows the links |
| remember that my exam is on 20 Nov | "Got it, I'll remember that. It stays on this PC." |
| when is my exam | "You told me: my exam is on 20 Nov." Nothing is sent anywhere |
| what do you remember / forget about my exam | The list / it is deleted |
| open chrome, then: on search bar type instagram, then: search | Omesh's hands: each order carries on in Chrome |
| open claude.ai | Kairu's own browser opens Claude. **Sign in yourself, once.** |
| ask Claude what is photosynthesis | Kairu types it into Claude, sends it, and shows "Claude says: ..." |
| read this page | The words of the page in the browser in front |

High steps (sending, personal words, anything risky) still show the card: type "yes" and your PIN. A spoken yes never counts.
**Ctrl+Alt+K** stops everything within a second.

## 3. Tell Claude what happened

For each line above: worked, or what it showed instead (a screenshot is best). These parts have **never run on Windows**
before; the most likely to need a fix are "ask Claude" and "read this page" (they read Chrome's page through Windows UI
Automation) and the timing of deep research.

## New on 14 Nov night: the voice and the talk history

```
kairu voice try --voices   # every voice says one line: pick the one you like (the new default is uk-jenny)
kairu voice try            # the four styles: warm (default), lively, calm, plain
```

Then, in the bar: ask two or three questions, and say "what did we talk about today", "what did I ask about tea",
"forget our talks". VOICE.md "How Kairu sounds" and MEMORY.md "Talk history" have the details.

## New on 15 Nov: Kokoro, the human-sounding voice

```
py -3.12 -m pip install -e .[kokoro]
py -3.12 -m kairu voice setup
py -3.12 -m kairu voice try --voices
```

Pick a voice, put `kokoro_voice: <name>` under `voice:` in config.yaml, restart Guardian. After Kairu asks its follow-up
question, just answer: it listens 8 seconds without "Kairu". VOICE.md "Kokoro" has the details.

## What is not built yet

- **A voice exactly like Tenmin's**: Kokoro is close, but Tenmin uses a bigger cloud voice; Kairu's stays on your PC.
- **Always listening from the moment the PC starts**: today the mic is off at every start until you switch it on; changing
  that rule is your decision.
- **"Ask Claude, then summarise it"**: an AI website's answer is shown to you, never passed to another AI.
- **Understanding meaning in memory**: "who is Anu" does not find "my sister's name is Anu".
