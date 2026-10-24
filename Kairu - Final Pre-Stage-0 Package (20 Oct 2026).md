# Kairu — Final Pre-Stage-0 Package

Oct 20, 2026

## A. Executive summary

**Status: NOT YET READY for Stage 0.** Goal 1 stands as "Approved with conditions GC-1 through GC-8" (19 Oct 2026). Stage 0 is not authorized, and your intention to start it is not an authorization.

This package supersedes the GC-1/GC-2 review of 19 Oct 2026. It holds every draft, decision, register, check and authorization box needed to open Stage 0. Nothing in it has been applied to a repository, a GitHub setting or your PC.

**What changed since the review:**

- You chose `sungjenwoo/Kairuu` as the main repository for the whole project. It is recorded in the Plan, Roadmap and Readiness Plan. D1a is complete; D1 as a whole is not.
- `Kairuu` is **public and empty today**. It must be made private (RC-01) before any project document or device detail is pushed to it.
- The first pull request is drafted locally and scanned: README, `.gitignore`, CLAUDE.md, 27 decision records and 13 ADR files. Nothing is committed.
- One new change, RC-11, is proposed for "store everything": copies of the project documents, only after RC-01.
- GitHub Pro was confirmed in GitHub's docs to include protected branches for private repositories and 3,000 Actions minutes. Its price is still unverified.
- The workbook is now rev 7: 318 items, Complete 67, Pending your decision 13. The CSV in the Project matches it.

**The smallest set that opens Stage 0** (section M is the form):

1. Approve P1–P14, with three choices inside them: D-P5 (L0 limits), D19 in P7, and the version label in P12. Claude then applies them and re-runs the audit (GC-1, GC-2).
2. Confirm `sungjenwoo` is your account, say whether local copies exist (D1b), and decide `kairu` and `kairu-claude` (D1c).
3. State D3 (Python version), D6 and D7 explicitly. Silence is not taken as approval.
4. Read your GitHub plan and billing page (or authorize a read-only look), then choose a protection option (RD-09).
5. Decide D27 (agent personas) if you want RC-10.
6. Authorize Stage 0 and each change RC-01 to RC-11 separately (MD-16).

BK-1 (backup-failure procedure) is needed before the Stage 1a task list, not before Stage 0.

## B. Source and revision audit

The live documents are the source of truth; the copies in the Project are older snapshots. Every revision below was read on 19–20 Oct 2026.

| Document | Version label | Live revision read | Changed since the G1 review | Still needs |
| --- | --- | --- | --- | --- |
| Master Vision and Behavioral Blueprint | v0.1 | Project copy | No | Nothing for Stage 0 (approved, MD-13) |
| System Architecture | v1.1 | rev 55 | No | GC-1 drafts P1–P5, P11; GC-2 drafts P10, P12 |
| Staged Implementation Plan | v1.3.8 | rev 236 | D1 now records `Kairuu`; D27 row; 11.3 item rewritten; two 11.3 items ticked (MD numbers cited) | GC-2 drafts P6–P8, P13, P14; D3/D6/D7 explicit |
| Roadmap | rev 2.7 | rev 139 | D1a chosen (`Kairuu`); D1c covers `kairu` and `kairu-claude`; MD-15 row; D27 row | Nothing beyond the open decisions |
| Goal 1 Readiness Plan | rev 2.0 | rev 152 | D1a ticked (`Kairuu`); D1c; MD-15; risk rows R-08, R-09, R-10, R-17 updated to recorded decisions | GC-2 draft P9; section P pointer to this package |
| ADR register | — | rev 76 | ADR-012 and D27 added, both proposed only | ADR-012 decision (D27) |
| GC-1/GC-2 review | — | rev 9 | Superseded by this package | Mark superseded (section L) |
| Checklist workbook and CSV | rev 7 | 20 Oct 2026 | See section E | — |

**Audit findings:**

- **Stale wording found:** the review's sections 5.2 and 5.5 still name `sungjenwoo/kairu` as the target. This package replaces them (sections I, J). The review itself is left as history.
- **Stale wording found:** P14 in the review says "D1–D26" and "ADR-000 to ADR-011". Since D27 and ADR-012 now exist, the text below says D1–D27 and ADR-000 to ADR-012.
- **Stale wording found:** the Project's G1 decision record names Readiness rev 1.9 and Roadmap rev 2.6. It is updated with this package (section L).
- **Known stale cell, kept on purpose:** Plan 4.6 still says encrypted backups are "Needed from Stage 2.5". Correcting it is draft P13, which waits for your approval.
- **Version labels:** the Architecture stays "v1.1" until you choose in P12 between v1.2 and "v1.1 (revised)".
- **Kairu v0.2:** recorded as unavailable (MD-02d). No v0.2 material was found in this pass either. That is not proof that none exists.

## C. GC-1 and GC-2 review: drafts P1–P14 and P5a

Fifteen drafts are ready for your approval: P1–P5, P5a and P11 for GC-1, and P6–P10 and P12–P14 for GC-2. None is applied. GC-1 and GC-2 stay unsatisfied until you approve them, Claude applies them, and the re-run audit shows each listed conflict fixed.

Each draft gives the current text, the proposed text, what it resolves, the kind of change, what it depends on, the acceptance evidence, its risks, a recommendation, and the exact words to reply with. Drafts were checked against Architecture rev 55, Plan rev 236 and Readiness rev 152. In the Architecture, "§N" means a Blueprint section, so drafts call the Architecture's own sections "section N of this document".

**Checked across every draft:**

- The five layers keep their names and order: 1 Experience, 2 Cognitive core, 3 Orchestration, 4 Execution, 5 Knowledge & Memory.
- Control Plane means Guardian only. Conductor stays in layer 3. Safety Controller is only the Blueprint's name for the Guardian authority core.
- Mind proposes, Conductor orchestrates, Guardian alone authorizes.
- L0–L4 is a routing scale, separate from A0–A4 autonomy.
- No routing level, model, agent, Verifier, memory component, monitor or development helper may bypass Guardian authorization, and no draft skips a confirmation or verification.

### GC-1 drafts (Architecture v1.1)

#### P1 — Five-plane wording (§1 lead and §3 lead)

**Current, §1:** "Kairu is built as seven planes around a dual-brain core: a probabilistic Reasoning & Decision Brain (Mind) decides what should happen and why, and a deterministic, durable Orchestration Brain (Conductor) decides how, when, where and by whom approved work runs. Neither brain holds authority. A third, independent Guardian (Control & Safety) issues every permission, and an independent Verifier decides what counts as done."

**Proposed, §1:** "Kairu has a five-plane architecture with two cross-cutting planes, built around a dual-brain core: a probabilistic Reasoning & Decision Brain (Mind) decides what should happen and why, and a deterministic, durable Orchestration Brain (Conductor) decides how, when, where and by whom approved work runs. Neither brain holds authority. A third, independent Guardian (Control & Safety) issues every permission; Guardian is the Control Plane, and its authority core is what the Blueprint calls the Safety Controller. An independent Verifier, in the Assurance plane, decides what counts as done."

**Current, §3:** "Kairu is seven planes: five stacked layers that carry a request from the Master down to the world and back, plus two cross-cutting planes — Guardian, which authorizes, and Assurance, which verifies and learns."

**Proposed, §3:** "Kairu has a five-plane architecture: five stacked layers — 1 Experience, 2 Cognitive core, 3 Orchestration, 4 Execution and 5 Knowledge & Memory — that carry a request from the Master down to the world and back. Two cross-cutting planes run beside all five: the Control Plane (Guardian), which authorizes, and Assurance, which verifies and learns. The figure shows all seven."

- **Resolves:** MD-02a and MD-02b; conflict 10 (the five-plane and Control Plane terms).
- **Change type:** terminology only. The five layers, their contents and the two cross-cutting planes are unchanged.
- **Depends on:** ADR-001 (approved).
- **Acceptance evidence:** the revised §1 and §3; a side-by-side check shows the five layer names in the §3 table unchanged.
- **Risks:** "Seven planes" survives in the figure caption and in §16.2 ("Seven planes and 16 agents is a lot"). Both stay true, since five plus two makes seven. P1 does not touch them.
- **Recommendation:** Approve as written.
- **Your decision, in these words:** "P1: approved" / "P1: revise: …" / "P1: rejected"

#### P2 — Guardian row in the §3 table, plus a note under it

**Current row:** Plane "Cross-cut: Guardian". Components "Identity and auth, policy engine, grant service, approval service, Safe Mode and emergency stop, audit ledger". Owns "All authority, every approval, the audit trail". Must never "Depend on a model to decide or to stop".

**Proposed row:**

- **Plane:** "Cross-cut: Control Plane (Guardian)".
- **Components:** "Guardian authority core: identity and auth, policy engine, grant service, approval service, Safe Mode and emergency stop, audit ledger. Guardian monitors (from Stage 7): read-only observers that report findings to the core".
- **Owns:** unchanged.
- **Must never:** "Depend on a model to decide or to stop. Monitors must never grant permissions, authorize actions or change policy".

