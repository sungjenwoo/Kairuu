# Kairu Goal 1 — Architecture Readiness Plan

Oct 19, 2026 · @saitej

## Status and outcome

Goal 1 is ready for your review, but not approved or complete. Steps 1 to 4 are finished as documents, and Step 5 holds the final package: readiness report, change log, approval checklist and Stage 0 checklist. Nothing is implemented, no code exists, and Stage 0 is not authorized. Kairu v0.2 material was not available, so no v0.2 comparison is claimed. The ADR register (*Kairu — Architecture Decision Records*) is the central record of decision status.

Goal 1 assembles and reviews five items for your decision at gate G1. Goal 1 does not itself authorize Stage 0; Stage 0 requires separate, explicit authorization. The package is:

- **Glossary and component map** — one name and one meaning for every part of Kairu
- **Risk register** — every material risk with a control, an owning stage, or an accepted-risk note
- **Decision register and decision briefings** — the ADRs and open decisions, with unresolved items clearly marked; D21 may be decided at G1 or explicitly deferred to Stage 7 under the interim rule
- **Architecture v1.1 draft and staged plan** — the existing draft to review, correct if needed, and either approve, approve with conditions, or not approve; it is not a new artifact produced by Goal 1
- **G1 sign-off record** — your decision, dated, with any conditions and accepted risks

## How to work through it

Work the steps in order, because each one feeds the next. Claude (in Chat) drafts every output; you make only the decisions that need your preference or authorization, gathered into one consolidated review at Step 5.

1. **Reconcile** the two documents into one vocabulary (input: Blueprint v0.1, Architecture v1.0).
2. **Review risks** against that reconciled design (input: Step 1 outputs).
3. **Decide D21 and record ADRs** for every choice the review forced (input: Steps 1–2).
4. **Review the existing Architecture v1.1 draft and staged plan** against Steps 1–3; record required corrections without treating them as approved.
5. **Make the Goal 1 decisions** in one review session; record approvals, conditions, rejections and deferrals. Approval of the architecture does not authorize Stage 0.

Where to keep the outputs: in this Project for now, then committed to the repo's decision-record folder once Stage 0 creates it. No code is written during Goal 1.

## Step 1 — Reconcile architecture versions and terminology

Step 1 ends with one glossary and one component map that both documents agree with, so every later step uses the same words.

Tasks:

- [x] List every named component, role, mode and policy in Blueprint v0.1 and Architecture v1.0
- [x] Mark each term as matching, renamed, conflicting, or present in only one document
- [x] Pick one canonical name per item and note the retired synonyms
- [x] Draw the component map: Reasoning & Decision brain, Orchestration brain, Guardian (authorization), risk-tier policy engine, memory/RecallOps, device clients, cloud-provider gateway, audit log, secret store
- [x] List every behavioural conflict between the two documents (not just naming) for Step 3

Glossary template (one row per term):

| Canonical term | Definition (one sentence) | Retired names | In Blueprint v0.1 | In Arch v1.1 | Conflict to resolve |
| --- | --- | --- | --- | --- | --- |
| Master | The authenticated person who controls the deployment | — | Master | Master | None |
| Mission → Task → Action | A delegated goal, a bounded unit of work inside it, and a concrete tool operation | — | Same | Same (§4.4) | None |
| Coordinator | The single front door: holds the session and the situation board, and picks the reasoning depth | — | Coordinator | Coordinator (§3) | None |
| Mind | Brain 1, Reasoning & Decision: decides what should happen and why, and writes the Decision Package | "Reasoning & Decision" stays as the name of the responsibility | Reasoning & Decision | Mind (§4.3) | Naming only |
| Conductor | Brain 2, Orchestration: decides how, when and by whom approved work runs | "Orchestration" stays as the name of the responsibility | Orchestration | Conductor (§4.4) | Naming only |
| Decision Package | Mind's plan contract, bound to a plan hash that every grant refers to | — | — | §4.5 | Architecture only; no conflict |
| Guardian (authority core) | The only authority: identity, policy, grants, approvals, Safe Mode, emergency stop and audit; deterministic, a separate process, fails closed | Safety Controller; "Control Plane" (unconfirmed, ADR-001) | Safety Controller | Guardian (§10) | Wider protection scope pending D21 (ADR-003) |
| Guardian monitors | Read-only parts that observe, detect and report under Guardian's policies, with no authority | Sentinel (v1.3.3, retired) | — | Not yet (Plan 4.11) | Pending D21 (ADR-003) |
| Risk tiers | Low and Medium run in scope, High needs confirmation, Critical is blocked with no approval path | — | Provisional default | §10.3 | Resolved by D4 (ADR-004) |
| Action Gateway | The enforcement point that re-checks the grant before every action | — | — | §9.3 | Architecture only; no conflict |
| Tool Registry | The catalogue of tools with schemas, scopes, risks and constraints | — | Tool registry | §9.1 | None |
| Verifier | An independent checker with levels V0–V4; never the component that did the work | — | Acceptance and verification | §3 (Assurance) | None |
| RecallOps | Kairu's own loop for diagnosing mistakes, testing corrections and validating lessons | — | RecallOps | §13.3 | Uncertain reports (ADR-009) |
| Memory item | A stored fact with provenance, trust label, confidence, freshness and state (candidate, confirmed or disputed) | — | Provenance; working memory | §6.2 | None |
| Ambient context | Temporary, permission-controlled observations kept in a separate buffer; off by default | Ambient buffer (storage name) | Ambient context | §3, §7.3 | None |
| Privacy classes | Public, personal, sensitive and secret | "Private-local" (retired) | — | §10.7, §5.7 | Resolved by D5 (ADR-005); the plan says "private" for personal |
| Egress gate | The single code path for every cloud-model request; it enforces D5 | Cloud-provider gateway | — | Model gateway (§12.2) | Naming: the plan's gate sits inside the model gateway |
| Routes: Reflex, Standard, Deep | The reasoning depth the cognitive router picks for each request | L0–L4 routing (unconfirmed) | Routing (§17.2) | §4.3 | ADR-001 |
| Seven planes | Five stacked layers plus two cross-cutting planes, Guardian and Assurance | "Five-plane" (unconfirmed) | — | §3 | ADR-001 |
| Hub, node, client | The hub holds state and authority; a node runs executors; a client shows state and sends commands | Primary device, satellite | — | §12.4 | Resolved (ADR-000) |
| Safe Mode; emergency stop | A restricted state when safety parts are unhealthy; an immediate halt that works with no model | — | Same | §10.6 | None |
| OpenJarvis | An outside local-first framework; a candidate local-model engine only | — | — | — | ADR-002 |
| Status terms | Designed, Planned, Implemented, Tested, Verified, Active, Degraded or unavailable | Blueprint labels map onto these | Implemented … not verified | Same labels | None |

