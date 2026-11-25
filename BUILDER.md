# The Builder: Builder powers, Forge and Five Paths

ADR-050 (proposed). Kairu builds things, learns skills it doesn't have, and tries a big task five ways. Gemini thinks first
(`brain.build_providers` in config.yaml). Guardian still decides every step: the AI only writes drafts.

## Try it (the bar, or say it)

| You say | What happens |
|---|---|
| `build a website for Fresh Bakes, a bakery in Hyderabad` | Gemini writes the site. You see the files, type "yes", it is made in a new folder in your work folder and opens in your browser |
| `make a web app: a tip calculator` | The same for an app that runs in the browser |
| `make slides about Kairu for the Buildathon` | A slide deck (arrow keys to move), opened in the browser |
| `build a python app that converts temperatures` | A small Python program and its unittest tests. The tests run only after "yes" and your PIN, because an AI wrote the code |
| `test temperature-converter` (or `test the build`) | Run that program's tests again (yes + PIN) |
| `learn to make a study folder for physics` | Forge writes a skill, Guardian gives each step its tier, five dry runs on a stand-in laptop, then "yes" + PIN to keep it |
| `forge it` | Learn the last order Kairu said it can't do yet (within 10 minutes) |
| `make a study folder for biology` | Use the skill you kept: its plan is shown, and runs after your "yes" |
| `what skills have you learned` / `forget the skill make a study folder` | List them, or forget one (Medium) |
| `try five ways to put my pdfs in one folder, done when every pdf is in pdfs` | Five plans, rule checks, a judge's scores, best first. Nothing runs yet |
| `run path 2` / `run the best path` | Only that plan, shown and run like any plan (within 30 minutes) |
| `keep path 2 as a skill` / `learn the best path` | Forge, seeded with that plan and the other paths' lessons: the same rule checks, five dry runs, then "yes" + PIN |
| `share the skill make a study folder with the clones` (or `... with Ravi`) | forge.share (Medium): the kept skill goes to your Clones through Kairu Link |
| On a Clone: `what skills were shared` | The skills Main Kairu shared with this laptop, waiting. Nothing runs |
| On a Clone: `learn the shared skill make a study folder` (or `... 1`) | This laptop's Guardian checks every step, five dry runs here, then "yes" + THIS laptop's PIN |

The Builder's orders work at a PC's own bar or workspace only (source "pc"): a phone's order, or Main Kairu's order to a Clone,
never builds, forges, shares, picks a path or keeps a shared skill there. The workspace's **Builder** page shows what
data/builder.db holds (read only).

## How it works

```
your order ─► a Builder order? (kairu/build/conduct.py)
   build ...      build.draft (Low) ─► Gemini writes files ─► read strictly ─► data/builder.db (a draft)
                  ─► you see the files ─► "yes" ─► build.write (Medium): exactly those files (same sha256), a NEW folder
                  ─► files.open index.html (Low)            or, for Python: build.test (High: yes + PIN)
   learn to ...   forge.draft (Low) ─► a recipe of KNOWN skills ─► Guardian decides every step (Critical: no skill)
                  ─► forge.test (Low): 5 dry runs on a stand-in laptop ─► 5 of 5? ─► forge.save (High: yes + PIN)
   try five ways  paths.draft (Low) ─► 5 plans + a judge ─► rule checks (Guardian, the fence) ─► best first ─► you pick
   run path N     that plan ─► shown ─► "yes" ─► Guardian decides each step as it runs
   keep path N    forge.draft with a seed (that plan + lessons) ─► the same as "learn to ..." from here on
   share skill    forge.share (Medium) ─► one sealed D4 mission per Clone, "[Kskill] <packed recipe>"
   (on a Clone)   task.order ─► kairu/tasks/remote.py ─► forge.offered (Low): read strictly, only from "Main Kairu", kept to show
                  "learn the shared skill X" ─► Guardian decides every step ─► forge.test ─► forge.save (High: THIS laptop's PIN)
```

## The rules it keeps

- **The AI only writes drafts.** Every step that changes something is a Guardian action with its own tier. A draft is made,
  tried or kept only with the sha256 of exactly what you were shown; a draft changed in data/builder.db is refused.
- **Builds stay in their own new folder** in your work folder, never over anything (the fence and `open(..., "xb")`). File
  kinds: .html .css .js .svg .json .md .txt for pages; .py .md .txt .json .csv for Python.
- **A built page never reaches the network by itself.** No remote script, style, picture or frame, no fetch,
  XMLHttpRequest, WebSocket, beacon, eval, `new Function`, cookies or redirects. A link you click (`<a href="https://...">`)
  is fine. Pictures are shapes, gradients and emoji.