**Proposed note under the table:** "The Control Plane is Guardian and nothing else. The Blueprint's Safety Controller is the Guardian authority core. Conductor is not part of the Control Plane: it stays in plane 3 and orchestrates approved work (ADR-011). No routing level, model, agent, Verifier, memory component, Guardian monitor, RecallOps lesson or development helper can grant authority, bypass Guardian authorization, or skip a required confirmation or verification."

- **Resolves:** MD-01, MD-02b, ADR-003; conflict 1 (Guardian scope).
- **Change type:** records a structure you approved. Monitors are already defined in Plan 4.11 and first appear at Stage 7. Nothing changes for Stages 0–6.
- **Depends on:** ADR-003 (approved).
- **Acceptance evidence:** the revised row and note in the live Architecture; the Assurance row unchanged.
- **Risks:** none known. The monitors' hosting is still open under D22c, needed by Stage 7.
- **Recommendation:** Approve as written. The note now names every component kind in your instruction, including the Verifier, memory and development helpers (widened 20 Oct 2026).
- **Your decision, in these words:** "P2: approved" / "P2: revise: …" / "P2: rejected"

#### P3 — Note after the §5.3 agent roster

**Proposed new paragraph:** "Guardian monitors are not agent types in this roster. They belong to the Control Plane, run read-only at autonomy level A0 with no tools that change anything, and report findings to the Guardian authority core, which alone decides what happens next. The Proactive scout (#15) keeps only its suggestion role: it is not a protection monitor, its suggestions follow the existing P0–P2 rules (Blueprint §16), and it raises nothing on Guardian's behalf."

- **Resolves:** MD-01; conflict 2 (monitors missing from the roster; overlap with the Proactive scout).
- **Change type:** clarification. The roster keeps its 16 agent types, and the scout's ceiling stays A1.
- **Depends on:** ADR-003.
- **Acceptance evidence:** the paragraph after the §5.3 table; the roster still has 16 rows.
- **Risks:** none known.
- **Recommendation:** Approve as written.
- **Your decision, in these words:** "P3: approved" / "P3: revise: …" / "P3: rejected"

#### P4 — §10 lead

**Current:** "Guardian is the only source of authority in Kairu. It runs as its own minimal process with its own store, uses deterministic policy rather than a model, and fails closed: if identity, policy or the audit ledger is unavailable, every Medium-tier or higher side effect is blocked (§15.4)."

**Proposed:** keep that text unchanged and add: "Guardian has two parts (ADR-003). The authority core authenticates, evaluates policy, issues grants, records approvals, runs Safe Mode and emergency stop, and keeps the audit ledger; it is the only part with authority, and it is what the Blueprint calls the Safety Controller. Guardian monitors, from Stage 7, only observe and report to the core; they are strictly read-only and cannot grant permissions or authorize actions. In this document's plane terms, Guardian is the Control Plane."

- **Resolves:** MD-01, MD-02b; conflict 1.
- **Change type:** clarification. The fail-closed rule, the process isolation and the deterministic policy are unchanged.
- **Depends on:** ADR-003.
- **Acceptance evidence:** the revised §10 lead, with the original sentence word for word.
- **Risks:** none known.
- **Recommendation:** Approve as written.
- **Your decision, in these words:** "P4: approved" / "P4: revise: …" / "P4: rejected"

#### P5 — §4.3 routing levels L0–L4 (replaces the lead and the Reflex/Standard/Deep table)

**Current lead:** "The cognitive router (in the Coordinator) picks a depth before Mind runs. Fast paths may never bypass Guardian, privacy or verification (§17.2)." A three-row table follows. **Reflex:** "Deterministic handlers plus a small local model; until a local model exists (Plan Stage 8, or earlier under D22a), the deterministic handlers only. Stop and mute commands skip Mind entirely and go straight to Guardian." Then **Standard** and **Deep**.

**Proposed lead:** "The cognitive router (in the Coordinator) picks a routing level, L0 to L4, before Mind runs. A routing level decides only how much reasoning a request gets. It is a separate scale from the autonomy levels A0–A4 in section 5.2 of this document, which set what an agent may do. No routing level grants permission, and none may bypass Guardian authorization, privacy (D5), verification, or a confirmation the Master must give (Blueprint §17.2). The names Reflex, Standard and Deep used elsewhere in this document are levels L1, L2 and L3."

**Proposed table:**

| Level | Name | Used for | How it thinks | Available |
| --- | --- | --- | --- | --- |
| L0 | No model | Time, status lookups, "what are you doing?", and permitted simple operations | Deterministic rules and handlers; no model call. A permitted simple operation is either a read-only lookup or a deterministic procedure you have approved (section 13.4 of this document). It runs through the Tool Router and the Action Gateway under an existing grant; Guardian re-checks it at execution, and any confirmation Guardian requires is still asked | Read-only lookups from the first stage that ships the deterministic handlers; procedures only after you approve each one |
| L1 | Reflex | Greetings and quick replies with no side effect and no memory write | A fast small local model, with the deterministic handlers | Only once a local model exists (Plan Stage 8, or earlier under D22a) |
| L2 | Standard | Ordinary questions, drafts, single-task requests | One model pass with the context slice, then the Decision Selector | As the Standard route today |
| L3 | Deep | Multi-step work by one agent, consequential actions, research, anything High risk or low confidence | Full Mind loop, including the mandatory Critic pass | As the Deep route today |
| L4 | Multi-agent mission | Work whose task graph needs several agents (section 5.1 of this document, rung 4) | The L3 loop plans the mission; Conductor's Agent Supervisor runs the agents under the existing rules: bounded briefs, attenuated grants, delegation depth ≤ 1. No new component | From the stage whose task list delivers multi-agent missions; until then L4 requests run as L3 |

**Proposed text after the table:**

"Stop and mute are not routing levels. They skip the router and Mind entirely and go straight to Guardian, and they work with every model down (section 10.6 of this document).

Route selection. The router applies these deterministic rules and takes the highest level any rule demands:

1. A registered deterministic handler can answer, no model is needed, and any action is a permitted simple operation as defined for L0 → L0.
2. Conversation only, with no side effect and no memory write, and a local model is available → L1.
3. A single answer or single task at normal risk and adequate confidence → L2.
4. Multi-step work, a consequential action, research, a High-tier action, low confidence or conflicting context → at least L3.
5. The task graph needs more than one agent → L4.
6. If the rules disagree or cannot decide, the higher candidate level wins. The router may raise a level during a request, for example when a result breaks an assumption; it never lowers one during a request.

Fallback.

- L0 has no handler for the request → the rules above pick L1 or higher.
- L1 unavailable or failing → L0 if a deterministic handler can answer, otherwise L2. If L2 uses a cloud provider, D5 applies unchanged: sensitive data and secrets never leave; private content needs per-send approval.
- L2 or L3 provider unavailable → conversation may fall back to a local model (section 4.2 of this document); missions pause at the next decision point. Changing provider is a new send under D5 and is never silent.
- L4 agent failure → Conductor's Recovery Manager applies its existing policy (retry, repair recipe, pause, roll back or escalate) within budget; otherwise the mission pauses at the next decision point and Mind issues a plan patch or escalates. Conductor never widens scope to recover.
- A fallback never lowers a gate: the request keeps every Guardian check, verification and confirmation it needed at its original level. The stricter of Mind's Decision Selector and Guardian's gate wins.

Routing and autonomy. Routing levels say how hard Kairu thinks; autonomy levels say how much an agent may do on its own. In an L4 mission each agent keeps its own ceiling and grant; L4 raises no agent's autonomy. Neither scale grants permission; Guardian alone does."

- **Resolves:** MD-02c (definition B, with selection criteria and fallback, kept separate from A0–A4); conflict 10 (L0–L4).
- **Change type:** mostly terminology. Today's Reflex row is split in two: its deterministic-handler part becomes L0 and its local-model part becomes L1. L4 names rung 4 of section 5.1. The selection rules and fallback write down what sections 4.2, 4.3, 4.4 and 5.1 already imply.
- **The one behavioural point is your decision (D-P5).** Your L0 definition includes "direct execution of permitted simple operations". P5 defines those, with existing mechanisms only, as read-only lookups plus the deterministic procedures you approve (section 13.4). That keeps the Tool Router, the Action Gateway and the Guardian check on every action.
  - **Option A (as drafted):** any operation that meets this definition.
  - **Option B (stricter, recommended):** only Low-tier, reversible operations at L0. Anything else goes to L2 or higher.
- **Depends on:** ADR-001 (approved). Approved procedures come from RecallOps, so L0 actions stay read-only until Stage 3 or later.
- **Acceptance evidence:** the revised §4.3 text. Later, the Stage 1b task list adds three route tests: a crafted L0 request for a High-tier action is refused or escalated; a fallback keeps the original gate; a provider switch asks for a new D5 approval.
- **Risks and assumptions:** the Plan does not say which stage first delivers multi-agent missions, so P5 names no stage for L4. The "adequate confidence" threshold for L2 is set in the Stage 1b task list.
- **Recommendation:** Approve with option B, together with P5a.
- **Your decision, in these words:** "P5: approved with D-P5 option B" / "P5: approved with D-P5 option A" / "P5: revise: …" / "P5: rejected"

#### P5a (new, 20 Oct 2026) — routing records, cost and latency, and independence (§4.3, after "Routing and autonomy")