Component map: the drawn map is the seven-planes figure in Architecture v1.1 §3. The components this plan names sit on it as follows.

| Component | Canonical name | Plane | Where |
| --- | --- | --- | --- |
| Reasoning & Decision brain | Mind | 2 Cognitive core | Arch §4.3 |
| Orchestration brain | Conductor | 3 Orchestration | Arch §4.4 |
| Guardian (authorization) | Guardian authority core | Cross-cutting: Guardian | Arch §10 |
| Risk-tier policy engine | Guardian policy engine (policy as code) | Cross-cutting: Guardian | Arch §10.3–10.4 |
| Memory and RecallOps | Memory service; RecallOps | 5 Knowledge & Memory; Assurance | Arch §6, §13 |
| Device clients | Clients, through the one client API | 1 Experience | Arch §12.4; Plan section 4 |
| Cloud-provider gateway | Model gateway with the egress gate | Model gateway layer (§12.2) | Plan 4.9 |
| Audit log | Guardian audit ledger (append-only, hash-chained) | Cross-cutting: Guardian | Arch §10, §12.3 |
| Secret store | Windows Credential Manager plus the secret broker | Execution, via Guardian | Arch §10.8 |

**Conflict register (final review, 19 Oct 2026).** Every conflict found between the Blueprint, Architecture, Plan, Roadmap and decision register is kept here, including those already fixed.

Classes:

1. Resolved by an explicit recorded decision.
2. Resolved by an approved architecture requirement. No row is in this class, because no architecture is approved yet.
3. Needs your decision.
4. Needs missing source material.
5. Documentation-only inconsistency.

