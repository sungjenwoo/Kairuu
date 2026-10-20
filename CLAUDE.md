# kairu-spike-voice

This is a throwaway prototype, not Kairu. Nothing here is approved for Kairu Stage 1.

## Scope
- Push-to-talk voice in, free web search, local model answer, voice out, per-turn measurements. Nothing else.
- No actions on the PC, no file access outside this folder, no background running, no memory between sessions.

## Rules
- Everything must be free: no paid service, no API key, no account, no payment method. If a step needs one, stop and tell me.
- Work only inside this folder. Never read or change files outside it.
- Never add a Git remote and never push.
- Python 3.13, in .venv. Install packages only from PyPI, and tell me each package before installing it.
  (The build plan defaulted to 3.12 but said to use 3.13 if it was already installed; it was, on 21 Oct 2026.)
- Audio and model answers stay on this PC. Only the web search query may leave it, after I approve it.
- Ask me before any download: a model, a voice, or anything else.
- Keep each module small and readable; I am learning from this code.
- After each change, show me how to run it and what output to expect.
- If a step fails twice, stop and explain instead of trying workarounds.