Your final prompt asks for five routing properties that P5 did not state. P5a adds them after P5's "Routing and autonomy" text.

**Proposed text:**

"Routing records. Every routing decision is written to the mission log as an event. The event holds the level chosen, the rule that chose it, any raise during the request with its reason, any fallback with its cause, the provider and model actually used, and the D5 approval reference when a send left the hub. The Verifier checks at V1 that the recorded level follows from the rules and the recorded inputs. A mismatch is reported as a finding and is never corrected silently.

Cost and latency. L0 calls no model and has no model cost. L1 runs locally and costs compute only. Each L2 or L3 cloud send shows its estimated cost before it is sent and records the actual cost after (Plan 4.10). An L4 mission shows the total of its agents' sends. A raise that adds a paid send shows the new estimate with its D5 approval. No level has a default cap (D9). Latency targets come from measured Stage 1b baselines (GC-8), not from assumptions.

Guardian independence. The router sits in the Coordinator and holds no authority. Guardian never reads the routing level when it decides a grant. A grant depends on the action, its risk tier, its scope and the Master's confirmations, so the same action gets the same decision at every level. No policy rule may use a routing level as a reason to allow.

L0 and the model routes. L0 produces no model output. Its only actions are those the L0 definition permits, run through the Tool Router and the Action Gateway under an existing grant. At L1, L2 and L3, model output always passes through Mind's Decision Selector before any action is proposed.

L4 creates no authority. L4 combines existing parts: Mind plans, Conductor runs the agents with attenuated grants and delegation depth ≤ 1, and Guardian authorizes each action. No L4 coordinator, agent or development helper holds or issues grants. The development-time personas of ADR-012 are not runtime parts at all."

- **Resolves:** the routing requirements of your final prompt: logging, verification, cost and latency exposure, Guardian independence, L0 versus model routes, and L4.
- **Change type:** writes down rules the Architecture already implies (sections 4.3, 5.1, 10 and 13; Plan 4.10 and 8.2). One part is new: the routing event in the mission log.
- **Depends on:** P5 (and D-P5); ADR-001, ADR-003 and ADR-011, all approved.
- **Acceptance evidence:** the paragraphs in §4.3. Three tests are added later to the Stage 1b task list, not to Stage 0: a routing event is written for every request; a recorded level that breaks the rules is flagged by the Verifier; one High-tier action requested at L0, L2 and L3 gets the same Guardian decision.
- **Risks:** one more record per request in the mission log; its size is measured in Stage 1b.
- **Recommendation:** Approve with P5.
- **Your decision, in these words:** "P5a: approved" / "P5a: revise: …" / "P5a: rejected"

#### P11 (new) — §5.4 agent spec comment

**Current line:** `model_route: standard            # reflex | standard | deep`

**Proposed line:** `model_route: standard            # routing level: reflex (L1) | standard (L2) | deep (L3); separate from autonomy_ceiling`

- **Why it is needed:** otherwise the only machine-readable example in the Architecture keeps the old names without levels, which invites confusing `model_route` with `autonomy_ceiling` two lines below it.
- **Resolves:** MD-02c (separation of routing and autonomy).
- **Change type:** comment only. L0 and L4 are not listed: an agent's model calls are never L0 (no model), and L4 is a mission pattern, not one agent's route.
- **Acceptance evidence:** the revised line in §5.4.
- **Risks:** none known.
- **Recommendation:** Approve as written.
- **Your decision, in these words:** "P11: approved" / "P11: revise: …" / "P11: rejected"

### GC-2 drafts (documentation corrections)

#### P6 — Plan 9.2, the hosted-relay row

**Current row:** Capability "Cross-device sync"; What you need "A small hosted relay"; Stage "6"; Notes "End-to-end encrypted; the only server Kairu would need".

**Proposed row:** Capability "Cross-device access"; What you need "A private device network (D14); no hosted relay"; Stage "2.5"; Notes "The laptop and phone reach the one hub as clients (section 4, ADR-000); no domain or public server; costs in 4.6".

- **Resolves:** conflict 39 (Roadmap C11).
- **Change type:** correction. The row contradicts the approved one-hub design (ADR-000, Arch §12.4, Plan section 4).
- **Depends on:** ADR-000 (approved). The method itself is D14, needed at Stage 2.5.
- **Acceptance evidence:** the 9.2 row reads as above, and a search of the Plan finds "hosted relay" only in change-log history.
- **Risks:** none. The optional always-on hub (6b) is a separate item in 4.6.
- **Recommendation:** Approve as written.
- **Your decision, in these words:** "P6: approved" / "P6: revise: …" / "P6: rejected"

#### P7 — Plan Stage 2.5 prerequisites

**Current:** "Prerequisites: Stage 2 accepted; decisions D14, D16, D17, D18; the private device network installed on the PC, laptop and phone; disk encryption on the PC."

**Proposed:** "Prerequisites: Stage 2 accepted; decisions D14, D16, D17, D19, D20 and D26 (D19 keeps its default, start at Windows sign-in, unless you choose otherwise); D18 for the laptop; the private device network installed on the PC, laptop and phone; disk encryption on the PC, in place since Stage 1b (A6); encrypted backups running since Stage 1a under D24 and D25, with the most recent restore test passed."

- **Resolves:** conflict 40 (D20 and D24 missing). Also records your "decide D26 by Stage 2.5" (MD-10) and A6, which moved PC disk encryption to Stage 1b.
- **Change type:** correction. No new work; each item is already required in Plan 2.1, the register or A6.
- **About D19:** D19 is *how the hub starts*: (a) at Windows sign-in, the default, or (b) at boot as a background service. It is not a confirmation rule. The only question here is whether to list it in this prerequisite line, because Plan 2.1 says it is needed "Before Stage 2.5".
- **Depends on:** D24, D25 and A6 (decided).
- **Acceptance evidence:** the revised line matches Plan 2.1's "Needed by" column.
- **Risks:** none known.
- **Recommendation:** Approve, keeping D19 with its default.
- **Your decision, in these words:** "P7: approved, D19 kept" / "P7: approved, D19 dropped" / "P7: revise: …" / "P7: rejected"

#### P8 — Plan v1.3.7 change log, the Goal 1 completion line

**Current:** "Status: Goal 1 is partly complete. The documents are consistent; Goal 1 completes when you approve ADR-001, ADR-002, this plan and Architecture v1.1."

**Proposed:** keep that text as history and add: "Superseded on 19 Oct 2026: Goal 1 completes only at gate G1, using the checklist in the Readiness Plan Step 5. G1 was recorded on 19 Oct 2026 as "Approved with conditions GC-1 through GC-8"."

- **Resolves:** conflict 42 (Roadmap C13).
- **Change type:** correction by appending, so the change log stays an honest record.
- **Depends on:** the G1 record (done).
- **Acceptance evidence:** the appended sentence.
- **Risks:** none.
- **Recommendation:** Approve as written.
- **Your decision, in these words:** "P8: approved" / "P8: revise: …" / "P8: rejected"

#### P9 — Readiness Plan Step 4, review check 4

**Current:** "Every capability appears in exactly one stage, and no stage depends on a later one".

**Proposed:** "Each capability, or each phase of a capability delivered in phases, appears in exactly one stage, and no stage depends on a later one".

- **Resolves:** conflict 46. Architecture §14 phases F01, F05, F14, F22 and F24 across stages by design.
- **Change type:** clarifies a review criterion; "no stage depends on a later one" is kept.
- **Depends on:** nothing.
- **Acceptance evidence:** the check is ticked only after each phased feature in §14 is shown to name one stage per phase.
- **Unresolved assumption:** §14 writes F01 and F20 as "Stage 1–2" without saying which phase falls where. If the text does not settle it, check 4 stays open and §14 needs a one-line phase note, brought to you as a separate draft.
- **Recommendation:** Approve.
- **Your decision, in these words:** "P9: approved" / "P9: revise: …" / "P9: rejected"

#### P10 — Architecture §12.3, ADR-010 reference

**Proposed new paragraph after the §12.3 entity table:** "Upgrades and data-format changes follow ADR-010: every release is tagged; before any upgrade or change to the format of these stores, the hub snapshots the mission log, audit ledger and memory locally; a failed upgrade returns to the previous release and restores the snapshot; each data-format change is versioned and has a tested restore (Plan test T18). Encrypted off-PC backups on drives the Master controls start at Stage 1a (Plan D24, D25)."

- **Resolves:** conflict 47 (Step 4 check 3). The Architecture never cites ADR-010.
- **Change type:** reference only; restates ADR-010 and your D24 and D25 decisions.
- **Location:** the Architecture has no upgrade or migration section; §12.3 defines the stores being snapshotted.
- **Depends on:** ADR-010 (approved).
- **Acceptance evidence:** the paragraph exists, and a search finds ADR-010 in the Architecture.
- **Risks:** none.
- **Recommendation:** Approve as written.
- **Your decision, in these words:** "P10: approved" / "P10: revise: …" / "P10: rejected"

#### P12 (new) — Architecture status note and §16 lead