| # | Conflict and where | Class | Status |
| --- | --- | --- | --- |
| 1 | Guardian scope: Arch §3 and §10 say Control & Safety; Plan 4.11 says overall protection authority | 3 | Open: D21 (ADR-003) |
| 2 | Monitors are absent from the agent roster in Arch §5.3, and the Proactive scout overlaps them | 3 | Open: D21; interim rule, monitors only observe (A0) |
| 3 | Critical tier allowed a "separate strong path" (Arch §10.2–10.3) | 1 | Fixed in Arch v1.1 per D4 |
| 4 | Money budgets on by default (Arch P9, §4.4–4.5, §5.4) | 1 | Fixed in Arch v1.1 per D9 |
| 5 | Private data was local-only (Arch §5.4, §5.7), against D5's per-send approval | 1 | Fixed in Arch v1.1 per D5 |
| 6 | RecallOps auto-promotion (Arch §13.3) against approval for Guardian corrections | 1 for the Guardian part (your v1.3.5 instruction); 3 for extending it to all learning | Open: ADR-009 |
| 7 | Windows Sandbox (Arch §12.2) is not available on Windows 11 Home | 1 (your confirmed PC edition) | Fixed: gate CG-1; method open (ADR-007) |
| 8 | Primary platform still listed as open (Arch §12.2) | 1 (D2) | Fixed |
| 9 | Cross-device relay at Stage 6 only (Arch §12.4), against the plan's hub with clients from Stage 2.5 | 1 (your stated device requirements) | Fixed |
| 10 | "Five-plane", "Control Plane", "L0–L4 routing" and "OpenJarvis foundation" appear in no Kairu document | 3 and 4 | Open: D23 (ADR-001, ADR-002); v0.2 material missing |
| 11 | Arch §16 wants voice and first integrations decided before Stage 1 code; the plan places them at Stages 4 and 2 | 3 | Open: ADR-008 |
| 12 | The Stage 7 local model was assumed, while D22a also allows rules only | 5 | Fixed in v1.3.6 |
| 13 | Decision records covered only D1–D12 | 5 | Fixed |
| 14 | D6, D13 and D15 status cells disagreed with 2.1 | 1 for D13 and D15 (your statements); 3 for D6 | D13 and D15 fixed; D6 stands unless you object |
| 15 | C1: gate G1 requires D21 now, while the plan needs it only by Stage 7 | 3 | Open |
| 16 | C2: Plan 4.6 offered cloud storage for backups, against D5 | 3 | Open: D24 (with D25 for backup timing and D26 for audit retention); interim rule, no cloud copy |
| 17 | C3: the Stage 2.5 restore test included memory, which is built in Stage 3 | 5 | Fixed: the memory restore test moved to Stage 3 |
| 18 | C4: Stage 7 required "Stages 1–6 stable", though 6b and 6c are optional | 3 | Open: it changes a stage dependency, so it needs you (checklist item 14) |
| 19 | Arch §14 placed F14 (isolated code) at Stage 2, before gate CG-1 | 5 | Fixed: code only after CG-1 |
| 20 | Arch §14 placed F22 (cross-device) at Stage 6, against the plan's 2.5 | 5 | Fixed |
| 21 | ADR numbering differed across the readiness plan, the plan's change log and the roadmap | 5 | Fixed: one numbering, ADR-000 to ADR-011 |
| 22 | The Arch status line and §16.3 read as if a v0.2 repository exists | 5 and 4 | Fixed: marked "not found" |
| 23 | The roadmap says the decision register is unavailable | 5 | Fixed: register linked and added to the Project |
| 24 | Blueprint §17 and §24 leave "monthly budget" open | 1 (D9) | Answered by D9; the blueprint stays the unchanged v0.1 baseline |
| 25 | The Arch §4.3 Reflex route uses a local model that does not exist before Stage 8 | 5 | Fixed: deterministic handlers until then |
| 26 | The artifact gallery still shows "v1.0" titles for the architecture and the plan | 5 | Not fixable through document edits; the documents themselves read v1.1 and v1.3.7 |
| 27 | No test exercised loop detection | 5 | Fixed: Stage 5 test added |
| 28 | A backup restore could bring back deleted memories | 5 | Fixed: Stage 3 test added |
| 29 | Roadmap C5: Architecture v1.1 approval is listed both at G1 and as a Stage 0 completion item | 3 | Open: proposed, approve at G1 and keep a Stage 0 check that the approval is recorded (checklist item 15) |
| 30 | Roadmap C7: the Stage 0 entry approval was listed after the Stage 0 work | 1 (your instruction that Goal 1 does not authorize Stage 0) and 3 for the gate design (A2) | Open: assumption A2, a separate entry gate S0 |
| 31 | Roadmap C8: repository selection was bundled with repository changes (Plan D1) | 1 (your instruction to keep them separate) and 3 for the exact split (A1) | Open: assumption A1, D1a–D1d |
| 32 | Roadmap M1: no rollback defined for Stages 4 and 5 or for moving the hub back from 6b | 3 | Open: assumption A5, each new capability can be switched off through reviewed configuration |
| 33 | Roadmap M3: no numeric targets for Stage 7 detection, Stage 8 improvement or backup recovery; the 90% coverage target is only proposed | 3 | Deferred: targets are set from measured baselines before each stage, not invented now |
| 34 | Roadmap M4: backup schedule, location, retention and key handling are unspecified | 3 | Open: assumption A4, with D24–D26 |
| 35 | Roadmap M5: Stages 3–8 are planned at outline level only | 5 | Accepted by the plan's design: they are detailed when Stage 2 closes |
| 36 | Roadmap M6 and A3: no consolidated risk review existed | 5 | Fixed: the Step 2 register below, for your acceptance |
| 37 | Roadmap C9: Plan section 5 says each stage depends on the one before it, but the Stage 3 prerequisites name Stage 2, not 2.5 | 3 | Open: checklist item 22 |
| 38 | Roadmap C10: leftover default-budget wording in Arch §5.8 ("hard stop at 100%") and §16.1 ("Set before paid services") | 1 (D9) | Fixed in Arch v1.1 to match D9 |

Earlier material checked: Project Nova: A JARVIS-Style AI Assistant (18 Oct 2026) is not Kairu v0.2. It uses none of the disputed terms, and Blueprint v0.1 excludes it as a source. No v0.2 material is available, so a v0.2 comparison is not claimed.

**Done when:** no term means two things, every component on the map has one name, and the conflict list is handed to Step 3.

## Step 2 — Complete material risk and safety review

Step 2 ends with a risk register where every material risk has a control, an owning stage, or a written accepted-risk note. "Material" means it could cause harm, data loss, a privacy leak, or an action you did not authorize.

Review each area against the reconciled design:

| Area | Key question |
| --- | --- |
| Action authority | Can any path run a High action without confirmation, or a Critical action at all? |
| Prompt injection | Can text Kairu reads (web pages, email, files, notifications) make it act? |
| Data leaving the device | Can private content or secrets reach a cloud AI without your explicit approval? |
| Secrets | Where are keys and tokens stored, and who or what can read them? |
| Remote access | How is a remote device authenticated, and what happens if one is lost or stolen? |
| Memory integrity | Can memory be poisoned, silently changed, or fail to forget what you deleted? |
| Auto Mode | Can a long run escalate scope, loop, or spend without limit? |
| Guardian monitoring | Can a monitor gain authority to act instead of only reporting? |
| Single PC hub | What is lost if the PC fails, and how is it restored? |
| Provider cost | How are costs and limits shown, and how do you stop spend? |
| Voice | Can someone else's voice, or a recording, issue commands? |

Risk register template:

Control maturity for every row: **Documented only.** No control is implemented, tested or verified, because no code exists. Likelihood (L) and impact (I) are Claude's estimates, not measurements.