- **Built Python stays in its folder.** Only the standard modules in `kairu/build/make.py` IMPORTS and its own files; no
  open(), eval, exec, getattr, os, sys, subprocess, socket, urllib or dunder tricks. Its tests run only with build.test (High)
  and only while every file is exactly as build.write made it, with no other .py file added.
- **No secrets.** The privacy filter's backstop reads every file of a build. A brief with personal words is not sent
  (the same as brain.plan), and a secret never leaves the PC.
- **A recipe can never raise a tier.** It is only Kairu's known skills (never a command). Guardian decides each step
  before the dry runs (a refused or Critical step, or two High steps: no skill) and again every time it runs.
- **Dry runs touch nothing here.** forge.test runs the skills' own code against a pretend PC (kairu/tasks/pc.py StandIn),
  with its own empty work folder and data folder, in a temporary folder that is deleted after. The stand-in has every app
  and button a recipe names: a dry run proves the steps are whole and keep the rules, not that a real window has that button.
- **Built-in skills come first.** A recipe whose order a built-in skill already answers is refused, and a kept recipe that
  was changed by hand is never used.
- **Only the path you pick runs.** Dropped paths are listed with the reason.

## Five Paths to Forge (25 Nov 2026)

After Five Paths, `keep path 2 as a skill` (also `save path 2 as a skill`, `turn path 2 into a skill`, `learn path 2`,
`forge the best path`) makes the path you picked a skill Forge learns. forge.draft gets a **seed** with the task: the plan as
Kairu describes its steps ("A plan that worked (path 2, Careful, 9/10): find *.pdf in your work folder; move *.pdf into
pdfs.") and the lessons of the other paths ("Fast 6/10: Quick, but doesn't look first."; "Creative dropped: it has 2 steps
that need approval"). From there it is exactly "learn to ...": the recipe is read strictly, Guardian decides each step, five
dry runs, then "yes" + PIN. A path that failed the rule checks can never become a skill.

**Lessons.** Every Five Paths run keeps its lessons in data/builder.db (`lessons`, the newest 20). A later `learn to ...` of
the same task (or one with mostly the same words) brings them to Forge as advice. Lessons are words, never a permission.

**What the seed may hold.** It goes in Forge's instructions, so it passes the privacy filter first (as an answer: a secret,
an email address, a phone number or an address means it isn't sent, and Forge says so), at most 1,500 characters. "PIN" in
a lesson is written "approval", and if the backstop would still refuse the instructions with the lessons in them, the
lessons are left out (then the plan, then the seed): advice is never worth a refused order. The backstop still reads every
word that leaves.

## Sharing a skill with the Clones (25 Nov 2026)

At Main Kairu: `share the skill <name> with the clones` (or `with Ravi`, `with the team`, or just `share the skill <name>`
for all of them). **forge.share (Medium)** takes only a skill you kept (unchanged since you kept it), refuses one with a
secret in it, packs the recipe small (compact JSON, deflate, base64; at most 1,800 characters so the mission fits Kairu
Link's 2,000-byte message: a longer skill is refused, never cut) and sends it to each Clone as one sealed D4 mission,
`[Kskill] <packed>`. It can wait in the Gate while that laptop is off. builder.db `shared` remembers who got what (for the
Builder page). A Clone the Gate can't reach is named; the rest still get it.

On the Clone, the mission is a task.order like any of Main Kairu's orders, but **kairu/tasks/remote.py never hands it to the
task core**: it goes to **forge.offered (Low)**, which unpacks it (never more than 16,000 characters opened), reads it as
strictly as any recipe Forge wrote, takes it only from the paired device named "Main Kairu" (a phone can't), keeps it in
builder.db `offered` (the newest 20) and puts a line in the team inbox. Nothing runs.

The Clone's person says `what skills were shared` to see them, and `learn the shared skill <name>` (or its number) to try
one. From there it is a recipe Forge just wrote **on that laptop**: that laptop's Guardian decides every step first (a
refused or Critical step, or two High steps: "This laptop dropped the shared skill"), forge.test runs five dry runs on that
laptop's stand-in, and forge.save keeps it only with "yes" and **that laptop's PIN**. If it has the same name as a skill
already kept there, the card says it replaces it. Main Kairu holds no approval for a Clone and can't send one, and a shared
skill can never raise a tier: each step is decided by that laptop's policy.yaml every time it runs.

## The Builder page (workspace)

The workspace has a **Builder** page: the skills Forge kept (their orders, steps, and which Clones each was shared with),
on a Clone the skills shared with it, the newest Five Paths (best first, scores, the judge's reasons, steps, the dropped
ones), how many lessons are kept, and the newest builds. It is read only and text only (`/api/builder`, with the start's
key like every call): each line says which order to say, and every order still goes through the task core and Guardian.

## Gemini

`config.yaml`:

```
brain:
  build_providers: [gemini, groq, openrouter]   # Gemini first, then Groq, then Gemma on OpenRouter
```

Add the Gemini key once with `kairu provider add gemini` (the same key Gemini hearing uses). Without `build_providers`, the
Builder asks `brain.providers`. Gemini's free tier may use what is sent to improve Google's products, which is why only
public briefs go.

## Files

```
kairu/build/
  conduct.py   the orders, and the order in which Guardian is asked (TaskCore.handle calls it)
  make.py      Builder powers: build.draft, build.write, build.test; what a build may be
  forge.py     Forge: forge.draft, forge.test (dry runs), forge.save, forge.forget; what a recipe may be
  paths.py     Five Paths: paths.draft (five plans and the judge)
  share.py     sharing a kept skill: forge.share (Main Kairu), forge.offered (a Clone), packing a recipe for Kairu Link
  view.py      the workspace's Builder page (read only)
  store.py     data/builder.db: drafts, builds, recipes, kept skills, five paths, lessons, shared and offered skills
tests_kairu/test_builder.py                  the rules, without Guardian
tests_kairu/test_builder_program.py          the same orders through the real Guardian program
tests_kairu/test_builder_share.py            Five Paths to Forge, sharing, the Builder page, without Guardian
tests_kairu/test_builder_share_program.py    the same through the real Guardian program (and a sealed mission to a Clone)
```

## Laptop test (about 15 minutes)

1. `py -3.12 -m kairu provider add gemini`, then in config.yaml under `brain:` add `build_providers: [gemini, groq, openrouter]`.
   Restart Guardian (`py -3.12 -m kairu guardian quit`, then `py -3.12 -m kairu guardian run`) and the bar.
2. Bar: `build a website for Fresh Bakes, a bakery in Hyderabad` → you see the files → `yes` → the page opens in the browser.
3. `make slides about Kairu for the Buildathon` → `yes` → arrow keys move between slides.
4. `build a python app that converts temperatures` → `yes` → the PIN card for its tests → the tests pass.
5. `learn to make a study folder for physics` → "5 of 5 passed" → the PIN card → "Learned ...". Then
   `make a study folder for biology` → the plan → `yes` → the folder is in Kairu-files.
6. `try five ways to put my pdfs in one folder` → five paths, best first → `run the best path` → `yes`.
7. `py -3.12 -m kairu audit show -n 30`: build.*, forge.* and paths.draft runs, and none of your words.

## Laptop test: Five Paths to Forge and sharing (about 20 minutes)

1. Restart Guardian and the bar (policy.yaml has two new actions). `py -3.12 -m kairu workspace` → the **Builder** page.
2. Bar: `try five ways to put my pdfs in one folder` → five paths, best first, and the new last line
   `Say "keep path N as a skill"`. The Builder page shows the same paths and "1 Five Paths lesson kept".
3. `keep path 2 as a skill` (use the best number it showed) → "From path 2: Forge wrote ..." → "5 of 5 passed" → the PIN
   card → "Learned ...". The Builder page lists the skill as "Not shared".
4. `learn to put all my pdfs into one folder` → `no` on the card is fine: the point is that it ran (lessons go with it).
5. With a Clone joined (TEAM.md): `share the skill <the name it learned> with the clones` → "Sent the skill ... to Me".
   No card (Medium). The Builder page: "Shared with Me".
6. On the Clone (the same laptop works if it is its own Clone): `kairu team inbox` shows "Main Kairu shared the skill ...";
   bar: `what skills were shared` → the skill, "Nothing runs yet."; `learn the shared skill 1` → "Main Kairu shared ..." →
   "5 of 5 passed" → the PIN card (that laptop's PIN) → "Learned ...". `what skills were shared` → none left.
7. Safety: `keep path 9 as a skill` → not a path; on the phone `share the skill ...` → "The Builder works at Main Kairu's own
   PC."; `py -3.12 -m kairu audit show -n 30`: forge.share and forge.offered appear, none of your words.

## Not built yet

- Gemma on the laptop itself (L1). Today Gemma is reached on OpenRouter.
- A Clone telling Main Kairu it kept a shared skill (today the Builder page shows only who it was sent to).
- The Cloud Run, Pub/Sub and Firestore team layer (the roadmap in the pitch).