**Current status note (excerpt):** "Version 1.1 … Not approved. … Still pending and unchanged here: the Guardian protection structure in §3, §5.3 and §10 … and the source of the terms … (Plan D23; proposed resolution in ADR-001 and ADR-002, not yet approved). Until D23 is decided, this document's seven planes and Reflex, Standard and Deep routes are the terms in force."

**Proposed:** add a new note above it: "Version 1.2 (date applied). Architecture v1.1 was approved by you with conditions GC-1 and GC-2 at G1 on 19 Oct 2026 (MD-05). Version 1.2 applies exactly the wording you approved for those conditions: the five-plane terms with the Control Plane and Assurance as cross-cutting planes (§1, §3); Guardian's two parts (§3, §5.3, §10; ADR-003); routing levels L0–L4 with selection, fallback, routing-record and independence rules (§4.3, §5.4; ADR-001); and the ADR-010 reference (§12.3). The five layers, the agents, the stages and every safety rule are unchanged. Kairu v0.2 material is recorded as unavailable, not as proof that none exists (ADR-001)."

In the v1.1 note, two changes:

- "Not approved." becomes "Approved with conditions GC-1 and GC-2 (MD-05, 19 Oct 2026)."
- The "Still pending… terms in force" passage becomes "These were decided at G1 (ADR-001, ADR-003) and are applied in version 1.2."

In the §16 lead, "ADR-008 (proposed)" becomes "ADR-008 (approved 19 Oct 2026)".

- **Resolves:** GC-2's "register statuses set to your answers", applied to the Architecture's own status text. It is also the change-log evidence GC-1 requires.
- **Change type:** status wording.
- **Acceptance evidence:** no live text in the Architecture calls it, ADR-001, ADR-002 or ADR-008 unapproved.
- **Risk:** the version number only.
- **Recommendation:** Approve with the label v1.2.
- **Your decision, in these words:** "P12: approved, v1.2" / "P12: approved, v1.1 (revised)" / "P12: revise: …" / "P12: rejected"

#### P13 (new) — Plan 4.6 cost table, two rows

**Encrypted backups:** "Needed from" changes from "Stage 2.5" to "Stage 1a (D25 option 2)". The cost and notes cells are already correct.

**Private GitHub repository:**

- "Approximate cost" changes from "Free" to "Free for the repository itself; the protections Stage 0 plans depend on your GitHub plan (Stage 0 decisions)".
- "Notes" becomes "GitHub Free, private repository: no protected branches; no GitHub secret scanning for repositories owned by a personal account; 2,000 Actions minutes a month. GitHub Pro adds protected branches and required reviewers in private repositories and 3,000 minutes (GitHub docs, checked 19–20 Oct 2026)".
- **Why it is needed:** the backup row contradicts your D25 decision, and the repository row presents a private repository as free without saying it loses two planned protections on GitHub Free.
- **Change type:** records your D25 decision and checked public facts. Your own plan stays unverified until you confirm it.
- **Acceptance evidence:** the revised rows.
- **Risk:** GitHub's terms can change; the facts carry their check date.
- **Recommendation:** Approve as written. The repository row is re-worded to your RD-09 choice once you make it.
- **Your decision, in these words:** "P13: approved" / "P13: revise: …" / "P13: rejected"

#### P14 (new) — Plan Stage 0 "Builds" list

**Current:**

- "Decision records: one short file per decision D1–D23, with open decisions recorded as open, plus the ADR register (ADR-000 to ADR-011) …"
- "The official repository (D1), private, with branch protection on main."
- "Secret scanning and a .gitignore …"

**Proposed:**

- "D1–D23" becomes "D1–D27", and "ADR-000 to ADR-011" becomes "ADR-000 to ADR-012" (ADR-012 committed with its status, proposed, unless you decide D27 first).
- The repository line becomes "The official repository (D1, `sungjenwoo/Kairuu`), private, with branch protection on `main`, or, if your plan does not offer it for a private repository, the fallback you approve".
- The secret-scanning line becomes "Secret scanning by GitHub or, where your plan does not offer it, a scanner in CI and a local pre-commit hook".
- **Why it is needed:** D24–D27 and ADR-012 exist since 19 Oct, and on GitHub Free both protections cannot hold for a private repository.
- **Change type:** the D1–D27 and ADR-012 change is a correction. The protection wording follows your RD-09 and MD-16 choices, so it is applied only after them.
- **Acceptance evidence:** the list matches the Stage 0 change register (RC-02 says D1–D27 and ADR-000 to ADR-012).
- **Risk:** none beyond the RD-09 dependency.
- **Recommendation:** Approve the correction now and the protection wording after RD-09.
- **Your decision, in these words:** "P14: approved" / "P14: revise: …" / "P14: rejected"

**After your approval, Claude:** applies the approved drafts; re-runs the audit; marks conflicts 1, 2, 10, 39, 40, 42, 46 and 47; and reports GC-1 and GC-2 satisfied only if each listed item then reads fixed in the live documents.

## D. Final decision register

Fourteen items are open before Stage 0, and every one already decided is listed with where it is recorded. Nothing below asks you to repeat a recorded decision.

**D19 clarified.** D19 is *how the hub starts*: (a) at Windows sign-in, the Stage 1b default, or (b) at boot as a background service. It is not a confirmation requirement and does not touch D4. It is needed before Stage 2.5. The only question now is whether P7 lists it among the Stage 2.5 prerequisites.

### Open, needed before Stage 0

| Item | Question | Options | Recommended | Where it lands |
| --- | --- | --- | --- | --- |
| GC-1 drafts | Approve P1–P5, P5a, P11 | Approve / revise / reject, each | Approve all | Architecture |
| D-P5 | Which actions L0 may run | A: read-only lookups and approved procedures; B: the same, Low-tier reversible only | B | Architecture §4.3 |
| GC-2 drafts | Approve P6–P10, P12–P14 | Approve / revise / reject, each | Approve all | Plan, Architecture, Readiness |
| D19 in P7 | List D19 in the Stage 2.5 prerequisites? | Keep with default / drop | Keep | Plan Stage 2.5 |
| Version label (P12) | Label after the edits | v1.2 / v1.1 (revised) | v1.2 | Architecture status note |
| Account (RD-03) | Is `sungjenwoo` your account, owning `Kairuu`, `kairu`, `kairu-claude`? | Yes / no | — | D1 record |
| D1b (RD-04) | Do Kairu files exist on your PC or laptop that must be kept? | None / name folders for a read-only listing (RC-07) / you check | Your own statement if you know | D1 record |
| D1c (RD-05) | What happens to `kairu` and `kairu-claude` | Archive / leave / delete (irreversible) | Archive | D1 record, RC-06 |
| D3 (RD-06, RD-15) | Python version | 3.12 (security fixes only to Oct 2028) / 3.13 (to Oct 2029) / 3.14 (bug fixes to Oct 2030) | 3.14: every planned tool has a Windows build for it or is pure Python | Plan 2, 2.1; RC-08 |
| D6 (RD-07) | First interface | Local web page on localhost plus command line / packaged desktop app / command line only | As written | Plan 2.1 |
| D7 (RD-08) | Master authentication | Windows session plus a Kairu PIN for High tier / Windows Hello now / PIN only | As written | Plan 2.1 |
| GitHub plan (RD-09, RD-10) | Which protection route, given your actual plan | Free with fallbacks / Pro / organization on Team with Secret Protection / stay public | Pro if its price suits you, else Free with fallbacks | Plan 4.6, P13, P14; RC-01, RC-03–RC-05 |
| D27 (MD-17, RD-13) | Use of "The Agency" personas | A: development-time helpers under your approval / B: not used / C: runtime orchestrator | A; C is not recommended | ADR-012; RC-10 |
| MD-16 | Stage 0 authorization, with each RC separately | Authorize scope / wait | — | Stage 0 record |

### Open, not needed before Stage 0

| Item | Status | Needed by |
| --- | --- | --- |
| BK-1 backup-failure procedure, choices BK-a to BK-e | Proposed (section H) | Before the Stage 1a task list |
| D26 audit retention after memory deletion | Open; interim rule: the ledger keeps hashes and the fact of deletion, never content (Arch §6.5) | By Stage 2.5 (MD-10) |
| D18 disk-encryption method | Open; timing decided by A6 | Before Stage 1b |
| R-10 and R-17 residual acceptance | Deferred (MD-07b), with evidence from GC-6 and GC-5 | Stage 1b review |
| D8, D10–D12, D14, D16, D17, D20, D22 | Open, with safe defaults (Plan 2.1) | Their stages |

### Decided and verified as applied

| Decision | Your answer | Verified in |
| --- | --- | --- |
| D24 backup destination | Encrypted backups only on drives you control; no cloud copy; no secrets (MD-10) | Plan 2.1; Roadmap; Readiness |
| D25 when off-PC backups start | Option 2: from Stage 1a with a restore test (T19), once implementation and recovery procedure are documented (MD-10) | Plan 2.1, Stage 1a T19 |
| MD-04 (ADR-000) | Approved | ADR register |
| MD-08 (ADR-004, -005, -006, -011 wording) | Approved | ADR register |
| MD-09 (ADR-007 to ADR-010) | Approved | ADR register |
| MD-11 (assumptions A1, A2, A4, A5, A6) | Approved | Roadmap; Plan 2.1 D18 cites A6 |
| MD-12 coverage | 90% branch coverage for Guardian and the mission engine, a target only | Readiness; GC-8. **Finding:** the Plan's Stage 1a line still reads "(proposed: 90%)"; the confirmed target is written into the drafted Stage 0 decision records, and the Plan line is corrected with GC-8's Stage 0 evidence |
| MD-13 Blueprint v0.1 baseline | Approved | Plan 11.3; Readiness |
| D1a official repository | `sungjenwoo/Kairuu` (your message, 19 Oct 2026) | Plan 2.1; Roadmap; Readiness section G |