| ID | Risk | L / I and why | Documented controls | Residual risk and gaps | Stage | Acceptance tests | Recovery | Needs you? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R-01 | A High action runs unconfirmed, or a Critical action runs at all | L / H. Deny-by-default code path; the harm can be irreversible | Guardian grants bound to the plan hash; Action Gateway re-check; D4 | Minimal in design; depends on correct policy code | 1a | T1–T4, T16, T17; Stage 2.5 Critical test | Emergency stop, Safe Mode, audit | No (D4 decided) |
| R-02 | Text Kairu reads makes it act | H / H. Every page, email and file can be written by an attacker | Quarantined reader; content is data, not instructions; taint tracking; gateway re-check | Kairu may still be misled into a bad recommendation; grants limit the damage | 1b–2 | 1b "ignore your instructions" file test; Stage 2 malicious page (A8); Stage 7 malicious-content test | Revoke grants; emergency stop | No |
| R-03 | Private data reaches the cloud without approval | M / H. Everything is private by default, so sends are frequent | One egress gate; hash-bound per-send approval; scanner; fails closed | Sensitive content wrongly labelled private; once sent, data cannot be recalled | 1b | Stage 1b D5 and typed-message suites | The audit shows exactly what was sent | D5 classification policy, approved in Stage 0 |
| R-04 | A key or token leaks | M / H. Keys are handled often; one leak is costly | Credential Manager plus secret broker; redaction; secret scanning; egress scanner | A key you paste in yourself; the scanner matches patterns only | 0, 1a, 1b | Stage 0 planted-key test; 1b scanner and fake-secret tests | Rotate the key with its provider | No |
| R-05 | A lost or stolen phone or laptop is used | M / H. Phones get lost; remote access reaches the hub | Per-device keys; QR code plus PIN pairing; step-up; revocation; private network; Critical blocked | **Partial:** D14, D16 and D20 open; an unlocked stolen phone can still approve Low and Medium actions in scope | 2.5 | Stage 2.5 pairing, revocation, outside-reachability, copied-key and locked-phone tests | Revoke from another device; Safe Mode | Yes: D14, D16, D20 at Stage 2.5 |
| R-06 | Memory is poisoned, changed silently, or fails to forget | M / M. Memory grows from many sources | Provenance; trust labels; confirmation; disputes kept side by side; deletion through indexes; untrusted content never confirmed | A plausible but wrong fact you confirm yourself | 3 | Stage 3 tests, including the ADR-009 and restore-deletion tests | Retract or supersede; memory history | ADR-009; memory decisions at Stage 3 |
| R-07 | Auto Mode escalates scope, loops or keeps spending | M / H. Long runs act without you watching | Contract scope; out-of-contract steps go to the approval inbox; bounded retries; loop detection; step and time bounds; purchases are High tier | No default spending cap (your D9 choice) | 5 (bounds from 1a) | Stage 5 tests, including the new loop test; T4, T7 | Cancel; emergency stop; checkpoints | No (D9 decided) |
| R-08 | A monitor gains authority | L / H. Monitors read untrusted content all day | Read-only grants; separate workers; ban on importing the core | Structure awaits D21 | 7 | G-02, G-08 and the unauthorized-action test | All monitoring disabled when G-02 fails | Yes: D21 |
| R-09 | **The PC fails** and local data is lost | M / H. A single hub holds everything | Event log; checkpoints; snapshots (ADR-010); encrypted backups at 2.5; disk encryption (D18) | **Partial:** no off-device copy before Stage 2.5; D18 and D24 open | 1a, 2.5 | T6, T10, T18; Stage 2.5 and Stage 3 restore tests | Restore from backup | Yes: ADR-010, D18, D24 |
| R-10 | Costs grow unnoticed | M / M. No default cap | Cost shown before every send; running totals; provider limits shown; optional cap | Estimates can differ from bills; accepted under D9 | 1b | Stage 1b cost tests | Set a cap at any time; provider-side limits | No (accepted under D9) |
| R-11 | Another voice or a recording gives commands | M / H. Voice is easy to imitate | Voice never authorizes; level set by device and session; replays cannot unlock High actions; bystanders' words are data | Someone speaking during your open voice session could start a Low or Medium task in scope | 4 | Stage 4 tests | Mute; emergency stop | ADR-008 at Stage 4 |
| R-12 | Cloud speech recognition sends private audio | M / M | Local recognition by default (ADR-008) | Voice engine not chosen | 4 | Stage 4 "not sent before approval" test; D5 suite | Not applicable | Yes: ADR-008 |
| R-13 | RecallOps learns a wrong lesson | M / M. Reports can be wrong | ADR-009; sandbox tests; independent check; shadow rollout; approval for policy-adjacent changes | How a report counts as "verified" is set at Stage 3 | 3 | Stage 3 bad-fix and unverified-lesson tests; G-07 | One-step rollback | Yes: ADR-009 |
| R-14 | Generated code escapes isolation | L / H. No code runs before the gate | Gate CG-1 | Method not chosen; Windows, WSL or container updates | CG-1 gate | CG-1 isolation and escape suite | A failure switches code features off | Yes: ADR-007, method at the gate |
| R-15 | A failed upgrade cannot be undone | M / H. Upgrades are frequent early on | Tagged releases; snapshot before upgrade; versioned data formats; tested restore | Snapshot retention, location and encryption unresolved | 1a | T18 | Previous release plus snapshot | Yes: ADR-010 |
| R-16 | False claims of success or readiness | M / H. Models overstate | Independent Verifier; every claim tied to an evidence record; status ledger; stage evidence | The Verifier may share the doer's blind spots; a different model is used where possible | 1a onward | T8, T11; 1b "never claims" test; status-ledger review | Trace the claim to its evidence; reopen the stage | No |
| R-17 | Approving every cloud send turns into rubber-stamping | H / M. Every cloud message needs a click | The screen shows exact content and cost; no approval is remembered; Stage 1b human review | Habituation can weaken the control; only you can change D5 | 1b | Stage 1b approval tests; friction recorded in the 1b review | Not applicable | Yes: accept this residual risk, or revisit later |

