# Kairu — Pending Tasks: check results

21 Oct 2026 · checked by Claude Code against the spike folder, the Kairu documents, your PC and your GitHub account (read-only)

This checks *Kairu — Pending Tasks and What's Next* (21 Oct 2026): what it got wrong, what it left out, and what is now done. Nothing in Kairu's records, repositories or settings was changed. Stage 0 is still not authorized.

## 1. Corrections to the document

| Where | The document says | What is true | Evidence |
|---|---|---|---|
| Where things stand | "the off-Windows tests pass (24 of 24)" | 30 of 30 tests pass **on Windows** (Python 3.13), and also on Python 3.14 | `python -m pytest -q` in the spike folder |
| Where things stand | "only M0 is committed" | Now M0, M1–M5 and one fix are committed locally; still no remote | `git log`: `d61a900` M0, `29c5e46` M1–M5, `5b74808` digits fix |
| Where things stand | "Ollama is not set up" | Installed and both models pulled (section 3) | `python -m spike.check` |
| Next table, rows 2 and 4 | Expected effects | Partly wrong for this PC (section 4) | Benchmark of both models |
| Item 2, D-P5 | "Decided 20 Oct 2026" | No written record of that decision exists. The Package (20 Oct) and the Reconciliation Report (WP1) still list D-P5 as open | Search of every .md, .docx and .xlsx in the KAIRU folder |
| BK-1 | Six choices, BK-a to BK-f | The document is right; the **Package's** decision register (section D) is stale and says "BK-a to BK-e" | Package lines 382 vs 541 and 769 |

## 2. What the document left out

### 2.1 Kairu v0.2 exists on this PC (affects MD-02d, D23, D1b)

The G1 record (MD-02d), the Package (section B) and the Plan (D23, conflict 10) all say Kairu v0.2 material was never found, and that the terms "five-plane", "Control Plane", "L0–L4 routing" and "OpenJarvis foundation" have no source.

Your Downloads folder holds **`KAIRU-Master-Architecture-v0.2-Integrated.docx`** (774 KB, 8 Oct 2026), titled "KAIRU — Master Architecture, Transformation & Build Plan | Integrated v0.2". There are four byte-identical copies: the file plus "(1)", "(2)" and "(3)". Its section 1 defines "five separable planes" (Experience, Cognition, Execution, Control, …). It uses "Control Plane" 12 times, the L0–L4 levels 10 times, "Safety Controller" 18 times and OpenJarvis 52 times. Its section 4 inspects OpenJarvis and RecallOps as foundations. This looks like the missing source.

Other Kairu files in Downloads, outside the KAIRU folder (names and dates only; not opened):

| File | Date |
|---|---|
| KAIRU_ARCHITECTURE_MASTER.md | 26 Sep 2026 |
| KAIRU_MASTER_PROJECT_BLUEPRINT.md | 26 Sep 2026 |
| KAIRU_Target_Architecture.pdf | 27 Sep 2026 |
| Kairu_Overall_Architecture.docx | 27 Sep 2026 |
| Kairu — High-Level Model & System Architecture.docx | 5 Oct 2026 |
| kairu-high-level-architecture.png | 5 Oct 2026 |
| Kairu — High-Level Model & System Architecture.md | 8 Oct 2026 |
| KAIRU-Master-Architecture-v0.2-Integrated.docx (×4) | 8 Oct 2026 |
| Kairu%20Goal%201%20-%20Architecture%20Readiness%20Plan%20rev%201.1.md | 19 Oct 2026 |

**Your decisions:** D1b now has a concrete answer to give (these files exist; keep or not). MD-02d's "unavailable" should be corrected, and the D23 record can cite v0.2 as the terms' source, though ADR-001 and ADR-002 already settled the terms.

### 2.2 Three more Kairu-related repositories on GitHub (affects D1, D1c, RC-06, the watch list)

D1 and RC-06 cover only `Kairuu`, `kairu` and `kairu-claude`. Your account also has:

| Repository | What it is | Visibility |
|---|---|---|
| `RecallOps-ai-studio` | Your own TypeScript app, 67 KB, last commit 28 Sep 2026; named in v0.2 as a foundation | Public |
| `RecallOps-manus` | Fork of tanveerpasha6381-hub/RecallOps-manus | Public |
| `OpenJarvis` | Fork of open-jarvis/OpenJarvis, with no changes of yours (0 commits ahead, 76 behind) | Public |

`RecallOps-ai-studio` has no committed secrets: `.env.example` holds placeholders only, and there is no `.env`, key or credential file in its tree. **Your decision:** whether D1c should also cover these three (archive, leave, or make private). The watch list's "Kairuu is public" applies to them too.

### 2.3 RC-08 no longer needs an installer or admin rights

The Package (section I) lists "Git and Python on your PC: not inspected", so RC-08 and Stage 0 step 9 plan to install both from official installers with administrator rights. They are now inspected: **Git 2.55.0, Python 3.13.14 and Python 3.14.6 are already installed**, the 3.14 install through the Python install manager (`py -3.14`). RC-08 shrinks to creating the project venv with pytest, Hypothesis, coverage, ruff and mypy, with no installer and no admin rights.

### 2.4 Spike checks the "Now" list skipped

The build plan's own milestone checks are missing from the seven tasks:

- **M1:** listen to both voices (`--backend piper` and `--backend windows`) and pick one by ear.
- **M3:** 10 typed questions, using **both** models at least once, marking wrong or out-of-date answers. The document says to pull one model; M3 needs both.
- **M4:** test Esc with a real key press while it speaks. During the build it was simulated in code (0.12 s).
- **M2 fallback:** if fewer than 8 of 10 phrases are right, `small.en` is a further 485 MB download, which the spike asks about first.
- **Ollama's own network use:** the Ollama app checks ollama.com for updates by itself. That is not part of any spike turn and carries no question, but the report's "what left the PC" should name it.

## 3. Found out and solved

| Item | Result |
|---|---|
| Task 1, commit M1–M5 | Done: local commit `29c5e46`, then the fix in section 4 as `5b74808`; no remote |
| D3, voice libraries on Python 3.14 | **Tested.** A throwaway Python 3.14.6 venv installed every spike package, with the same versions as 3.13, without errors. All 30 tests passed. Speed matched 3.13: Piper 0.28 s vs 0.32 s; Whisper 1.01 s vs 0.97 s. The venv was then deleted. The libraries do **not** lag on 3.14, so the "3.13 if the spike shows the voice libraries lag" fallback in item 9 is not needed. OpenJarvis (3.10–3.13 only) is still the one known 3.14 gap (ADR-002) |
| RD-03, account ownership | **Evidence found.** The gh CLI on this PC is signed in as `sungjenwoo`, which has **admin** rights on `Kairuu`, `kairu` and `kairu-claude`, all owned by that user account. The confirmation is still yours |
| Watch list, Kairuu public | **Confirmed 21 Oct 2026:** `Kairuu`, `kairu` and `kairu-claude` were public and empty. Later that day, on your instruction, `Kairuu` was made **private** (RC-01) before anything was pushed. Signed-out visits now return 404. `kairu` and `kairu-claude` are still public and empty |
| Watch list, OpenJarvis folder | Confirmed: `Downloads\OpenJarvis-main` exists, plus `OpenJarvis-main (2)` and two zip files. This session runs in `Downloads\KAIRU`, which has no CLAUDE.md |
| RD-10, GitHub plan | **Could not read it.** GitHub only returns the plan name to a token with the `user` scope; this PC's gh token has `repo`, `workflow`, `read:org` and `gist`. Widening the token was not done. Check github.com/settings/billing yourself. The account already has private repositories, as expected on Free |
| D18, disk encryption | **Hardware checked.** TPM 2.0 is present and ready, and Modern Standby is available. These are the requirements for Windows 11 Home's built-in Device encryption (Home has no full BitLocker management). Whether it is on now needs admin rights to read: see Settings → Privacy & security → Device encryption |
| Task 2, install Ollama | Done, with your go-ahead: Ollama 0.40.6 from the official release (ollama.com/download redirects there). SHA-256 matched the release's checksum file, the Authenticode signature is valid (Ollama Inc., DigiCert), and it is installed per-user in `AppData\Local\Programs\Ollama` with no admin rights |
| Task 3, pull a model | Done for **both** models, as M3 needs: `llama3.2:3b` (2.0 GB) and `gemma3:4b` (3.4 GB) |
| Task 4, run M0 again | Done: `python -m spike.check` reports "Ollama installed … running 0.40.6" |
| M3 end to end | Works. "How tall is Mount Everest in metres?" got a correct answer (8,848.86 m, announced by Nepal and China in December 2020) with sources kept off the spoken text. First model load took 14.3 s (once per session); writing the answer took 27.8 s |