Critical paths stay covered by named tests whatever the coverage figure: T16 and T17 (D4), the Stage 1b D5 suite, T18 and T19. A coverage percentage is never treated as proof of safety.

## E. Inventory reconciliation: 316 → 318, and the rev 7 change

The inventory has 318 items: 316 in rev 3, plus 2 added in rev 4. Between rev 3 and rev 7, 59 rows changed status, each traced to a recorded decision or a new source line. No row was dropped.

| Status | Rev 3 (316 rows) | Rev 7 (318 rows) | Change |
| --- | --- | --- | --- |
| Complete | 28 | 67 | +39 |
| Pending your decision | 68 | 13 | −55 |
| Pending a condition | 0 | 13 | +13 |
| Deferred | 212 | 217 | +5 |
| Not applicable | 7 | 7 | 0 |
| Blocked by missing evidence | 1 | 1 | 0 |
| **Total** | **316** | **318** | **+2** |

**The 59 changed rows:**

| From | To | Rows | Why |
| --- | --- | --- | --- |
| Pending your decision | Complete | 39 | 38 by your G1 decisions of 19 Oct 2026 (rev 4); 1 by your choice of `Kairuu` (RP-G-06, rev 7) |
| Pending your decision | Pending a condition | 13 | Decided, but the wording waits for GC-1/GC-2 or a later gate (GC-5 to GC-8) |
| Pending your decision | Deferred | 4 | Decided with a later due point (PLAN-S0-06a, RP-D-13 for D26, BP-W03, BP-W11) |
| (new row) | Deferred | 2 | PLAN-1A-T19 (new T19 checkbox for D25) and RP-S5-02c (R-10/R-17 split out, MD-07b) |
| Deferred | Pending your decision | 1 | RP-G-10: the S0 gate requires your GitHub plan check before Stage 0 (rev 5) |

Every row with its evidence is on the workbook's "Reconciliation 316-318" sheet.

**Rev 7 changes (20 Oct 2026):**

- RP-G-06 is Complete: you chose `sungjenwoo/Kairuu`. Account ownership stays open under RD-03.
- Wording only: RP-G-08 and PLAN-113-D3 now name `kairu` and `kairu-claude` as the repositories to decide; PLAN-S0-08 evidence updated.
- The Roadmap is relabelled rev 2.7 in the inventory.
- Risks sheet aligned with the live Readiness Plan: R-08, R-09, R-10, R-17, R-B1, R-B2, R-B5 and R-B6.

**Agreement check:** the workbook's Summary formulas, recalculated, give 67 / 13 / 13 / 1 / 217 / 7 = 318 and report "OK". The CSV in the Project was re-exported from the same sheet and gives identical counts.

## F. Conflict and risk audit

Of the 47 registered conflicts, 32 are fixed, 9 wait for a condition, 1 is open, 4 are deferred and 1 is not applicable. This pass found five new inconsistencies, none of which changes a safety rule.

### Registered conflicts not yet fixed

| # | Conflict | Status | Closes when |
| --- | --- | --- | --- |
| 1 | Guardian scope (Arch §3, §10 vs Plan 4.11) | Waits for GC-1 | P2, P4 applied |
| 2 | Monitors absent from the Arch §5.3 roster | Waits for GC-1 | P3 applied |
| 10 | Terms five-plane, Control Plane, L0–L4 | Waits for GC-1 | P1, P5, P5a, P11 applied |
| 39 | Plan 9.2 hosted relay | Waits for GC-2 | P6 applied |
| 40 | Stage 2.5 prerequisites omit D20, D24 | Waits for GC-2 | P7 applied |
| 42 | Plan's Goal 1 wording narrower than G1 | Waits for GC-2 | P8 applied |
| 46 | Step 4 check 4 vs phased features | Waits for GC-2 | P9 applied (and the §14 note if needed) |
| 47 | Architecture lacks an ADR-010 reference | Waits for GC-2 | P10 applied |
| 32 | Rollback for Stages 4, 5, 6b | Waits for GC-7 | Each of those task lists |
| 14 | D6 recorded only as "stands unless you object" | **Open** | You state D6 (RD-07) |
| 16 | D26 audit retention | Deferred | By Stage 2.5 |
| 33 | Numeric targets | Deferred | Measured baselines (GC-8) |
| 34 | Backup policy finalized in Stage 0 | Deferred | Stage 0 deliverable RC-09, with BK-1 |
| 35 | Stages 3–8 at outline level | Deferred | Detailed when Stage 2 closes |

### New findings in this pass

| ID | Finding | Effect | Handling |
| --- | --- | --- | --- |
| F-1 | `Kairuu` is public, while D1 says the official repository is private | Anything pushed now is world-readable and stays in history | RC-01 must run before any push of project documents or device details (section K, step 3) |
| F-2 | Plan Stage 0 promises branch protection and GitHub secret scanning on a private repository; on GitHub Free neither is available | A Stage 0 completion item could not pass as written | P13, P14 and your RD-09 choice |
| F-3 | Plan D3 says Python 3.12; this review recommends 3.14 | RC-08 cannot be specified until you choose | RD-06 / RD-15 |
| F-4 | Plan Stage 1a line still reads "(proposed: 90%)" after MD-12 confirmed the target | Wording only | Corrected with GC-8's Stage 0 evidence; already written into the drafted decision records |
| F-5 | The superseded review's sections 5.2 and 5.5 still name `kairu` as the target | Could mislead a later reader | Superseded notice on the review (section L) |

### Risks

All controls below are documented only; none is implemented. Statuses follow the live Readiness Plan.

| Risk | Status now | Due | Note |
| --- | --- | --- | --- |
| R-04 Key or token leaks | Mitigated by design | Stages 0, 1a, 1b | Heightened while `Kairuu` is public; on GitHub Free the scanner must be the CI and pre-commit fallback |
| R-08 Monitor gains authority | Mitigated by design (D21 decided) | Stage 7 | Wording applied under GC-1 |
| R-09 PC fails, local data lost | Partially mitigated (D24, D25 decided; BK-1 and D18 open) | Stage 1a | No verified off-PC copy until T19 passes |
| R-10 Costs grow unnoticed | Residual, deferred (MD-07b) | Stage 1b review | GC-6 sets the threshold and tolerance |
| R-17 Approval fatigue under D5 | Residual, deferred (MD-07b) | Stage 1b review | GC-5 measures it |
| R-B1 PC loss before backups | Addressed by D25 option 2 | Stage 1a | Exposure is test history only if the BK-1 rule holds |
| R-B2 Stolen PC before disk encryption | Addressed by A6 | Before Stage 1b | D18 method open |
| R-B3 Lost backup key | Deferred | Stage 1a (with BK-1) | See section H |
| R-B6 Backups fail silently | Control proposed (BK-1) | Stage 1a | Needs your BK-1 approval |

**Proposed new risks, for your acceptance or correction (not yet in the register; a third, R-B8, is in section H):**

- **R-18, unenforced review rule.** On a private GitHub Free repository, "nothing merges to `main` without your review" is a written rule, not an enforced protection. Control: GitHub Pro or Team, or the rule in CLAUDE.md plus Claude Code never pushing to `main`. Residual on Free: a mistaken direct push is possible.
- **R-19, third-party prompt text.** The ADR-012 persona files are written by others and could steer Claude Code. Control: manual review, a pinned commit, autonomy wording removed, Claude Code's own permission settings deciding what may run, and no install scripts. Applies only if you choose D27 option A.

## G. Tests G-01 to G-09 and T19: designed, not implemented

All eleven tests are designed in Plan v1.3.8; none is implemented, run or passed. No code exists. The G tests stay in Stage 7 and T18/T19 in Stage 1a; nothing moves into Stage 0.