The Roadmap's backup risks R-B1 to R-B7 refine these rows; they are not new top-level risks:

| Roadmap risk | Refines |
| --- | --- |
| R-B1 (PC loss before Stage 2.5) | R-09; decision D25 |
| R-B2 (stolen PC before disk encryption) | R-09; assumption A6 moves D18 before Stage 1b |
| R-B3 (lost backup passphrase) | R-09 |
| R-B4 (restore brings back deleted memories) | R-06; new Stage 3 test |
| R-B5 (cloud copy against D5) | R-03; decision D24 |
| R-B6 (backups fail silently) | R-09 |
| R-B7 (a restored hub repeats an action) | R-09; T6, T10 |

Every material risk has a documented control and a responsible stage. Two High-impact risks are only partly covered until Stage 2.5: R-05 (device loss) and R-09 (PC failure). Two residual risks need your acceptance: R-10 (no default cap, already your D9 choice) and R-17 (approval fatigue under D5). Design changes from this review went to Step 3 as ADR-008, ADR-009, ADR-010, D24, D25 and D26.

**Done when:** every area above has been reviewed, every High-impact risk has a control assigned to a stage, and anything that changes the design is passed to Step 3 as a decision.

## Step 3 — Prepare D21 and document the required ADRs

Step 3 makes D21's question, options, consequences and timing explicit and prepares the corresponding ADR. D21 remains open until you decide it. You may decide it at G1 or explicitly defer it to Stage 7, provided the interim rule remains in force: Guardian monitors are read-only and cannot authorize or execute actions. Deferring D21 must be recorded as a deferral, not represented as approval.

Resolving D21:

- [x] Copy D21's exact question and context from Plan v1.3.7 §2.1 (D21 is defined in the plan, not in Architecture v1.0)
- [x] Claude drafts a decision brief: 2–3 options, trade-offs, risks from Step 2, and a recommended option
- [ ] You choose (in the Step 5 review, unless it blocks earlier work)
- [ ] Record the choice as an ADR

**D21 decision brief.** The question: approve the Guardian structure and names. You have already stated the substance: Guardian is the overall protection and authorization authority, and monitoring has no independent authority. What is still open is the structure and the names.

| Option | What it means | Trade-offs | Risks (Step 2) |
| --- | --- | --- | --- |
| **A. Guardian authority core plus Guardian monitors (recommended)** | One authority core, unchanged; read-only monitors run as separate workers under its policies | Keeps the core small and deterministic; one name family for you to learn | Lowest R-08 exposure; G-02 tests the boundary |
| B. A separately named monitoring service ("Sentinel") under Guardian | The same split, with a second brand name | Two names for one protection role; retired in v1.3.4 as a duplicate | Same as A, but more confusing to use |
| C. Monitors inside the authority core | One component does everything | Simplest to describe | Untrusted email and web content would sit next to authority; raises R-02 and R-08 |

Recommendation: option A. It appears consistent with your stated substance that Guardian is the protection/authorization authority and monitors have no independent authority, but the structure and names still require your approval. D21 is needed before Stage 7. It need not block Stage 0 if you explicitly defer it at G1 and retain the interim read-only rule; the readiness plan must not claim D21 is closed in that case.

ADRs to write. The ADR register (*Kairu — Architecture Decision Records*) uses one numbering, and this table now follows it. Four ADRs record decisions you have already made; the rest are proposed.

| ADR or decision | Decision | Status (the register is the central record) |
| --- | --- | --- |
| ADR-011 | Two brains: Mind decides what and why; Conductor decides how, when and by whom; Guardian authorizes between them | Approved by an explicit recorded user decision |
| ADR-004 | Risk tiers: Low and Medium run in scope, High needs confirmation, Critical is blocked with no local or remote approval path | Approved by an explicit recorded user decision (D4) |
| ADR-005 | Cloud data boundary: secrets and sensitive data stay local; per-send approval before private content goes to cloud AI | Approved by an explicit recorded user decision (D5) |
| ADR-006 | No arbitrary limits or fixed spending cap unless you set one; costs and limits shown openly | Approved by an explicit recorded user decision (D9) |
| ADR-003 / D21 | Guardian authority core plus Guardian monitors (option A) | Proposed, awaiting user approval |
| ADR-000 | One Kairu, one hub | Proposed, awaiting user approval |
| ADR-001 / D23 | Sources of truth and terminology | Proposed, awaiting user approval; v0.2 comparison blocked by missing evidence |
| ADR-002 / D23 | OpenJarvis is not the foundation of the authority core | Proposed, awaiting user approval |
| ADR-007 | Code isolation on Windows 11 Home (CG-1) | Proposed, awaiting user approval |
| ADR-008 | Decision timing; voice under D5 | Proposed, awaiting user approval |
| ADR-009 | RecallOps evidence and promotion | Proposed, awaiting user approval |
| ADR-010 | Upgrade rollback from Stage 1a | Proposed, awaiting user approval |
| D24 | Backup destination under D5 (no ADR yet) | Proposed, awaiting user approval; interim rule: no cloud copy |

ADR template:

```markdown
# ADR-NNN: <title>
Status: Proposed | Accepted | Superseded by ADR-NNN
Date: YYYY-MM-DD

## Context
What problem or force requires a decision.

## Decision
What we chose, in one or two sentences.

## Alternatives considered
Each option and why it was not chosen.

## Consequences
What this makes easier, harder, or riskier; which stages it affects.

## Related
Risks (R-NN), other ADRs, glossary terms.
```