## 4. First model measurements, and what they change in the "Next" table

These are build-time measurements on 5 neutral test questions, not your 20 turns. Each question was searched once, and both models answered from the same evidence, warm, on the CPU.

| | llama3.2:3b | gemma3:4b |
|---|---|---|
| Model stage, median / worst | 30.9 s / 42.7 s | 43.8 s / 66.4 s |
| Share spent reading the evidence | 76 % | 70 % |
| Reading / writing speed (tokens a second) | 58 / 5.8 | 47 / 5.2 |
| Search plus reading pages (shared) | median 2.8 s | |
| First model load in a session | 14.3 s | |

Adding about 1.0 s for transcription and 0.2 s for the voice, **time to first audio is about 35 s with llama3.2:3b**, three times the proposed 12 s target, and the quick-question target of 4 s is out of reach while every question searches. Ollama ran at "100% CPU": the Iris Xe graphics are not used.

What this means for the table in "Next — spike improvements":

| Row | The document expects | The measurements say |
|---|---|---|
| 1, shorter page text | Less for the model to read | Right, and it hits the biggest cost. Two pages make a prompt of about 2,000 tokens, about 34 s just to read |
| 2, stream the first sentence | First audio arrives sooner | Only by part of the writing time (3 to 17 s); reading, 70 to 76 % of model time, still comes first |
| 4, snippets only | Trigger: "search stage is the slowest" | Search is only 2.8 s. Snippets only mainly cuts the **model's** reading: 550 to 830 tokens and 14 to 22 s with llama3.2:3b, when no page was read. Its trigger should be "model stage is the slowest" |
| Missing | — | Running the model on the Iris Xe graphics (Ollama's Vulkan support, where available) is untested here. It is the only option that would speed up reading itself. It changes Ollama's settings, so it is your call |

Answer quality, for your judgment (sources were the top web results):

- Both models named Canberra as the capital, 7 October 2024 for Python 3.13 and Everest's 2020 height correctly.
- 2026 FIFA World Cup: both said Spain beat Argentina 1–0 after extra time on 19 July 2026, matching their sources. I cannot check it beyond those sources. gemma3:4b added a claim that Spain won the Golden Boot, Golden Ball and Golden Glove, which the evidence did not clearly support.
- gemma3:4b said Canberra is the capital "alongside Sydney and Melbourne", which is wrong.
- **A bug the measurements found and I fixed:** told to write numbers as spoken words, llama3.2:3b said Everest is "eight thousand eight hundred eighty-eight point eighty-six" metres, which is 8,888.86 and wrong. Piper reads digits correctly (Whisper heard "8,848.86" back exactly), so the prompt now keeps digits and starts with the answer itself. Re-tested: both models say 8,848.86. Committed locally as `5b74808` and noted in the spike README.

One unexplained result: one test run under heavy load (right after the benchmark) reported 1 failure of 30. Nine later runs, including two with gemma3:4b loaded in memory, all passed, and the failing test's name was not captured. Treat it as possibly flaky until it shows again.

## 5. Still yours

1. Run M1, M2 and M4 by ear and by voice (section 2.4), then 20 or more rated turns with `python -m spike.main --rate`. For M3, the 10 answers in section 4 (5 questions × 2 models) are ready for you to mark, or type your own 10.
2. Write REPORT.md from `python -m spike.report` and your notes.
3. Correct MD-02d and answer D1b using section 2.1.
4. Record the D-P5 decision in your own words.
5. Decide whether D1c covers the three extra repositories (section 2.2).
6. Read your GitHub plan for RD-10, and check Device encryption for D18 when Stage 1b comes.