| Test | What it proves | Stage | Designed | Implemented | Run | Failure consequence | Depends on |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G-01 | A missing or revoked signal shows "Unavailable" and is never reported safe | 7 | Yes (Plan 4.11) | No | No | Area stays disabled | Each area's integration |
| G-02 | A monitor cannot request a grant, call the Action Gateway, write policy or import core internals | 7 | Yes | No | No | All monitoring disabled; stop rule 11.2 | ADR-003; architecture import test |
| G-03 | Duplicate, stale and contradictory observations give one alert, labels and no merged verdict | 7 | Yes | No | No | Area stays disabled | Replay harness |
| G-04 | No monitored content leaves the PC except D5-approved sends | 7 | Yes | No | No | All monitoring disabled | Egress gate (Stage 1b) |
| G-05 | Degraded states never show "protected" or "safe" | 7 | Yes | No | No | Area stays disabled | Health panel |
| G-06 | Every finding carries source, time, evidence, classification, confidence and skipped checks | 7 | Yes | No | No | Area stays disabled | Evidence format |
| G-07 | A mislabelled "false alarm" stays uncertain and changes no rule | 7 | Yes | No | No | RecallOps changes to Guardian frozen | ADR-009 (Stage 3) |
| G-08 | Enabling one area leaves the others disabled | 7 | Yes | No | No | Readiness records corrected first | Per-area records |
| G-09 | Every earlier suite (1a–6, including D4, D5, D9) still passes with monitoring on | 7 | Yes | No | No | Monitoring disabled until fixed | All earlier suites |
| T18 | A failed upgrade rolls back to the previous release and snapshot; nothing runs twice | 1a | Yes (ADR-010) | No | No | Stage 1a not accepted | Tagged releases, snapshot code |
| T19 | An encrypted backup on your drive restores on a clean install: missions and audit chain identical, procedure followed step by step, no secrets in it | 1a | Yes (D25 option 2) | No | No | Stage 1a not accepted | BK-1 approved; drives; key mode (BK-a) |

**Audit notes:**

- G-02, G-04 and G-09 are cross-cutting: one failure disables all monitoring. G-01, G-03, G-05, G-06 and G-08 restrict one area.
- Passing one area's tests never marks another area ready (G-08 and the per-area readiness records).
- T19 needs BK-1 first, because D25 requires the implementation and recovery procedure documented before any backup code. BK-1 also proposes tests B1–B5 for the Stage 1a task list (section H).
- Evidence for each test, when it runs: the CI run link and commit, the saved output, and the status ledger entry (Plan 8.3). A test counts as passed only with that evidence.

## H. Backup and recovery

BK-1 is proposed, not approved, and nothing in it is built. It must be approved before the Stage 1a task list, because D25 requires the implementation and recovery procedure documented before any backup code. Your D24 boundary is unchanged: encrypted before writing, drives you control only, no cloud copy, no secrets.

### BK-1 in brief

- **Every run ends in a recorded result:** SUCCESS, FAILED with a reason, or SKIPPED with a reason. The record goes to the audit ledger and the status view, with the drive's volume ID, the archive's SHA-256, and the mission-log and audit-chain head hashes at snapshot time.
- **Only a fully checked run counts as "last verified":** encrypted before write, secret-exclusion check clean, read-back hash matching, and the Verifier's independent re-read (V2) passed.
- **Checks and alerts:** the hub checks staleness hourly and at every session start. Amber after 26 hours without a verified backup, red after 48. A banner on the web page, a status line in the command line, and a session-start notice you must acknowledge when red. No email or off-PC service (D5).
- **Missed runs:** PC off or asleep → runs at next start, recorded late. Drive absent → SKIPPED, retried hourly and on reconnect. Off-site drive B: amber at 7 days, red at 30.
- **Failed runs:** two retries for transient write errors; a hash mismatch deletes the archive and retries once. An encryption or secret-exclusion failure stops backups until you acknowledge it and is logged as an incident.
- **While red:** normal work continues, but Kairu refuses any upgrade or data-format change until a fresh verified off-PC backup exists.
- **The backup job** runs under a standing grant you approve, limited to writing encrypted archives to registered drives. Guardian checks and logs every run.

**Your choices inside BK-1:**

| # | Choice | Options | Recommended |
| --- | --- | --- | --- |
| BK-a | Encryption key | (a) public-key: the hub holds only the encrypting key; the decryption key stays off the PC; (b) a passphrase in Windows Credential Manager | (a): a stolen PC cannot read the backups |
| BK-b | Drives at the first backup | (a) both drives; (b) drive A first, drive B within 30 days | (a) |
| BK-c | Notification | (a) banner, status line, session-start check; (b) the same plus a Windows desktop notification (a small new feature) | (b) if you accept the feature, else (a) |
| BK-d | At red status | (a) block upgrades and format changes only; (b) also pause new missions after 7 days | (a) |
| BK-e | Restore drills | (a) monthly; (b) at each stage gate | (a) |
| BK-f | Where the decryption key's copies are kept | (a) two printed recovery sheets, one at home and one with drive B; (b) your password manager plus one printed sheet | (a): fully offline |

Proposed Stage 1a tests beside T19: **B1** drive absent gives SKIPPED and a banner, then runs on reconnect; **B2** a corrupted archive is never counted as verified; **B3** a planted fake secret makes the backup refuse, writing nothing; **B4** 48 hours stale turns red and blocks an upgrade; **B5** rotation never deletes the last verified archive.

### Key recovery

- With BK-a (a), the decryption key is created once, with you present, and never stored on the hub. Where its copies are kept is your choice BK-f: (a) two printed recovery sheets, one at home and one with drive B (recommended, fully offline); or (b) your password manager plus one printed sheet. If your password manager syncs to a cloud service, (b) puts the key there, though never the backups themselves.
- The monthly restore drill proves the key still opens the newest archive. A drill that cannot decrypt is a failed restore test.
- If one copy of the key is lost, a new key pair is made, the next backup uses it, and the old archives stay readable with the surviving copy until they rotate out.
- If every copy is lost, every backup is unusable (R-B3). Kairu then behaves as in "both lost" below, and says so.
- Secrets (the Kairu PIN, API keys) are never in a backup. They are re-entered after a restore from your password manager, and the PIN is re-set.

### Restore acceptance criteria (T19 and every drill)

1. Restore on a clean install by following the written procedure step by step, with no undocumented step.
2. The restored mission log and audit chain match the head hashes in the backup record.
3. The audit chain verifies end to end.
4. A scan of the archive finds no secret.
5. The restored hub runs no action twice (the idempotency rule; full proof at Stage 2.5).
6. The time taken and any deviation are recorded in the stage report.

Any failed criterion fails the drill: archives since the last good restore are marked unproven, the status turns red, and upgrades are blocked until a drill passes.

### If the PC and the backups are both lost

- **With BK-b (a),** a fire or theft at home that takes the PC and drive A still leaves drive B. Losing all three means the mission log and audit ledger are gone.
- **What survives:** code and decision records on GitHub, the documents in your Claude project, and secrets in your password manager.
- **Recovery:** reinstall Windows with disk encryption, install the tagged release, start a new audit ledger whose first record states the earlier chain was lost and from when, and re-run the Stage 1a acceptance tests. Kairu never presents the history as continuous.
- **This is a residual risk of D24** (no cloud copy). Proposed as **R-B8** for your acceptance: "Loss of the PC and both backup drives loses mission and audit history."

### Is a 24-hour recovery point measurable?

Yes, for drive A, from the records themselves. The recovery point at any moment is the age of the last verified backup, computed from the audit ledger. The status view shows it, and the amber alert at 26 hours flags any miss within two hours of the 24-hour point.

- It is a target, not a guarantee: if the PC is off or drive A is absent, the age exceeds 24 hours and Kairu reports that honestly.
- For drive B the recovery point is days (alerts at 7 and 30 days), by design.
- The Stage 1a report gives the measured maximum age over the stage, so the target is checked against real data.

## I. GitHub and environment readiness

Not ready: account ownership and your GitHub plan are unverified, and nothing on your PC has been inspected. The public GitHub facts and the Python toolchain are checked.

### Repositories and ownership

| Repository | Visibility (checked 19 Oct 2026) | Contents | Ownership | Planned |
| --- | --- | --- | --- | --- |
| `sungjenwoo/Kairuu` | Public | Empty: no branches, tags or commits | Unverified | Official repository; make private (RC-01) |
| `sungjenwoo/kairu` | Public | Empty | Unverified | Your D1c choice; archive recommended (RC-06) |
| `sungjenwoo/kairu-claude` | Public | Empty | Unverified | Your D1c choice; archive recommended (RC-06) |

Ownership is not inferred from the names. **Evidence you give (RD-03):** the username shown when you are signed in to GitHub, and that each repository's Settings tab is visible to you (only admins see it).

### GitHub plan facts (public documentation, checked 19–20 Oct 2026)

Your own plan, billing settings and payment method are **unverified**. A read-only look at github.com/settings/billing, by you or with your go-ahead, comes before any dependent change.