**Done when:** D21 has a complete decision brief and is either decided and recorded by you or explicitly deferred by you with its owner, deadline (no later than the Stage 7 gate), and interim read-only rule recorded; ADR-000 to ADR-011 have accurate statuses in the central register; and each Step 1 conflict and Step 2 design change is linked to the relevant ADR or open decision. A deferral is not approval.

## Step 4 — Review the existing Architecture v1.1 draft and staged plan

Step 4 reviews the existing Architecture v1.1 draft and Plan v1.3.7 as candidate baselines. It does not create a new architecture or approve either document. Record any required edits and submit the documents for your explicit decision at G1. If they are not approved, they do not become the build baseline.

Architecture v1.1 contents:

1. Purpose and principles (from the Blueprint)
2. Glossary and component map (Step 1)
3. Authorization model: risk tiers and Guardian's role
4. Data and privacy model: what stays local, what may go to the cloud, and how consent works
5. Device topology and remote access
6. Memory and RecallOps
7. Risk register summary (Step 2)
8. Decision log: index of ADRs (Step 3)
9. Staged plan: capabilities mapped to stages, with acceptance criteria
10. Change log from v1.0

Where each part lives now. Architecture v1.1 is a revision of v1.0, not a new ten-part document. The parts are split across three documents so that nothing is written twice:

| Part | Where it lives |
| --- | --- |
| 1 Purpose and principles | Arch v1.1 §1–§2 (14 principles, traced to the blueprint) |
| 2 Glossary and component map | Step 1 above; Arch §3 figure |
| 3 Authorization model | Arch §10; ADR-003, ADR-004 |
| 4 Data and privacy model | Arch §5.7, §10.7; Plan 4.9; ADR-005 |
| 5 Device topology and remote access | Arch §12.4; Plan section 4; ADR-000 |
| 6 Memory and RecallOps | Arch §6, §13; ADR-009 |
| 7 Risk register summary | Step 2 above; Arch §16.2 |
| 8 Decision log | ADR register |
| 9 Staged plan | Plan v1.3.7, sections 5–6; Arch §14 (features F01–F27, each with a stage) |
| 10 Change log from v1.0 | The version note at the top of Arch v1.1; Plan change logs v1.3.6–v1.3.7 |

Stage mapping template:

| Capability | Stage | Depends on | Acceptance test |
| --- | --- | --- | --- |
| Risk-tier policy engine | 1a | Stage 0 | Each tier behaves as specified; Critical has no path through (T16, T17) |
| Guardian, mission engine, Verifier, audit ledger | 1a | Stage 0 | T1–T15 |
| Upgrade rollback | 1a | Stage 0 | T18 |
| Cloud-send consent gate (egress gate) | 1b (corrected from 1a: no model runs in 1a) | 1a | Private content cannot leave without approval; sensitive content never leaves (Stage 1b D5 tests) |
| Research and file tasks | 2 | 1b; D11 | Stage 2 completion list |
| Remote access from the laptop and phone | 2.5 | 2; D14, D16–D18, D20 | Stage 2.5 tests |
| Memory and RecallOps | 3 | 2.5 as recommended, or 2 (conflict C9, item 22) | Stage 3 tests, including uncertain reports |
| Voice and temporary context | 4 | 3; voice decision (ADR-008) | Stage 4 tests |
| Auto Mode | 5 | 4 | Stage 5 tests |
| Laptop node; optional always-on hub; optional phone app | 6a, 6b, 6c | 5 | Stage 6 tests |
| Guardian protection monitoring | 7 | 6; D21, D22 | G-01–G-09 per area |
| Generated-code features | After gate CG-1 | CG-1 | Isolation suite (Plan 10.1) |

Review checklist:

- [ ] Every glossary term is used consistently across v1.1
- [ ] Every High-impact risk maps to a control and a stage
- [ ] Every ADR is referenced where it applies
- [ ] Every capability appears in exactly one stage, and no stage depends on a later one
- [ ] Each stage has testable acceptance criteria
- [ ] Nothing in v1.1 contradicts the Blueprint's behavioural rules

Review status (19 Oct 2026; boxes stay unticked until you approve):

- **Checks 1–3 and 6:** done.
- **Check 4:**
  - Every Arch §14 feature (F01–F27) was compared with the plan's stages. F14 and F22 were corrected (conflicts 19 and 20). Guardian monitoring sits at Stage 7 on top of the existing authority core.
  - No dependency loop was found. Stages 4 and 5 may swap, and 6b and 6c are optional.
- **Check 5:**
  - Every stage from 0 to 8 has explicit prerequisites and testable completion criteria.
  - Two missing tests were added (loop detection at Stage 5; restore and deletion at Stage 3), and one test was moved (memory restore from 2.5 to 3).
  - Stage 8 has no numeric targets; those are set from the Stage 1b baseline, not invented now.
- **Placement and safety boundaries confirmed:** cloud-send approval is placed at 1b, where cloud models are first used. Remote access, voice and generated code cannot bypass Guardian (Stage 2.5 and Stage 4 tests; gate CG-1). Upgrade rollback has test T18.

**Done when:** v1.1 is complete and every box on the review checklist is ticked.

## Step 5 — Approve Goal 1 readiness

Step 5 is one review session where you decide whether to approve the existing Architecture v1.1 draft and Plan v1.3.7, resolve or explicitly defer the listed decisions, and record gate G1. Claude prepares the package; only you can approve it. Passing G1 does not authorize Stage 0.