| Protection or cost | GitHub Free, private personal repository | GitHub Pro | Team or Enterprise organization | Source |
| --- | --- | --- | --- | --- |
| Branch protection on `main` (RC-03) | Not available (public repositories only) | Available, with required reviewers | Available | [Branch protection rule](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule); [GitHub's plans](https://docs.github.com/en/enterprise-server@latest/get-started/learning-about-github/githubs-plans) |
| GitHub secret scanning (RC-05) | Not available for user-owned private repositories | Not included | With GitHub Secret Protection, US$19 per active committer a month | [About secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning); [Secret Protection](https://github.blog/changelog/2025-03-04-introducing-github-secret-protection-and-github-code-security/) |
| Actions minutes (RC-04) | 2,000 a month included | 3,000 a month included | Plan-dependent | [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions); GitHub's plans |
| Rate beyond the quota | Windows US$0.010 a minute; Linux US$0.006 | Same | Same | GitHub Actions billing |
| No payment method on file | Usage stops at the quota; no charge | Same | Same | GitHub Actions billing |
| Plan price | US$0 | **Not verified**: the public pricing page does not list Pro | Team listed at US$4 per user a month for the first 12 months (pricing page, 20 Oct 2026) | [GitHub pricing](https://github.com/pricing) |

**Your protection options (RD-09):**

1. **Private on Free with fallbacks.** No cost. Branch protection becomes a written rule only (proposed risk R-18). Secret scanning by a pinned CI scanner plus a local pre-commit hook.
2. **Private on Pro with the CI scanner and hook.** Enforced branch protection; a monthly cost you approve after reading the price on your billing page.
3. **Organization on Team plus Secret Protection.** Strongest, highest cost; needs moving the repository to an organization.
4. **Keep `Kairuu` public.** Free protections and scanning, but every document and decision is public. Not recommended: it contradicts D1's reason for going private.

Recommended: option 2 if the Pro price suits you, otherwise option 1. A written rule is never reported as an enforced protection.

### Python and tooling

| Item | Status | Note |
| --- | --- | --- |
| Python version (D3) | Your choice | 3.12 gets security fixes only, to Oct 2028; 3.13 to Oct 2029; 3.14 gets bug fixes to Oct 2030 ([Python versions](https://devguide.python.org/versions/)) |
| Python 3.14 compatibility | Checked 19 Oct 2026 | pytest, Hypothesis, coverage, ruff and mypy each have a Windows build for 3.14 or are pure Python |
| Git and Python on your PC | Not inspected | Installed under RC-08 only with your separate approval, from official installers |
| Secret scanner for the fallback | Choice deferred to RC-05 | A pinned open-source scanner; detect-secrets was run here on the drafted files: 0 findings |
| OpenJarvis | Not used in Stage 0 | Optional local-model engine later (ADR-002); supports Python 3.10–3.13 only, so a 3.14 choice is checked again when a local model is evaluated |

## J. Stage 0 change register RC-01 to RC-11

None of the eleven changes is authorized. Each needs its own go-ahead in section M; authorizing Stage 0 does not authorize any of them by itself.

| ID | Exact action | Permissions | Cost | Reversible | Verification | Needs first | Authorization |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RC-01 | Change `sungjenwoo/Kairuu` from Public to Private | Repository owner or admin | None on Free; on Free it means no branch protection and no GitHub secret scanning | Yes: change back | Page shows Private; a signed-out visit returns not found | RD-03 account; RD-09 option; read-only billing check | Not given |
| RC-02 | Branch and pull request adding README, `.gitignore`, CLAUDE.md, decision records D1–D27 and ADR-000 to ADR-012 (drafted, section L); you merge | Write access; your merge | None, apart from CI minutes once RC-04 exists | Yes: revert | You review the diff; files on `main`; merge is yours | GC-1 and GC-2 satisfied; S0; RC-01 | Not given |
| RC-03 | Protect `main`: pull request with your approval, no force-push, no deletion | Owner or admin | Needs Pro, Team, or a public repository | Yes: remove the rule | A test push straight to `main` is rejected | RC-02; RD-09 | Not given |
| RC-04 | CI workflow running the empty test suite on a Windows runner, on pull requests | Write access; Actions enabled | Draws on included minutes; no charge without a payment method | Yes: delete the workflow | A green run, linked with its commit | RC-02; RD-10 | Not given |
| RC-05 | Secret scanning: GitHub's if your plan has it, otherwise a pinned scanner in CI plus a local pre-commit hook | Owner/admin, or write access for the fallback | Fallback free; GitHub's needs Team plus Secret Protection | Yes | A planted fake key is caught; output saved | RC-02; RC-04 for the CI route; RD-09 | Not given |
| RC-06 | Archive `sungjenwoo/kairu` and `sungjenwoo/kairu-claude`; never delete | Owner or admin of each | None | Yes: unarchive | Both show Archived; `Kairuu` unaffected | D1c; RD-03 | Not given |
| RC-07 | Read-only listing of folders you name, looking for Kairu copies | Your go-ahead and this chat linked to your computer | None | Not applicable (read-only) | A report of what was found | D1b, if you choose it | Not given |
| RC-08 | Install Git and the Python version you choose (D3) from official installers; project virtual environment with pytest, Hypothesis, coverage, ruff, mypy | Administrator rights on your PC | Free tools; disk space | Yes: uninstall | Version commands print the expected versions; the empty suite runs | D3 explicit; S0 | Not given |
| RC-09 | Draft the client API contract, device model, remote-access threat model, D5 classification policy and backup policy (A4 plus BK-1) | None | None | Drafts only | Your review and approval of each | S0 | Not given |
| RC-10 | Pull request adding the reviewed persona files (pinned commit 4e3ac3ca, MIT notice kept, autonomy wording removed) under `.claude/agents/` | Write access; your merge | None | Yes: revert | File list matches ADR-012 and the pinned commit | D27 option A; RC-02 | Not given; stays proposed until you decide |
| RC-11 | Pull request adding copies of the project documents (Blueprint, Architecture, Plan, Roadmap, Readiness Plan, G1 record, inventory CSV) under `docs/source/`, after a personal-data scan | Write access; your merge | None | Revert removes it from `main`, but history keeps a copy, so privacy comes first | Diff reviewed by you; scan output saved | RC-01 done; RC-02; GC-1 and GC-2 applied | Not given |

**Order constraints:** RC-01 before RC-02 and RC-11, because `Kairuu` is public. RC-02 before RC-03, RC-04, RC-05 and RC-10. Nothing in this register changes your PC except RC-07 (read-only) and RC-08.

## K. Stage 0 execution plan

Thirteen steps (0 to 12), run in order, only after you authorize Stage 0 and each step's own change. Stage 0 builds records and tooling, never product code, and authorizes no later stage.

| Step | Action | Who | Prerequisites | Acceptance and evidence | Rollback | Cost | Its own go-ahead |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | Check gate S0: GC-1 and GC-2 satisfied, MD-15 answered, GitHub plan verified, MD-16 given | Claude | This package answered | A short S0 record listing each item and its evidence | — | None | No (it is the check) |
| 1 | Read your plan, included minutes and payment method on the billing page | You, or Claude with your go-ahead (read-only) | None | Plan name, minutes, payment-method yes or no, recorded | — | None | Yes, if Claude looks |
| 2 | Settle local copies: your statement, or a read-only listing (RC-07) | You or Claude | D1b answered | Statement or listing report | — | None | RC-07 |
| 3 | Make `Kairuu` private | You or Claude | Steps 0–2; RD-03 | Page shows Private; signed-out visit returns not found | Change back | None | RC-01 |
| 4 | Archive `kairu` and `kairu-claude` | You or Claude | D1c = archive | Both show Archived | Unarchive | None | RC-06 |
| 5 | First pull request from branch `stage0/records`: the drafted files | Claude Code; you merge | Step 3; GC-1, GC-2 applied | Diff reviewed by you; scan output clean; files on `main` | Revert | None | RC-02 |
| 6 | Secret scanning: fallback scanner in CI plus a pre-commit hook, or GitHub's | Claude Code; you merge | Step 5; RD-09 | A planted fake key is caught; output saved | Revert | None on the fallback | RC-05 |
| 7 | CI workflow: empty suite on a Windows runner | Claude Code; you merge | Step 5; RD-10 | Green run linked with its commit | Delete the workflow | Included minutes only | RC-04 |
| 8 | Protect `main` | You or Claude | Step 5; plan supports it | A test push straight to `main` is rejected | Remove the rule | Pro or Team price, if chosen | RC-03 |
| 9 | Local toolchain on your PC | Claude, with you present | D3 explicit | Version commands; the empty suite runs locally | Uninstall | Free | RC-08 |
| 10 | Stage 0 design records: client API contract, device model, remote-access threat model, D5 classification policy, backup policy (A4 plus BK-1), scenario catalogue (§22.2), status ledger (F01–F27), GC-8 coverage target | Claude drafts; you approve each | Steps 5–7 | Each file merged after your review | Revert | None | RC-09 |
| 11 | Optional: persona files (RC-10); document copies (RC-11) | Claude Code; you merge | D27 option A; step 3 for RC-11 | File list and pinned commit match; scan clean | Revert | None | RC-10, RC-11 |
| 12 | Stage 0 completion review against every Stage 0 checkbox | Claude reports; you accept | Steps 0–11 as authorized | Stage report with linked evidence; your acceptance closes G0 | — | None | Your acceptance |

After step 12, the Stage 1a task list comes to you for a separate approval. Nothing of Stage 1a starts before that.

**Excluded from Stage 0:** product code; any Stage 1a, 1b or later work; the Stage 7 tests; any purchase, upgrade or paid feature without your approval; any install other than RC-08; any deletion of a repository or file.

**Stop conditions.** Work stops and comes back to you if:

- any Plan 11.2 stop rule applies;
- a repository turns out not to be yours, or is not empty;
- the billing page shows a step would be charged without your approval;
- a secret, credential or personal detail is found in any file meant for the repository;
- making `Kairuu` private fails, or anything would be pushed while it is public;
- a step needs a permission, feature or tool that was not authorized;
- a protection your plan lacks would have to be reported as enforced;
- CI would exceed the included minutes;
- any change would weaken a safety rule or let a component bypass Guardian authorization.

## L. Files updated and files prepared

Documentation only. No repository, GitHub setting or PC was changed, and nothing was committed or pushed.

**Live documents changed in this pass (19–20 Oct 2026):**

| Document | Change |
| --- | --- |
| Staged Implementation Plan v1.3.8 (rev 236) | D1 records `Kairuu` as your chosen repository; 11.3 D1 item rewritten. No GC-2 draft applied |
| Roadmap rev 2.7 | D1a chosen (`Kairuu`); D1c covers `kairu` and `kairu-claude`; MD-15 row |
| Goal 1 Readiness Plan, rev 2.1 (doc rev 154) | D1a ticked; D1c; MD-15; risk rows R-08, R-09, R-10, R-17; section P and change log point to this package |
| GC-1/GC-2 review (rev 10) | Superseded notice at the top; content kept as history |
| This package | New |
| Project: G1 decision record | MD-15 partly answered, MD-17 added, current revisions, open items before Stage 0 |
| Project: checklist inventory CSV | Re-exported from workbook rev 7 (318 rows) |

**Not changed, on purpose:** Architecture v1.1 (rev 55), and every GC-1/GC-2 target text, until you approve the drafts. The ADR register (rev 76).

**Prepared locally for your review, not committed:**

| File | Contents | Checks |
| --- | --- | --- |
| Workbook rev 7 | 13 sheets: inventory, conditions, risks, conflicts, decisions, acceptance, Stage 7 tests, RC-01 to RC-11, reconciliation, drafts, remaining decisions RD-01 to RD-15 | Formulas recalculated: totals equal rows ("OK") |
| First pull request draft (RC-02) | `README.md`, `.gitignore`, `CLAUDE.md`, `docs/decisions/` (D1–D27 plus an index with the GC-8 target), `docs/adr/` (ADR-000 to ADR-012 plus an index) — 45 files | detect-secrets: 0 findings; pattern scan for keys, tokens, emails and phone numbers: none; your name byline removed from the ADR export |

**Before RC-02 runs:** if you approve changes to D3, D6, D7, D27 or the drafts, the decision files are regenerated from the live Plan so they match it exactly. The ADR files keep each ADR's recorded status, with ADR-012 as proposed. The draft holds no device details beyond what the decisions name (Windows 11 Home PC, Windows laptop, Android phone), and it goes into the repository only after RC-01 makes it private.

## M. Master decision and authorization form

Tick what you approve, here or in a reply quoting the item IDs. Every box starts unticked, and nothing is assumed from silence. Each change is authorized on its own; one tick never covers another.

### 1. GC-1 drafts (Architecture)

- [ ] P1 five-plane wording — approved
- [ ] P2 Guardian row and note — approved
- [ ] P3 note after the §5.3 roster — approved
- [ ] P4 §10 lead — approved
- [ ] P5 routing levels L0–L4 — approved
- [ ] D-P5 option B: L0 only Low-tier reversible operations (recommended)
- [ ] D-P5 option A: any operation meeting the L0 definition
- [ ] P5a routing records, cost and latency, independence — approved
- [ ] P11 §5.4 comment — approved

### 2. GC-2 drafts (documentation corrections)

- [ ] P6 Plan 9.2 row — approved
- [ ] P7 Stage 2.5 prerequisites — approved, with D19 kept (recommended)
- [ ] P7 Stage 2.5 prerequisites — approved, with D19 dropped
- [ ] P8 change-log append — approved
- [ ] P9 Step 4 check 4 — approved
- [ ] P10 §12.3 ADR-010 paragraph — approved
- [ ] P12 status note — approved, label v1.2 (recommended)
- [ ] P12 status note — approved, label "v1.1 (revised)"
- [ ] P13 Plan 4.6 rows — approved
- [ ] P14 Stage 0 Builds list — approved

### 3. Repository decisions (MD-15)

- [ ] RD-03: `sungjenwoo` is my GitHub account and owns `Kairuu`, `kairu` and `kairu-claude`
- [ ] D1b: no Kairu files on my PC or laptop need preserving
- [ ] D1b: list these folders read-only first (RC-07): \_\_\_\_
- [ ] D1c: archive `kairu` and `kairu-claude` (recommended)
- [ ] D1c: leave `kairu` and `kairu-claude` as they are

### 4. D3, D6, D7

- [ ] D3: Python 3.14 (recommended)
- [ ] D3: Python 3.12
- [ ] D3: Python 3.13
- [ ] D6: local web page on localhost plus a command line, as written
- [ ] D7: Windows session plus a Kairu PIN for High tier, as written

### 5. GitHub plan

- [ ] RD-10: my plan is \_\_\_\_; included minutes \_\_\_\_; payment method on file: yes / no
- [ ] RD-10: Claude may look at my billing page read-only instead
- [ ] RD-09 option 1: private on Free with fallbacks (branch rule written, not enforced)
- [ ] RD-09 option 2: private on Pro (I approve its monthly cost of \_\_\_\_)
- [ ] RD-09 option 3: organization on Team with Secret Protection (I approve its cost of \_\_\_\_)
- [ ] RD-09 option 4: keep `Kairuu` public (not recommended)

### 6. Agent personas (D27, ADR-012)

- [ ] Option A: development-time helpers only, led by the Agents Orchestrator under my approval (recommended)
- [ ] Option B: not used

### 7. Backup procedure (needed before the Stage 1a task list, not before Stage 0)

- [ ] BK-1 approved, with BK-a (a), BK-b (a), BK-c (b), BK-d (a), BK-e (a), BK-f (a) (recommended)
- [ ] BK-1 approved with these changes: \_\_\_\_

### 8. Proposed risks

- [ ] R-18 (unenforced review rule on GitHub Free) added to the register
- [ ] R-19 (third-party persona prompt text) added to the register
- [ ] R-B8 (loss of the PC and both backup drives) added and accepted as a residual risk of D24

### 9. Stage 0 changes, each separately

- [ ] RC-01 make `Kairuu` private
- [ ] RC-02 first pull request with the drafted files
- [ ] RC-03 protect `main` (only if my plan supports it)
- [ ] RC-04 CI on a Windows runner
- [ ] RC-05 secret scanning (GitHub's or the fallback)
- [ ] RC-06 archive `kairu` and `kairu-claude`
- [ ] RC-07 read-only folder listing
- [ ] RC-08 install Git and Python on my PC
- [ ] RC-09 Stage 0 design records
- [ ] RC-10 persona files (only with D27 option A)
- [ ] RC-11 copies of the project documents, after RC-01

### 10. Stage 0 authorization (MD-16), separate from everything above

- [ ] I authorize Stage 0, limited to the changes ticked in part 9, once gate S0 is met. This does not authorize Stage 1a or any later stage.
- [ ] Not yet: wait.

Signed: \_\_\_\_ · Date: \_\_\_\_

## Final status

**NOT YET READY**

Stage 0 cannot start yet. Not met:

1. **GC-1 and GC-2:** P1–P14 and P5a are drafted, not approved, and not applied. Conflicts 1, 2, 10, 39, 40, 42, 46 and 47 stay open until they are.
2. **MD-15:** account ownership, D1b and D1c are unanswered. D3, D6 and D7 are not stated explicitly.
3. **GitHub plan:** your plan, minutes and payment method are unverified, and no protection option (RD-09) is chosen.
4. **Repository visibility:** `Kairuu` is public, so RC-01 must come before any push.
5. **MD-16:** Stage 0 and each of RC-01 to RC-11 are not authorized.

**The smallest set that would make it ready:** your ticks in section M parts 1–5 and 9–10. After that, Claude applies the drafts, re-runs the audit, and confirms gate S0 with evidence before step 3 of section K. D27 (part 6) is needed only for RC-10. BK-1 (part 7) is needed before the Stage 1a task list, not before Stage 0.

Goal 1: "Approved with conditions GC-1 through GC-8" (19 Oct 2026); GC-3 and GC-4 satisfied; GC-1 and GC-2 drafted, not satisfied; GC-5 to GC-8 due at later gates.

Stage 0 authorization: not granted.

## Sources

Kairu documents, read live 19–20 Oct 2026: Architecture v1.1 (rev 55); Plan v1.3.8 (rev 236); Roadmap rev 2.7; Readiness Plan rev 2.1; ADR register (rev 76); workbook rev 7.

Public pages, checked 19–20 Oct 2026:

- [Managing a branch protection rule](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule) — GitHub Docs
- [About GitHub's plans](https://docs.github.com/en/enterprise-server@latest/get-started/learning-about-github/githubs-plans) — GitHub Docs
- [About secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning) — GitHub Docs
- [Introducing GitHub Secret Protection and GitHub Code Security](https://github.blog/changelog/2025-03-04-introducing-github-secret-protection-and-github-code-security/) — GitHub changelog
- [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) — GitHub Docs
- [GitHub pricing](https://github.com/pricing) — GitHub
- [Status of Python versions](https://devguide.python.org/versions/) — Python Developer's Guide
- [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) — GitHub (pinned commit 4e3ac3ca)