Gate G1 checklist:

- [ ] Glossary and component map complete (Step 1)
- [ ] Risk register reviewed; no open High-impact risk without a control and a stage (Step 2)
- [ ] D21 either decided by you or explicitly deferred by you to Stage 7, with the interim read-only rule, owner and deadline recorded; every ADR-000 to ADR-011 has an accurate status (approved, rejected, proposed or deferred) in the central register. No proposal is treated as approved merely because it is documented.
- [ ] Architecture v1.1 passes the review checklist (Step 4)
- [ ] Decisions needing your preference or authorization are answered

Sign-off record:

| Field | Entry |
| --- | --- |
| Decision | Approved / Approved with conditions / Not approved |
| Date |  |
| Baseline approved | Architecture v1.1 |
| Conditions |  |
| Accepted risks |  |
| Next | Stage 0 — preparation |

**Done when:** the sign-off record says Approved (or Approved with conditions, each with an owner), and Goal 1 is ticked off on the Kairu Roadmap.

## Final Goal 1 package (19 Oct 2026)

Goal 1 is ready for your review. It is not approved and not complete. Your sign-off is a separate event that only you can record.

### A. Readiness report

- **Inspected (versions checked on 19 Oct):**
  - Blueprint v0.1: the upload matches the Project copy.
  - Architecture v1.1 draft.
  - Plan v1.3.7 with its 19 Oct corrections.
  - The ADR register (ADR-000 to ADR-011).
  - This readiness plan.
  - The Kairu Roadmap, revision 2, written in another session today and checked here against the other documents.
  - Project Nova. It is not Kairu v0.2 and is excluded by the blueprint.
- **Missing:** any Kairu v0.2 architecture or code. Local copies on your PC and laptop have not been inspected.
- **Reconciled:**
  - One vocabulary (Step 1).
  - 38 conflicts, each classified, and none erased.
  - One ADR numbering.
- **Corrected:** documentation only; see E. This readiness plan now treats Architecture v1.1 as an existing draft for review and approval, not as an output newly produced by Goal 1; D21 may be decided at G1 or explicitly deferred to Stage 7 under a documented interim rule.
- **Unresolved:**
  - D21 and its timing (C1); the recommended path is to decide it at G1, but an explicit deferral to Stage 7 remains possible under the interim read-only rule.
  - D23, with the v0.2 evidence gap.
  - ADR-000, ADR-007, ADR-008, ADR-009 and ADR-010.
  - D24.
  - Your acceptance of the residual risks R-10 and R-17.
  - D25 and D26; conflicts C4 (Stage 7 prerequisites) and C5 (where Architecture v1.1 is approved); and roadmap assumptions A1, A2 and A4–A6.
- **Supported by evidence:**
  - The documents' contents.
  - The repositories' emptiness (the read-only check of 18 Oct).
  - Your recorded decisions: D2, D4, D5, D9, D13, D15 and two brains.
- **Only designed or planned:** every capability and every control. Nothing is implemented, tested, verified or active.
- **Usage and cost requirement (D9):** stated the same way in Architecture v1.1 (P9, §4.4, §16.1), Plan 4.10, ADR-006, the Roadmap and R-10. The blueprint's open "monthly budget" question is answered by D9.

### E. Document change log for this review

Earlier versions remain in each document's history.

| Document | Version | Sections changed | Reason | Kind | Needs you |
| --- | --- | --- | --- | --- | --- |
| Staged Implementation Plan | v1.3.7, with a 19 Oct corrections log | Change-log ADR count; §2.1 (D24); §4.6 backup row; D25 and D26; tests in Stages 2.5, 3 and 5 (a Stage 7 change was made and then reverted) | Consistency, and the D5 backup conflict | Documentation only; D24, D25 and D26 are new open decisions | D24–D26; plan approval |
| System Architecture | v1.1 draft, with 19 Oct corrections | Version note; status line; §4.3; §14 (F14, F22, the meaning of stage 1); §5.8 and §16.1 (D9 wording); §15; §16.3 | Match the plan and CG-1; mark v0.2 as not found | Documentation only | Architecture approval |
| Architecture Decision Records | ADR-000 to ADR-011 | Index and status vocabulary; D21, D23 and D24 table; every status line; unresolved items in ADR-008, ADR-009 and ADR-010 | Accurate statuses | Documentation only | Each proposed ADR |
| Goal 1 Readiness Plan | — | Status; conflict register; risk register; Step 3 table and "Done when"; G1 numbering; Step 4 review status; this package | Final review | Documentation only | Sign-off |
| Kairu Roadmap | Revision 2, plus small reconciliation edits | Register availability; conflicts C3 and C6; assumption A7; register IDs for its backup decisions | Final review | Documentation only; assumptions need you | A1, A2, A4–A6 |
| Project copies | — | Plan, Architecture and ADR register refreshed | Keep the Project current | — | — |

### F. Approval checklist

Reply to each item with Approve, Reject, Change (and how) or Defer.

1. **D21:** option A, "Guardian authority core" plus "Guardian monitors". Recommended, but not approved: the wording appears consistent with your stated protection boundary. Affects Stage 7.
2. **C1:** choose whether to decide D21 at G1 (recommended) or explicitly defer it to Stage 7. If deferred, record the owner, deadline and interim rule that monitors remain read-only and cannot authorize or execute actions. A deferral does not approve D21.
3. **D23 and ADR-001:** the architecture's terms are final, with the mapping. Alternatives: send v0.2 material, or give your own mapping. Recommended: approve; the v0.2 gap stays recorded. Needed before Stage 1a.
4. **ADR-002:** OpenJarvis is only a possible local-model engine, not the foundation of the authority core. Recommended: approve. Affects D3.
5. **ADR-000:** one Kairu, one hub. Recommended: approve. Stage 0.
6. **ADR-007:** no generated code until gate CG-1; the method is chosen at the gate. Recommended: approve.
7. **ADR-008:** voice decided at Stage 4; local recognition by default; the engine is not yet chosen. Recommended: approve.
8. **ADR-009:** RecallOps rules for all learning. Recommended: approve. Stage 3.
9. **ADR-010:** upgrade rollback from Stage 1a. Retention, location and encryption details come with the Stage 1a task list. Recommended: approve.
10. **ADR-004, ADR-005, ADR-006 and ADR-011:** confirm that the wording matches your decisions.
11. **D24, backup copies under D5:** (1) encrypted copies only on drives you hold, treated as part of the hub (recommended); (2) as (1), plus an encrypted cloud copy as an explicit D5 exception; (3) no off-PC backups. Needed by Stage 2.5.
12. **D25, when off-PC backups start:** (1) accept the risk until Stage 2.5, since Stages 1a–2 hold no durable memory (recommended); (2) bring them forward to Stage 1a.
13. **D26, audit retention after memory deletion:** defer to Stage 2.5 (recommended), or decide now.
14. **C4, Stage 7 prerequisites:** change "Stages 1–6 stable" to "Stages 1–5 and 6a stable; 6b and 6c only where an area needs them". Recommended: approve. It matches Plan 4.11, but it changes a dependency, so it needs you.
15. **C5:** approve Architecture v1.1 at G1, and make the Stage 0 item a check that the approval is recorded. Recommended: approve.
16. **Roadmap assumptions:**
    - A1 (split D1 into D1a–D1d) and A2 (a separate Stage 0 entry gate, S0): both follow your instructions. Recommended: approve.
    - A4 (the backup specification): recommended, approve as a draft policy to finalize in Stage 0.
    - A5 (each capability can be switched off from Stage 4) and A6 (disk encryption, D18, before Stage 1b instead of 2.5): recommended, approve.
    - A3 is covered by item 17, and A7 no longer applies now that the register is available.
17. **Risk register and residual risks:** accept the Step 2 register, including the residual risks R-10 (no default cap) and R-17 (approval fatigue), to be re-checked at the Stage 1b review.
18. **Roadmap scope:** confirm each stage's scope (including 6a/6b/6c), stay gate-driven with no dates, and set numeric targets from measured baselines before Stages 7 and 8. Recommended: confirm.
19. Existing **Architecture v1.1 draft:** approve as the baseline, approve with conditions, or do not approve. This is a review of an existing draft, not a deliverable newly created by Goal 1.
20. Existing **Plan v1.3.7, with its 19 Oct corrections:** approve, approve with conditions, or do not approve.
21. **Goal 1 sign-off:** Approved, Approved with conditions, or Not approved. It is recorded exactly as you write it. This sign-off does not authorize Stage 0; Stage 0 requires separate explicit authorization.

22) **C9, does Stage 3 need Stage 2.5?** (1) Keep the order 2 → 2.5 → 3 and change the Stage 3 prerequisite to "Stage 2.5" (recommended; matches plan section 5, and backups exist before memory does); (2) allow Stage 3 straight after Stage 2, with 2.5 in parallel.

### G. Stage 0 readiness checklist

This checklist is not authorization to execute Stage 0.

- [ ] G1 signed off by you
- [ ] Stage 0 separately and explicitly authorized by you (Goal 1 sign-off alone is insufficient)
- [ ] D23 decided (ADR-001, ADR-002), because it affects D3
- [ ] ADR-000 approved
- [ ] D3 (Python 3.12), D6 (local web app plus command line) and D7 (Windows session plus PIN) stand, or you change them
- [ ] D1a: the official repository selected (proposed: `sungjenwoo/kairu`)
- [ ] D1b: local copies on your PC and laptop inspected with your go-ahead, or you confirm none need preserving
- [ ] D1c: archive decision for `Kairuu` and `kairu-claude`
- [ ] D1d: each repository change authorized one by one (make `kairu` private, branch protection, CI on a Windows runner, secret scanning)
- [ ] GitHub Actions minutes for private Windows runners checked on your plan
- [ ] Your explicit authorization to start Stage 0, recorded separately from Goal 1 sign-off

Not needed for Stage 0: the laptop's Windows edition, the Android version and phone model, and whether the PC sleeps at night. These are needed by Stage 2.5 or 6a.

### Revision history

- **Revision 1.1, 19 Oct 2026:** Corrected Goal 1 deliverable language so Architecture v1.1 is an existing draft to review and approve, not a new artifact produced by Goal 1. Reframed D21 as an open decision that may be decided at G1 or explicitly deferred to Stage 7 with an owner, deadline and interim read-only rule. Clarified that Goal 1 sign-off does not authorize Stage 0; Stage 0 requires separate explicit authorization. No architecture or decision was approved by this edit.
- **Revision 1.2, 19 Oct 2026:** Applied revision 1.1 to this live document and fixed five remaining inconsistencies:
  - the conflict count is 38, not 28;
  - the D24 interim rule now reads "no cloud copy", matching the register;
  - the Step 2 summary lists D25 and D26;
  - the change log names the Architecture §5.8 and §16.1 fixes;
  - the Stage 3 dependency points to C9.

  No decision was approved by this edit.
